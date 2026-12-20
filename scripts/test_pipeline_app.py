#!/usr/bin/env python3
"""Checks for field extraction, fallback layout, and the FastAPI surface."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from pipeline.fields import extract_fields, guess_field_lines, page_text  # noqa: E402
from eval_fields import matches, run_page, score_page, summarise  # noqa: E402
from pipeline.layout import LayoutEngine, add_heuristic_regions, open_page  # noqa: E402


def test_extract_fields_from_layout_lines():
    record = {
        "detections": [
            {"class_name": "header_department", "confidence": 0.9, "bbox_xyxy": [10, 10, 200, 40], "detection_id": "DET_010"},
            {"class_name": "subject", "confidence": 0.8, "bbox_xyxy": [10, 50, 180, 80], "detection_id": "DET_011"},
            {"class_name": "date", "confidence": 0.7, "bbox_xyxy": [10, 200, 90, 230], "detection_id": "DET_012"},
            {"class_name": "reference_no", "confidence": 0.7, "bbox_xyxy": [100, 200, 220, 230], "detection_id": "DET_013"},
        ],
        "lines": [
            {"line_id": "LINE_001", "row": 0, "bbox_xyxy": [12, 12, 190, 38], "ocr_text": "آزاد جموں وکشمیر بورڈ میرپور"},
            {"line_id": "LINE_002", "row": 1, "bbox_xyxy": [12, 52, 170, 78], "ocr_text": "پریس ریلیز!"},
            {"line_id": "LINE_003", "row": 2, "bbox_xyxy": [12, 202, 88, 228], "ocr_text": "12-11-2026"},
            {"line_id": "LINE_004", "row": 2, "bbox_xyxy": [110, 202, 210, 228], "ocr_text": "8389-8400 / 2026"},
        ],
    }
    fields = extract_fields(record)
    assert "بورڈ" in fields["department"]["text"]
    assert fields["subject"]["text"] == "پریس ریلیز!"
    assert fields["date"]["text"] == "12-11-2026"
    assert "8389-8400" in fields["reference_no"]["text"]
    assert fields["department"]["source"] == "layout"


def test_heuristic_fields_and_page_text():
    lines = [
        {"line_id": "LINE_001", "row": 0, "bbox_xyxy": [10, 10, 200, 40], "ocr_text": "آزاد جموں وکشمیر انٹر میڈیٹ بورڈ"},
        {"line_id": "LINE_002", "row": 1, "bbox_xyxy": [10, 50, 160, 80], "ocr_text": "پریس ریلیز!"},
        {"line_id": "LINE_003", "row": 2, "bbox_xyxy": [10, 90, 180, 120], "ocr_text": "میٹرک امتحان کا شیڈول"},
        {"line_id": "LINE_004", "row": 3, "bbox_xyxy": [10, 200, 80, 230], "ocr_text": "25-03-2025",
         "tesseract_text": "11-03-2025"},
        {"line_id": "LINE_005", "row": 3, "bbox_xyxy": [90, 200, 180, 230], "ocr_text": "1255/2025"},
    ]
    guessed = guess_field_lines(lines)
    assert guessed["department"]["line_id"] == "LINE_001"
    assert guessed["subject"]["line_id"] == "LINE_002"
    assert guessed["date"]["line_id"] == "LINE_004"
    assert guessed["reference_no"]["line_id"] == "LINE_005"
    text = page_text(lines)
    assert "پریس ریلیز!" in text
    record = add_heuristic_regions({"detections": [
        {"class_name": "text_line", "bbox_xyxy": line["bbox_xyxy"], "detection_id": f"DET_{i:03d}"}
        for i, line in enumerate(lines, 1)
    ], "lines": lines})
    assert any(d["class_name"] == "date" for d in record["detections"])


@pytest.mark.parametrize("mode", ["yolo", "fallback"])
def test_layout_on_sample_page(tmp_path, monkeypatch, mode):
    monkeypatch.chdir(tmp_path)
    if mode == "fallback":
        monkeypatch.setattr("pipeline.layout.yolo_ready", lambda: False)
    sample = ROOT / "data" / "interim" / "images" / "AJK_0150_p01.png"
    image = open_page(sample)
    engine = LayoutEngine()
    record = engine.detect(sample, image, tmp_path)
    assert record["layout_mode"] == mode, record["settings"]
    if mode == "yolo":
        metrics = ROOT / "reports/layout/fields/metrics/val.json"
        expected = json.loads(metrics.read_text(encoding="utf-8"))["settings"]
        for key in ("regions_sha256", "lines_sha256", "region_views"):
            assert record["settings"][key] == expected[key]
        assert any(d["class_name"] == "header_department" for d in record["detections"])
    assert record["lines"]
    assert record["image_width"] == image.width
    assert Path(record["lines"][0]["crop_path"]).is_file()


def test_field_match_normalisation():
    assert matches("12-11-2026", "12-11-2026", "date", relaxed=False)
    assert matches("2025/1255", "1255/2025", "reference_no", relaxed=True)
    assert not matches("پریس ریلیز", "بورڈ میرپور", "subject", relaxed=True)


def test_wrong_value_counts_as_missed_target_and_extra_prediction():
    gold = {"fields": {"date": {"text": "01-05-2025"}, "subject": {"text": "نوٹس"}}}
    pred = {"fields": {"date": {"text": "02-05-2025"}, "subject": {"text": "نوٹس"}}}
    summary = summarise([score_page("p1", pred, gold), score_page("p2", gold, gold)], "exact")
    assert summary["date"]["fp"] == summary["date"]["fn"] == 1
    assert summary["micro"]["f1"] == 0.75
    assert summary["pages_matched"] == 1


def test_yolo_run_rejects_cached_fallback_page(tmp_path):
    target = tmp_path / "pages" / "sample"
    target.mkdir(parents=True)
    (target / "result.json").write_text('{"layout_mode":"fallback"}', encoding="utf-8")
    with pytest.raises(ValueError, match="cached engines differ"):
        run_page("sample", tmp_path)


def test_api_health_and_samples():
    from fastapi.testclient import TestClient
    from backend.app import app

    client = TestClient(app)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["ok"] is True
    assert health.json()["engines"]["layout"] == "yolo"
    samples = client.get("/api/samples")
    assert samples.status_code == 200
    assert samples.json()["samples"]
    page = client.get("/api/samples/AJK_0150_p01/image")
    assert page.status_code == 200
    home = client.get("/")
    assert home.status_code == 200
    assert "Nastaliq Document Intelligence" in home.text
    evaluation = client.get("/api/evaluation")
    assert evaluation.status_code == 200
    body = evaluation.json()
    assert body["ocr"]["test_cer"] == 0.082
    assert body["layout"]["map50"] > 0.6


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
