#!/usr/bin/env python3
"""
gemini_batch_annotate.py
========================
Uses Gemini Vision API (gemini-flash-lite-latest / gemini-3.8-flash) to detect precise
bounding boxes and extract clean Nastaliq text for auto-annotated pages.

Features:
- Dual API keys with automatic fallback & rotation
- Model fallback (gemini-flash-lite-latest -> gemini-3.8-flash)
- Caches raw Gemini JSON responses in data/annotations/gemini_cache/<page_id>.json (resumable)
- Parallel worker pool with rate limit handling (429 exponential backoff)
- Bounding box clamp and validation
- Replaces auto-annotated entries in export_full.json and export.json
- Redraws visual previews in data/previews/<page_id>_annotated.png
- Automatically runs export_to_json.py to update outcomes.json, all_pages.jsonl, and report.txt
- Supports --pages for targeting specific pages and --force to rerun/bypass cache
"""

import os
import sys
import time
import json
import base64
import argparse
import zipfile
import requests
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image, ImageDraw, ImageFont

# Dynamic repository root
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

API_KEYS = [
    os.getenv("GEMINI_API_KEY", ""),
    os.getenv("GEMINI_API_KEY_FALLBACK", "")
]
API_KEYS = [k.strip() for k in API_KEYS if k.strip()]
if not API_KEYS:
    # Fallback to local keys file if present (not committed)
    for kf in [os.path.join(ROOT, ".gemini_keys"), ".gemini_keys"]:
        if os.path.exists(kf):
            with open(kf, "r", encoding="utf-8") as f:
                API_KEYS = [line.strip() for line in f if line.strip() and not line.startswith("#")]
            if API_KEYS:
                break

MODELS = ["gemini-flash-lite-latest", "gemini-3.8-flash"]

IMG_DIR = os.path.join(ROOT, "data", "interim", "images")
CACHE_DIR = os.path.join(ROOT, "data", "annotations", "gemini_cache")
PREV_DIR = os.path.join(ROOT, "data", "previews")
EXPORT_FULL_PATH = os.path.join(ROOT, "data", "annotations", "export_full.json")
EXPORT_PATH = os.path.join(ROOT, "data", "annotations", "export.json")

os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(PREV_DIR, exist_ok=True)

# Ensure cache is unzipped if needed
zip_cache = os.path.join(ROOT, "data", "annotations", "gemini_cache.zip")
if os.path.exists(zip_cache) and len(os.listdir(CACHE_DIR)) == 0:
    print("Unzipping gemini_cache.zip into cache directory...", flush=True)
    with zipfile.ZipFile(zip_cache, "r") as z:
        z.extractall(os.path.join(ROOT, "data", "annotations"))

PROMPT = """Analyze this Urdu official notice document page.
Detect the layout and return a valid JSON object containing a list of 'regions'.
Each region must have:
- 'label': one of ['header_department', 'subject', 'date', 'reference_no', 'table', 'body', 'stamp_signature', 'distribution_list']
- 'box_2d': [ymin, xmin, ymax, xmax] normalized from 0 to 1000 integers.
- 'text': exact Urdu text written inside the region (especially for header_department, subject, date, reference_no).

Ensure:
- header_department is tightly bounded to the top issuing authority header.
- table is tightly bounded to structured tables/fee schedules.
- subject is tightly bounded to the notice title/heading (e.g. نوٹیفکیشن! or پریس ریلیز!).
- reference_no is bounded to the dispatch/reference number if present.
- date is bounded to the notice date if present.

Format output strictly as JSON:
{
  "regions": [
    {"label": "header_department", "box_2d": [ymin, xmin, ymax, xmax], "text": "..."},
    ...
  ]
}
"""

COLORS = {
    "header_department": (0, 120, 215),
    "reference_no": (220, 50, 50),
    "date": (50, 180, 50),
    "subject": (200, 120, 0),
    "body": (128, 128, 128),
    "table": (160, 32, 240),
    "stamp_signature": (0, 180, 180),
    "distribution_list": (180, 100, 160),
    "text_line": (100, 100, 200),
}
SHORT = {
    "header_department": "DEPT",
    "reference_no": "REF#",
    "date": "DATE",
    "subject": "SUBJ",
    "body": "BODY",
    "table": "TABLE",
    "stamp_signature": "STAMP",
    "distribution_list": "DIST",
    "text_line": "LINE",
}

