#!/usr/bin/env python3
"""
test_llm_correction.py: unit and integration checks for the Gemini API OCR error correction module.

    python scripts/test_llm_correction.py

Verifies:
  1. API key detection without leaking secret values + redaction in error strings.
  2. Urdu eligibility filtering (skips empty & non-Urdu lines).
  3. Page-level ±2 neighbor context grouping preserving original order.
  4. Digit preservation across ASCII (0-9), Urdu (۰-۹), Arabic-Indic (٠-٩), plus protected dates/IDs/amounts.
  5. Malformed, empty, multiline, commentary/markdown, and excessive-edit rejection + human-review flagging.
  6. API failure fallback retaining original OCR unchanged.
  7. End-to-end batch run with mocked Gemini client: cache resume, raw vs. guarded outputs,
     original OCR immutability, unmodified eval_ocr.py compatibility, and eval_llm_correction.py metrics.
  8. Optional --llm integration helper (no-op without --llm, guarded correction with --llm).
  9. Locked split protection (refuses test / test_unseen / >257 val rows during development).
 10. Official notice `نوٹ:` prefix handling (allows genuine notice headers, still rejects LLM commentary).
 11. Conservative Latin-token preservation (preservation, removal, transliteration, replacement, spacing/punctuation).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
for p in (ROOT, SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

import eval_llm_correction as EL  # noqa: E402
import eval_ocr as EV             # noqa: E402
from llm_correction.batch import run_batch  # noqa: E402
from llm_correction.corrector import GeminiOCRCorrector  # noqa: E402
from llm_correction.gemini_client import GeminiResponse, _redact_secrets, detect_api_keys  # noqa: E402
from llm_correction.prompts import build_page_contexts  # noqa: E402
from llm_correction.validator import is_urdu_eligible, validate_correction  # noqa: E402

CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


@check
def api_key_detection_and_redaction_never_expose_secrets():
    with tempfile.TemporaryDirectory() as d:
        kf = os.path.join(d, ".gemini_keys")
        ef = os.path.join(d, ".env")
        fake_secret = "AIzaSyFAKE_SECRET_DO_NOT_LEAK_12345"
        with open(kf, "w", encoding="utf-8") as f:
            f.write("# comment line\n" + fake_secret + "\n")
        with open(ef, "w", encoding="utf-8") as f:
            f.write(f'# comment\nGEMINI_API_KEY="{fake_secret}"\nGEMINI_API_KEY_FALLBACK=\n')
        old_k1 = os.environ.pop("GEMINI_API_KEY", None)
        old_k2 = os.environ.pop("GEMINI_API_KEY_FALLBACK", None)
        try:
            info_env = detect_api_keys(keys_file=os.path.join(d, "missing"), env_file=ef)
            assert info_env["found"] is True and info_env["source"] == "file:.env" and fake_secret not in str(info_env), info_env
            info = detect_api_keys(keys_file=kf, env_file=os.path.join(d, "missing.env"))
            assert info["found"] is True and info["count"] == 1 and fake_secret not in str(info), info
            red = _redact_secrets(
                f"HTTPError https://api.example.com/v1?key={fake_secret} detail={fake_secret}",
                [fake_secret],
            )
            assert fake_secret not in red and "<REDACTED>" in red, red
        finally:
            if old_k1 is not None:
                os.environ["GEMINI_API_KEY"] = old_k1
            if old_k2 is not None:
                os.environ["GEMINI_API_KEY_FALLBACK"] = old_k2


@check
def urdu_eligibility_skips_empty_and_non_urdu():
    assert is_urdu_eligible("پرنسل صاحبان")
    assert is_urdu_eligible("20۔ پرنسل صاحبان")
    assert is_urdu_eligible("Oniine رول نمبرسلپس")
    assert not is_urdu_eligible("")
    assert not is_urdu_eligible("   ")
    assert not is_urdu_eligible("24")
    assert not is_urdu_eligible("14-02-2026")
    assert not is_urdu_eligible("D//Press Release-2025 12")


@check
def page_contexts_group_by_page_in_original_order():
    rows = [
        {"crop": "a1", "page_id": "P1", "pred": "L1"},
        {"crop": "b1", "page_id": "P2", "pred": "M1"},
        {"crop": "a2", "page_id": "P1", "pred": "L2"},
        {"crop": "a3", "page_id": "P1", "pred": "L3"},
        {"crop": "a4", "page_id": "P1", "pred": "L4"},
    ]
    ctx = build_page_contexts(rows, window=2)
    assert ctx[0] == ([], ["L2", "L3"]), ctx[0]
    assert ctx[1] == ([], []), ctx[1]
    assert ctx[2] == (["L1"], ["L3", "L4"]), ctx[2]
    assert ctx[3] == (["L1", "L2"], ["L4"]), ctx[3]
    assert ctx[4] == (["L2", "L3"], []), ctx[4]


@check
def digit_and_identifier_preservation_enforced_across_all_scripts():
    # Clean Urdu fix preserving ASCII digits, date, and fee amount -> accepted
    orig = "فیس داخلہ مبلغ -/2000 روپے مورخہ 12-11-2026 تک جمع کروائیں۔"
    good = "فیس داخلہ مبلغ -/2000 روپے مورخہ 12-11-2026 تک جمع کروائیں۔"
    assert validate_correction(orig, good)["guard_status"] == "unchanged"

    orig_typo = "پرنسل صاحبان مورخہ 12-11-2026 فیس -/2000 روپے"
    fixed = "پرنسپل صاحبان مورخہ 12-11-2026 فیس -/2000 روپے"
    v_ok = validate_correction(orig_typo, fixed)
    assert v_ok["accepted"] and v_ok["guard_status"] == "accepted" and not v_ok["needs_human_review"], v_ok

    # Mutated digit -> rejected
    v_mut = validate_correction(orig_typo, "پرنسپل صاحبان مورخہ 12-11-2025 فیس -/2000 روپے")
    assert not v_mut["accepted"] and "digit_mismatch" in v_mut["reasons"] and v_mut["guarded_pred"] == orig_typo, v_mut

    # Script conversion ASCII -> Urdu digits -> rejected
    v_urdu = validate_correction("امتحان 2026ء", "امتحان ۲۰۲۶ء")
    assert not v_urdu["accepted"] and "digit_mismatch" in v_urdu["reasons"], v_urdu

    # Script conversion Urdu -> Arabic-Indic digits -> rejected
    v_arab = validate_correction("سال ۲۰۲۶ء", "سال ٢٠٢٦ء")
    assert not v_arab["accepted"] and "digit_mismatch" in v_arab["reasons"], v_arab

    # Date separator altered (12-11-2026 -> 12/11/2026) -> identifier_mismatch
    v_sep = validate_correction(orig_typo, "پرنسپل صاحبان مورخہ 12/11/2026 فیس -/2000 روپے")
    assert not v_sep["accepted"] and "identifier_mismatch" in v_sep["reasons"], v_sep

    # Fee prefix altered (-/2000 -> 2000) -> identifier_mismatch
    v_fee = validate_correction(orig_typo, "پرنسپل صاحبان مورخہ 12-11-2026 فیس 2000 روپے")
    assert not v_fee["accepted"] and "identifier_mismatch" in v_fee["reasons"], v_fee


@check
def malformed_empty_multiline_commentary_and_excessive_edits_rejected():
    orig = "نمائندہ صاحب جیوٹی وی میرپور۔"
    assert "malformed_response" in validate_correction(orig, None)["reasons"]
    assert "empty_output" in validate_correction(orig, "   ")["reasons"]
    assert "multiline_output" in validate_correction(orig, "سطر اول\nسطر دوم")["reasons"]
    assert "commentary_or_markdown" in validate_correction(orig, "Corrected TARGET line: " + orig)["reasons"]
    assert "commentary_or_markdown" in validate_correction(orig, "```text\n" + orig + "\n```")["reasons"]
    assert "commentary_or_markdown" in validate_correction(orig, f'"{orig}"')["reasons"]
    v_big = validate_correction(orig, "یہ ایک مکمل طور پر نیا جملہ ہے جو اصل سے مختلف ہے", edit_cap=0.35)
    assert "edit_cap_exceeded" in v_big["reasons"] and v_big["guarded_pred"] == orig and v_big["needs_human_review"]
    # Foreign script hallucination (e.g., Bengali characters injected into Urdu word) -> rejected
    v_for = validate_correction("اسٹرک انفارمیشن آفیسر", "اسٹرک انفরমেশন آفیسر")
    assert not v_for["accepted"] and "foreign_script" in v_for["reasons"] and v_for["guarded_pred"] == "اسٹرک انفارمیشن آفیسر", v_for


@check
def api_failure_falls_back_to_original_ocr_and_flags_review():
    class FailingClient:
        model = "gemini-flash-lite-latest"
        key_source = "mock"

        def generate(self, system_prompt, user_prompt, max_output_tokens=256):
            return GeminiResponse(ok=False, text=None, latency_s=0.12, model=self.model, error="http_503: unavailable")

    corr = GeminiOCRCorrector(client=FailingClient())
    res = corr.correct_line("پرنسل صاحبان")
    assert res.guarded_pred == "پرنسل صاحبان" and res.raw_pred == "پرنسل صاحبان"
    assert res.guard_status == "api_failed" and res.needs_human_review is True
    assert "api_failed:" in res.rejected_reason


@check
def end_to_end_batch_cache_resume_and_evaluation_with_mock_gemini():
    with tempfile.TemporaryDirectory() as d:
        def write_tsv_file(name, cols, rows):
            p = os.path.join(d, name)
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write("\t".join(cols) + "\n")
                for r in rows:
                    f.write("\t".join(r) + "\n")
            return p

        inp = write_tsv_file("mon_c1s.tsv", ["crop", "page_id", "split", "type", "pred", "source", "why"], [
            ["lines/P1_L01.png", "P1", "val", "", "پرنسل صاحبان", "primary", "-"],
            ["lines/P1_L02.png", "P1", "val", "", "فیس مبلغ -/1470 روپے", "primary", "-"],
            ["lines/P1_L03.png", "P1", "val", "", "آفس فائل۔", "primary", "-"],
            ["lines/P1_L04.png", "P1", "val", "", "24", "fallback", "A"],
            ["lines/P1_L05.png", "P1", "val", "", "", "fallback", "A"],
        ])
        inp_sha_before = hashlib.sha256(open(inp, "rb").read()).hexdigest()

        lines_tsv = write_tsv_file("lines.tsv", ["crop", "page_id", "split", "type", "region_id", "bbox", "text"], [
            ["lines/P1_L01.png", "P1", "val", "photo", "r1", "0,0,100,20", "پرنسل صاحبان"],
            ["lines/P1_L02.png", "P1", "val", "photo", "r2", "0,25,100,20", "فیس مبلغ -/1470 روپے"],
            ["lines/P1_L03.png", "P1", "val", "scan", "r3", "0,50,100,20", "آفس فائل۔"],
            ["lines/P1_L04.png", "P1", "val", "scan", "r4", "0,75,40,20", "24"],
            ["lines/P1_L05.png", "P1", "val", "scan", "r5", "0,100,40,20", "D/siraj"],
        ])
        verified_tsv = write_tsv_file("verified.tsv", ["crop", "status", "verified_text"], [
            ["lines/P1_L01.png", "corrected", "پرنسپل صاحبان"],
            ["lines/P1_L02.png", "gold_ok", "فیس مبلغ -/1470 روپے"],
            ["lines/P1_L03.png", "gold_ok", "آفس فائل۔"],
            ["lines/P1_L04.png", "gold_ok", "24"],
            ["lines/P1_L05.png", "gold_ok", "D/siraj"],
        ])
        pages_jsonl = os.path.join(d, "pages.jsonl")
        with open(pages_jsonl, "w", encoding="utf-8") as f:
            f.write(json.dumps({"page_id": "P1", "regions": []}) + "\n")

        replies = {
            "پرنسل صاحبان": "پرنسپل صاحبان",                 # valid fix (+1 char/word fixed)
            "فیس مبلغ -/1470 روپے": "فیس مبلغ -/1440 روپے",   # bad digit -> rejected by guardrail
            "آفس فائل۔": "آفس فائلیں۔",                       # wrong edit within cap (+2 char / +1 word intro)
        }

        class MockGeminiClient:
            model = "gemini-flash-lite-latest"
            key_source = "mock"
            calls = 0

            def generate(self, system_prompt, user_prompt, max_output_tokens=256):
                self.calls += 1
                # Confirm ground truth was never injected into the prompt
                assert "D/siraj" not in user_prompt
                for k, v in replies.items():
                    if f"[TARGET LINE — CORRECT THIS LINE ONLY]\n{k}\n" in user_prompt:
                        return GeminiResponse(ok=True, text=v, latency_s=0.25, model=self.model)
                raise AssertionError("unexpected prompt: " + user_prompt)

        mc = MockGeminiClient()
        out_raw = os.path.join(d, "raw.tsv")
        out_grd = os.path.join(d, "guarded.tsv")
        cfg_out = os.path.join(d, "cfg.json")
        cache = os.path.join(d, "cache.jsonl")

        run_batch(input_path=inp, out_raw=out_raw, out_guarded=out_grd, config_out=cfg_out, cache_path=cache, client=mc)
        assert mc.calls == 3, f"expected 3 Urdu API calls (2 skipped), got {mc.calls}"

        # Resume run must reuse cache -> 0 new API calls
        run_batch(input_path=inp, out_raw=out_raw, out_guarded=out_grd, config_out=cfg_out, cache_path=cache, client=mc)
        assert mc.calls == 3, f"expected 0 new calls on resume, got {mc.calls}"

        # Original input OCR file completely untouched
        assert hashlib.sha256(open(inp, "rb").read()).hexdigest() == inp_sha_before

        raw_rows = EV.read_tsv(out_raw)
        grd_rows = EV.read_tsv(out_grd)
        assert len(raw_rows) == 5 and len(grd_rows) == 5
        assert raw_rows[1]["pred"] == "فیس مبلغ -/1440 روپے"
        assert grd_rows[1]["pred"] == "فیس مبلغ -/1470 روپے"
        assert grd_rows[1]["guard_status"] == "rejected" and "digit_mismatch" in grd_rows[1]["rejected_reason"]
        assert grd_rows[3]["guard_status"] == "skipped_no_urdu"
        assert grd_rows[4]["guard_status"] == "skipped_empty"

        # Unmodified eval_ocr.py compatibility check
        ev_out = os.path.join(d, "eval_ocr.report.md")
        subprocess.run([
            sys.executable, os.path.join(SCRIPTS, "eval_ocr.py"),
            inp, out_raw, out_grd,
            "--lines", lines_tsv, "--pages", pages_jsonl, "--verified", verified_tsv, "--out", ev_out,
        ], check=True, capture_output=True)
        assert "Lines scored: 5 (" in open(ev_out, encoding="utf-8").read()

        # Paired evaluator check
        md, sm = EL.evaluate(inp, [("gemini_raw", out_raw), ("gemini_guarded", out_grd)], verified_tsv, lines_tsv, cache)
        g_delta = sm["candidates"]["gemini_guarded"]["delta"]
        assert g_delta[2] == "1" and g_delta[3] == "2", g_delta  # char fixed=1, char intro=2
        assert g_delta[6] == "1" and g_delta[7] == "1", g_delta  # word fixed=1, word intro=1
        assert sm["candidates"]["gemini_guarded"]["guardrails"]["digit_violations"] == 1
        assert sm["cache"]["cached_lines"] == 3 and abs(sm["cache"]["avg_latency_s"] - 0.25) < 1e-6
        assert "Breakdown by Content Type" in md and "Breakdown by Capture Type" in md


@check
def ocr_image_optional_llm_behaves_identically_without_flag():
    # Test the integration helper directly (does not require torch/cv2 to run unit test)
    import ast
    src = open(os.path.join(SCRIPTS, "ocr_image.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    fn_names = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    assert "apply_optional_llm" in fn_names
    assert "--llm" in src and "--llm-model" in src

    # Extract and test apply_optional_llm in isolation (works even without cv2/torch installed in .venv)
    fn_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "apply_optional_llm")
    mod = ast.Module(body=[fn_node], type_ignores=[])
    ns = {"os": os, "sys": sys, "__file__": os.path.join(SCRIPTS, "ocr_image.py")}
    exec(compile(mod, "ocr_image.py", "exec"), ns)
    apply_optional_llm = ns["apply_optional_llm"]

    orig_lines = ["پرنسل صاحبان", "24"]
    # Without --llm: exact pass-through, returns (orig_lines, None)
    out_off, res_off = apply_optional_llm(orig_lines, enabled=False)
    assert out_off == orig_lines and res_off is None

    # With --llm: invokes corrector and returns guarded lines + audit results
    class MockClient:
        model = "gemini-flash-lite-latest"
        key_source = "mock"

        def generate(self, sys_p, usr_p, max_output_tokens=256):
            return GeminiResponse(ok=True, text="پرنسپل صاحبان", latency_s=0.1, model=self.model)

    corr = GeminiOCRCorrector(client=MockClient())
    out_on, res_on = apply_optional_llm(orig_lines, enabled=True, corrector=corr)
    assert out_on == ["پرنسپل صاحبان", "24"], out_on
    assert res_on[0].changed_guarded is True and res_on[1].guard_status == "skipped_no_urdu"


@check
def locked_splits_refused_during_development():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "test_like.tsv")
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write("crop\tpage_id\tsplit\ttype\tpred\n")
            f.write("lines/T_L01.png\tT\ttest\tscan\tپرنسل\n")
        try:
            run_batch(input_path=p, dry_run=True)
            raise AssertionError("expected locked split refusal")
        except SystemExit as e:
            assert "locked split" in str(e), str(e)


@check
def urdu_note_prefix_allows_genuine_notices_and_rejects_commentary():
    # 1. Raw OCR begins with نوٹ: and Gemini returns a corrected official notice -> accepted
    raw_note = "نوٹ: ایسے تعلیمی ادارہ جات جن کے ذمہ تجدید الحاق فیس واجب الاداہیں"
    fixed_note = "نوٹ: ایسے تعلیمی ادارہ جات جن کے ذمہ تجدید الحاق فیس واجب الادا ہیں"
    v_ok = validate_correction(raw_note, fixed_note)
    assert v_ok["accepted"] and v_ok["guard_status"] == "accepted" and not v_ok["reasons"], v_ok
    assert v_ok["guarded_pred"] == fixed_note

    # Minor 1-char OCR typo on notice prefix (آنوٹ: -> نوٹ:) -> accepted
    raw_typo_note = "آنوٹ: فزکس کے امیدواران جوڈویژن امپر وو کر رہے ہیں"
    fixed_typo_note = "نوٹ: فزکس کے امیدواران جو ڈویژن امپروو کر رہے ہیں"
    v_typo = validate_correction(raw_typo_note, fixed_typo_note)
    assert v_typo["accepted"] and v_typo["guard_status"] == "accepted", v_typo

    # 4. Unchanged legitimate official notice beginning with نوٹ: -> unchanged & preserved
    v_same = validate_correction(fixed_note, fixed_note)
    assert v_same["accepted"] and v_same["guard_status"] == "unchanged" and v_same["guarded_pred"] == fixed_note, v_same

    # 2. Raw OCR does NOT begin with نوٹ:, but Gemini returns a commentary-style نوٹ: response -> rejected
    raw_body = "پرنسل صاحبان جملہ کالجز میرپور"
    v_comm1 = validate_correction(raw_body, "نوٹ: پرنسپل صاحبان جملہ کالجز میرپور")
    assert not v_comm1["accepted"] and "commentary_or_markdown" in v_comm1["reasons"], v_comm1
    assert v_comm1["guarded_pred"] == raw_body and v_comm1["needs_human_review"]

    v_comm2 = validate_correction(raw_body, "نوٹ: اس لائن میں کوئی غلطی نہیں ہے۔")
    assert not v_comm2["accepted"] and "commentary_or_markdown" in v_comm2["reasons"], v_comm2

    # Non-note colon prefix (e.g. تاریخ:) does NOT unlock نوٹ: commentary
    v_other_colon = validate_correction("تاریخ: 12-02-2026 امتحان", "نوٹ: تاریخ 12-02-2026 امتحان")
    assert not v_other_colon["accepted"] and "commentary_or_markdown" in v_other_colon["reasons"], v_other_colon

    # 3. Existing commentary / markdown / quote rejections still work (including nested commentary after نوٹ:)
    assert "commentary_or_markdown" in validate_correction(raw_body, "تصحیح: پرنسپل صاحبان جملہ کالجز میرپور")["reasons"]
    assert "commentary_or_markdown" in validate_correction(raw_body, "وضاحت: پرنسپل صاحبان")["reasons"]
    assert "commentary_or_markdown" in validate_correction(raw_body, "Note: پرنسپل صاحبان")["reasons"]
    assert "commentary_or_markdown" in validate_correction(raw_note, "نوٹ: تصحیح: " + fixed_note[5:])["reasons"]
    assert "commentary_or_markdown" in validate_correction(raw_note, f"**{fixed_note}**")["reasons"]
    assert "commentary_or_markdown" in validate_correction(raw_note, f'"{fixed_note}"')["reasons"]


@check
def latin_token_preservation_guardrail():
    # 1. Exact Latin token preservation (unchanged)
    line_en = "تبدیلی گروپ کا پروسیس Online ہوگا۔"
    v_exact = validate_correction(line_en, line_en)
    assert v_exact["accepted"] and v_exact["guard_status"] == "unchanged", v_exact

    # 2. Latin token removal -> rejected
    raw_rem = "13۔ نیوز ایڈیٹر صاحب R ریڈیو بالائی منزل میرپور بطور خبر۔"
    v_rem = validate_correction(raw_rem, "13۔ نیوز ایڈیٹر صاحب ریڈیو بالائی منزل میرپور بطور خبر۔")
    assert not v_rem["accepted"] and "latin_token_mismatch" in v_rem["reasons"] and v_rem["guarded_pred"] == raw_rem, v_rem

    # 3. Latin-to-Urdu transliteration -> rejected
    raw_tr1 = "4۔ سسٹم انالسٹ صاحبہ شعبہ کمپیوٹر بورڈ ہذا بغرض Upload بطور خبر۔"
    v_tr1 = validate_correction(raw_tr1, "4۔ سسٹم انالسٹ صاحبہ شعبہ کمپیوٹر بورڈ ہذا بغرض اپ لوڈ بطور خبر۔")
    assert not v_tr1["accepted"] and "latin_token_mismatch" in v_tr1["reasons"] and v_tr1["guarded_pred"] == raw_tr1, v_tr1

    raw_tr2 = "8۔ نیوز آڈیٹر صاحب FO O میرپور"
    v_tr2 = validate_correction(raw_tr2, "8۔ نیوز آڈیٹر صاحب پی آئی او میرپور")
    assert not v_tr2["accepted"] and "latin_token_mismatch" in v_tr2["reasons"] and v_tr2["guarded_pred"] == raw_tr2, v_tr2

    # 4. Replacement with a different Latin token (and inventing a new Latin token) -> rejected
    raw_rep = "انٹر بورڈ کمیٹی (IBCC) کی منظوری کی روشنی میں"
    v_rep = validate_correction(raw_rep, "انٹر بورڈ کمیٹی (FBISE) کی منظوری کی روشنی میں")
    assert not v_rep["accepted"] and "latin_token_mismatch" in v_rep["reasons"] and v_rep["guarded_pred"] == raw_rep, v_rep

    raw_rep2 = "تبدیلی گروپ کا پروسیس Online ہوگا۔"
    v_rep2 = validate_correction(raw_rep2, "تبدیلی گروپ کا پروسیس Offline ہوگا۔")
    assert not v_rep2["accepted"] and "latin_token_mismatch" in v_rep2["reasons"], v_rep2

    raw_inv = "نیوز ایڈیٹر صاحب ریڈیو میرپور"
    v_inv = validate_correction(raw_inv, "نیوز ایڈیٹر صاحب FM ریڈیو میرپور")
    assert not v_inv["accepted"] and "latin_token_mismatch" in v_inv["reasons"], v_inv

    # 5. Legitimate Urdu correction alongside an unchanged English token -> accepted
    raw_mix = "تبدیلی مضمون کا پروسیس Online مقررہے اور داخلہ فارم"
    fixed_mix = "تبدیلی مضمون کا پروسیس Online مقرر ہے اور داخلہ فارم"
    v_mix = validate_correction(raw_mix, fixed_mix)
    assert v_mix["accepted"] and v_mix["guard_status"] == "accepted" and v_mix["guarded_pred"] == fixed_mix, v_mix

    # 6. Multiple Latin tokens in one line: all preserved -> accepted; one dropped/altered -> rejected
    raw_multi = "نمائیندہ صاحبان PPE/MPP/آج/NR۷/ریڈیو FR میرپور"
    fixed_multi = "نمائندہ صاحبان PPE/MPP/آج/NR۷/ریڈیو FR میرپور"
    v_m_ok = validate_correction(raw_multi, fixed_multi)
    assert v_m_ok["accepted"] and v_m_ok["guard_status"] == "accepted", v_m_ok

    v_m_drop = validate_correction(raw_multi, "نمائندہ صاحبان PPE/آج/NR۷/ریڈیو FR میرپور")
    assert not v_m_drop["accepted"] and "latin_token_mismatch" in v_m_drop["reasons"], v_m_drop

    v_m_swap = validate_correction(raw_multi, "نمائندہ صاحبان PPE/APP/آج/NR۷/ریڈیو FR میرپور")
    assert not v_m_swap["accepted"] and "latin_token_mismatch" in v_m_swap["reasons"], v_m_swap

    # 7. Punctuation and spacing around Latin tokens -> preserved cleanly without false rejection
    raw_punc = "انٹر بورڈ کو آڈینیشن کمیٹی IBCC) اور بورڈ آف گورنزز"
    fixed_punc = "انٹر بورڈ کوآرڈینیشن کمیٹی (IBCC) اور بورڈ آف گورنرز"
    v_punc = validate_correction(raw_punc, fixed_punc)
    assert v_punc["accepted"] and v_punc["guard_status"] == "accepted", v_punc

    raw_sp = "تبدیلی مضمون کا پروسیسOnlineہوگا۔"
    fixed_sp = "تبدیلی مضمون کا پروسیس Online ہوگا۔"
    v_sp = validate_correction(raw_sp, fixed_sp)
    assert v_sp["accepted"] and v_sp["guard_status"] == "accepted", v_sp

    raw_slash = "نمائیندگان PTV/APP، روزنامہ نوائے وقت"
    fixed_slash = "نمائندگان PTV / APP، روزنامہ نوائے وقت"
    v_slash = validate_correction(raw_slash, fixed_slash)
    assert v_slash["accepted"] and v_slash["guard_status"] == "accepted", v_slash


if __name__ == "__main__":
    failed = 0
    for fn in CHECKS:
        try:
            fn()
            print("PASS  " + fn.__name__)
        except Exception as e:
            failed += 1
            print(f"FAIL  {fn.__name__}: {e}")
    print(f"\n{len(CHECKS) - failed} / {len(CHECKS)} checks passed")
    sys.exit(1 if failed else 0)