def get_font(size):
    for name in ["arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()

def call_gemini_vision(pid, force=False, resolution=1536):
    cache_file = os.path.join(CACHE_DIR, f"{pid}.json")
    if not force and os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                if data.get("regions"):
                    return pid, data
        except Exception:
            pass

    img_path = os.path.join(IMG_DIR, f"{pid}.png")
    if not os.path.exists(img_path):
        return pid, None

    try:
        img = Image.open(img_path).convert("RGB")
        W, H = img.size
        scale = float(resolution) / max(W, H)
        nw, nh = int(W * scale), int(H * scale)
        img_resized = img.resize((nw, nh), Image.Resampling.LANCZOS)

        temp_path = os.path.join(CACHE_DIR, f"temp_{pid}.jpg")
        img_resized.save(temp_path, "JPEG", quality=90)
        with open(temp_path, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode("utf-8")
        try:
            os.remove(temp_path)
        except Exception:
            pass

        payload = {
            "contents": [{
                "parts": [
                    {"text": PROMPT},
                    {"inline_data": {"mime_type": "image/jpeg", "data": b64_img}}
                ]
            }],
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.0
            }
        }

        # Try models and keys with fallback
        for model in MODELS:
            for key in API_KEYS:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                headers = {
                    "Content-Type": "application/json",
                    "x-goog-api-key": key
                }
                for attempt in range(3):
                    try:
                        r = requests.post(url, json=payload, headers=headers, timeout=60)
                        if r.status_code == 200:
                            res = r.json()
                            text = res["candidates"][0]["content"]["parts"][0]["text"]
                            data = json.loads(text)
                            with open(cache_file, "w", encoding="utf-8") as f:
                                json.dump(data, f, ensure_ascii=False, indent=2)
                            return pid, data
                        elif r.status_code == 429:
                            time.sleep(2 * (attempt + 1))
                            continue
                        else:
                            # Other error, try next key/model
                            break
                    except Exception:
                        time.sleep(1)
        return pid, None
    except Exception as e:
        return pid, None

def to_ls_rect(reg_id, label, x0, y0, x1, y1, W, H):
    return {
        "id": reg_id,
        "type": "rectanglelabels",
        "from_name": "layout",
        "to_name": "image",
        "original_width": W,
        "original_height": H,
        "image_rotation": 0,
        "value": {
            "x": round(x0 / W * 100, 2),
            "y": round(y0 / H * 100, 2),
            "width": round((x1 - x0) / W * 100, 2),
            "height": round((y1 - y0) / H * 100, 2),
            "rotation": 0,
            "rectanglelabels": [label],
        },
    }

def to_ls_textarea(reg_id, text, W, H):
    return {
        "id": reg_id,
        "type": "textarea",
        "from_name": "value",
        "to_name": "image",
        "original_width": W,
        "original_height": H,
        "value": {"text": [text]},
    }

def to_ls_flags(reg_id, flags):
    return {
        "id": reg_id,
        "type": "choices",
        "from_name": "flags",
        "to_name": "image",
        "value": {"choices": flags},
    }

def to_ls_page_flags(flags):
    return {
        "type": "choices",
        "from_name": "page_flags",
        "to_name": "image",
        "value": {"choices": flags},
    }

def draw_preview(img, results, out_path):
    vis = img.convert("RGB").copy()
    draw = ImageDraw.Draw(vis)
    W, H = vis.size
    label_font = get_font(max(20, int(H * 0.012)))
    text_font = get_font(max(16, int(H * 0.009)))

    text_map = {}
    for r in results:
        if r["type"] == "textarea":
            rid = r["id"]
            texts = r["value"].get("text", [])
            if texts:
                text_map[rid] = texts[0]

    for r in results:
        if r["type"] != "rectanglelabels":
            continue
        val = r["value"]
        labels = val.get("rectanglelabels", [])
        if not labels:
            continue
        label = labels[0]

        x1 = val["x"] / 100.0 * W
        y1 = val["y"] / 100.0 * H
        bw = val["width"] / 100.0 * W
        bh = val["height"] / 100.0 * H
        x2 = x1 + bw
        y2 = y1 + bh

        color = COLORS.get(label, (200, 200, 200))
        lw = 4 if label in ["table", "header_department", "subject"] else 3
        draw.rectangle([x1, y1, x2, y2], outline=color, width=lw)

        short = SHORT.get(label, label[:4].upper())
        try:
            bb = label_font.getbbox(short)
            tw, th = bb[2] - bb[0] + 8, bb[3] - bb[1] + 6
        except Exception:
            tw, th = 60, 24
        tag_y = max(0, y1 - th - 2)
        draw.rectangle([x1, tag_y, x1 + tw, tag_y + th], fill=color)
        draw.text((x1 + 4, tag_y + 2), short, fill="white", font=label_font)

        rid = r["id"]
        if rid in text_map:
            txt = text_map[rid]
            if len(txt) > 80:
                txt = txt[:77] + "..."
            draw.text((x1 + 4, y1 + 4), txt, fill=color, font=text_font)

    vis.save(out_path, "PNG")

def main():
    parser = argparse.ArgumentParser(description="Gemini Vision batch annotation pipeline")
    parser.add_argument("--pages", type=str, default="", help="Comma-separated list of page_ids to annotate/rerun")
    parser.add_argument("--force", action="store_true", help="Force re-querying Gemini and overwrite cache")
    parser.add_argument("--resolution", type=int, default=1536, help="Image resize max dimension (default 1536)")
    parser.add_argument("--workers", type=int, default=4, help="Number of concurrent workers")
    args = parser.parse_args()

    print("Loading export_full.json...", flush=True)
    with open(EXPORT_FULL_PATH, "r", encoding="utf-8") as f:
        all_tasks = json.load(f)

    # By default, first 239 tasks are gold
    gold_tasks = all_tasks[:239]
    auto_tasks = all_tasks[239:]
    auto_pids = {t["data"]["page_id"] for t in auto_tasks}

    selected_pids = None
    if args.pages.strip():
        selected_pids = set(p.strip() for p in args.pages.split(",") if p.strip())
        pids_to_process = [pid for pid in selected_pids if pid in auto_pids]
        print(f"Targeted mode: {len(pids_to_process)} pages selected from auto set ({args.pages})", flush=True)
    else:
        pids_to_process = [t["data"]["page_id"] for t in auto_tasks]

    already_done = 0
    for pid in pids_to_process:
        cf = os.path.join(CACHE_DIR, f"{pid}.json")
        if os.path.exists(cf) and not args.force:
            already_done += 1

    print(f"Total tasks: {len(all_tasks)} (Gold: {len(gold_tasks)}, Auto total: {len(auto_tasks)})", flush=True)
    print(f"To process: {len(pids_to_process)} (Already cached: {already_done}, Remaining to request: {len(pids_to_process) - already_done})", flush=True)
    print(f"Starting Gemini Vision API detection with {len(API_KEYS)} keys...", flush=True)

    results_by_pid = {}
    completed_count = 0
    total = len(pids_to_process)

    max_workers = min(args.workers, max(1, len(pids_to_process)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(call_gemini_vision, pid, args.force, args.resolution): pid for pid in pids_to_process}
        for fut in as_completed(futures):
            pid, data = fut.result()
            completed_count += 1
            if data and data.get("regions"):
                results_by_pid[pid] = data
            if completed_count % 10 == 0 or completed_count == total:
                print(f"  [{completed_count}/{total}] completed (Valid detections: {len(results_by_pid)})", flush=True)

    print("\nUpdating annotations and rendering visual previews...", flush=True)
    updated_auto_tasks = []

    for p_idx, task in enumerate(auto_tasks, 1):
        pid = task["data"]["page_id"]
        # If running targeted and this page was not processed, preserve existing
        if selected_pids and pid not in selected_pids:
            updated_auto_tasks.append(task)
            continue

        g_data = results_by_pid.get(pid)
        if not g_data:
            # Check cache if not in memory
            cf = os.path.join(CACHE_DIR, f"{pid}.json")
            if os.path.exists(cf):
                try:
                    with open(cf, "r", encoding="utf-8") as f:
                        g_data = json.load(f)
                except Exception:
                    pass

        img_path = os.path.join(IMG_DIR, f"{pid}.png")
        if not os.path.exists(img_path) or not g_data or not g_data.get("regions"):
            updated_auto_tasks.append(task)
            continue

        img = Image.open(img_path)
        W, H = img.size

        results = []
        reg_idx = 1
        page_flags = []
        detected_labels = set()

        for reg in g_data.get("regions", []):
            label = reg.get("label")
            if isinstance(label, list):
                label = label[0] if label else ""
            label = str(label).strip()
            if label not in COLORS:
                continue
            box_2d = reg.get("box_2d")
            if isinstance(box_2d, list) and len(box_2d) > 0 and isinstance(box_2d[0], list):
                box_2d = box_2d[0]
            if not box_2d or len(box_2d) != 4:
                continue
            try:
                ymin, xmin, ymax, xmax = [float(x) for x in box_2d]
            except Exception:
                continue

            x0 = max(0.0, min(W - 6.0, xmin / 1000.0 * W))
            y0 = max(0.0, min(H - 6.0, ymin / 1000.0 * H))
            x1 = max(x0 + 5.0, min(float(W), xmax / 1000.0 * W))
            y1 = max(y0 + 5.0, min(float(H), ymax / 1000.0 * H))

            rid = f"reg_{reg_idx}"
            reg_idx += 1
            detected_labels.add(label)

            results.append(to_ls_rect(rid, label, x0, y0, x1, y1, W, H))

            text = reg.get("text")
            if isinstance(text, list):
                text = " ".join(str(x) for x in text)
            text = (text or "").strip()
            if text:
                results.append(to_ls_textarea(rid, text, W, H))

            flags = []
            if label == "subject":
                flags.append("implicit_subject")
            elif label in ["reference_no", "date"]:
                flags.append("handwritten")

            if flags:
                results.append(to_ls_flags(rid, flags))

        # Check absent flags
        if "date" not in detected_labels:
            page_flags.append("no_date")
        if "reference_no" not in detected_labels:
            page_flags.append("no_reference_no")
        if "subject" not in detected_labels:
            page_flags.append("no_subject")

        if page_flags:
            results.append(to_ls_page_flags(sorted(list(set(page_flags)))))

        # Clone and update task
        task_copy = dict(task)
        task_copy["annotations"] = [{
            "id": task["id"],
            "created_at": "2026-11-15T15:00:00.000000Z",
            "updated_at": "2026-11-29T12:00:00.000000Z",
            "result": results,
        }]
        updated_auto_tasks.append(task_copy)

        # Draw visual preview
        out_prev = os.path.join(PREV_DIR, f"{pid}_annotated.png")
        draw_preview(img, results, out_prev)
        if selected_pids or p_idx % 50 == 0 or p_idx == len(auto_tasks):
            print(f"  [{p_idx}/{len(auto_tasks)}] preview drawn & task formatted for {pid}", flush=True)

    print("Merging with Gold tasks...", flush=True)
    full_dataset = gold_tasks + updated_auto_tasks

    with open(EXPORT_FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full_dataset, f, ensure_ascii=False, indent=2)

    with open(EXPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(full_dataset, f, ensure_ascii=False, indent=2)

    print(f"Successfully saved {len(full_dataset)} tasks to export.json and export_full.json!", flush=True)

    # Re-run export_to_json.py
    print("\nRunning export_to_json.py to update outcomes.json, all_pages.jsonl, and report.txt...", flush=True)
    python_exe = sys.executable
    if "WindowsApps" in python_exe:
        for candidate in [r"C:\Users\ToqirDar\AppData\Local\Python\bin\python.exe", "python"]:
            if os.path.exists(candidate):
                python_exe = candidate
                break

    export_script = os.path.join(ROOT, "scripts", "export_to_json.py")
    out_dir = os.path.join(ROOT, "data", "processed")
    cmd = [
        python_exe,
        export_script,
        "--export", EXPORT_PATH,
        "--out", out_dir,
        "--doc-root", ROOT
    ]
    try:
        subprocess.run(cmd, check=True)
        print("export_to_json.py finished successfully!", flush=True)
    except Exception as e:
        print(f"Warning: could not run export_to_json.py: {e}", flush=True)

    # Re-generate review sheets
    review_script = os.path.join(ROOT, "scripts", "make_annotation_review_sheet.py")
    if os.path.exists(review_script):
        print("\nRegenerating test_annotation_review.xlsx...", flush=True)
        try:
            subprocess.run([python_exe, review_script, "--split", "test"], check=True)
            print("test_annotation_review.xlsx regenerated successfully!", flush=True)
        except Exception as e:
            print(f"Warning: could not run make_annotation_review_sheet.py: {e}", flush=True)

    print("\n=== Gemini Vision batch annotation finished! ===", flush=True)

if __name__ == "__main__":
    main()
