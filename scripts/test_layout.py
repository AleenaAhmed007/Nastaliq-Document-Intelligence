"""Layout regressions with tiny synthetic pages. No weights, network or dataset needed."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

import export_layout_annotations as dataset
import validate_layout_dataset as validation
from evaluate_layout import (check_protocol, error_boxes, score_page, select_confidence, summarize,
                             validation_thresholds)
from predict_layout import Detectors, open_page, page_record, pixel_box


def detection(name, coords, score=0.9):
    return {"class_name": name, "class_id": dataset.CLASSES.index(name),
            "bbox_xyxy": coords, "confidence": score}


class LayoutTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.image = Image.new("RGB", (100, 80), "white")
        self.path = self.root / "AJK_1234_p02.png"
        self.image.save(self.path)
        self.page = dict(page_id=self.path.stem, document_id="AJK_1234", image=self.path.name,
                         width=100, height=80, type="photo", source="AJK", split="train",
                         file="original.jpg", annotation_source="label_studio", has_lines=False,
                         regions=[dict(label="date", bbox=[0, 0, 20, 8])])
        self.args = SimpleNamespace(conf=0.25, line_conf=0.25, lines="lines.pt")

    def test_mapping_normalization_and_missing_lines(self):
        self.assertEqual(dataset.yolo_labels(self.page, dataset.TASKS["regions"]),
                         "2 0.10000000 0.05000000 0.20000000 0.10000000\n")
        self.assertEqual(dataset.task_pages([self.page], "lines"), [])
        self.page["regions"].clear()
        self.assertEqual(dataset.yolo_labels(self.page, dataset.CLASSES), "")

    def test_bad_boxes_and_duplicate_labels(self):
        for box in ([0, 0, 0, 3], [90, 10, 12, 5], [0, float("nan"), 2, 4]):
            self.page["regions"][0]["bbox"] = box
            with self.assertRaises(ValueError):
                dataset.yolo_labels(self.page, dataset.CLASSES)
        self.page["regions"] = [dict(label="body", bbox=[1, 2, 3, 4])] * 2
        with self.assertRaisesRegex(ValueError, "duplicate"):
            dataset.yolo_labels(self.page, dataset.CLASSES)

    def test_document_leakage(self):
        other = dict(self.page, page_id="AJK_1234_p01", image="AJK_1234_p01.png", split="val")
        rows = [dict(p, doc_id="AJK_1234", group="AJK_1234", width="100", height="80",
                     page="1", annotate="1") for p in (other, self.page)]
        with self.assertRaisesRegex(ValueError, "crosses splits"):
            dataset.check_splits([other, self.page], rows)

    def test_export_pairing_and_tampering(self):
        pages = [self.page]
        out = self.root / "data"
        with (patch.object(dataset, "ROOT", self.root), patch.object(dataset, "PAGES", self.path),
              patch.object(validation, "ROOT", self.root)):
            dataset.export(pages, out)
            validation.validate(out, pages)
            label = out / "regions/labels/train/AJK_1234_p02.txt"
            label.write_text("11 0 0 0 0")
            with self.assertRaisesRegex(ValueError, "labels do not match"):
                validation.validate(out, pages)
            label.unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                validation.validate(out, pages)

    def test_corrupt_image_and_original_coordinates(self):
        self.path.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "Cannot decode"):
            open_page(self.path)
        self.assertEqual(pixel_box([-1.5, 5.8, 101, 70.2], (100, 80)), [0, 5, 100, 71])
        for coords in ([1, 2, 1, 3], [101, 0, 103, 3], [float("inf"), 0, 3, 5]):
            self.assertIsNone(pixel_box(coords, (100, 80)))

    def test_detector_remaps_local_line_id_and_rejects_wrong_scale(self):
        data = SimpleNamespace(tolist=lambda: [[0.2, 2.6, 40.1, 18, 0.8, 0]])
        result = SimpleNamespace(orig_shape=(80, 100), boxes=SimpleNamespace(
            data=SimpleNamespace(cpu=lambda: data)))

        def predict(image, **kwargs):
            self.assertFalse(kwargs["agnostic_nms"])
            self.assertEqual(kwargs["conf"], self.args.line_conf)
            return [result]

        detectors = Detectors.__new__(Detectors)
        detectors.models = {"lines": (SimpleNamespace(predict=predict, names={0: "text_line"}), 640)}
        detectors.args = SimpleNamespace(**vars(self.args), iou=0.4, device="cpu")
        self.assertEqual(detectors.predict(self.image),
                         [detection("text_line", [0, 2, 41, 18], 0.8)])
        result.orig_shape = (640, 640)
        with self.assertRaisesRegex(ValueError, "different page size"):
            detectors.predict(self.image)

    def test_blank_and_overlapping_field_review_excludes_held_out(self):
        self.page["regions"] = [
            dict(id="date", label="date", bbox=[0, 0, 40, 20]),
            dict(id="ref", label="reference_no", bbox=[0, 0, 40, 20]),
        ]
        with patch.object(validation, "ROOT", self.root):
            flags = list(validation.review_candidates([self.page, dict(self.page, split="test")]))
        self.assertEqual([f["reason"] for f in flags],
                         ["little dark ink", "little dark ink", "field IoU > 0.8"])

    def test_columns_table_and_ocr_evidence(self):
        from ocr_image import layout_boxes
        boxes = [detection("body", [0, 0, 100, 80]), detection("table", [50, 0, 100, 50]),
                 detection("text_line", [5, 1, 30, 12]), detection("text_line", [52, 2, 62, 12]),
                 detection("text_line", [70, 3, 90, 13]), detection("text_line", [55, 24, 95, 35])]
        record = page_record(self.path, self.image, boxes, self.root)
        self.assertEqual(record["document_id"], "AJK_1234")
        self.assertEqual(record["page_number"], 2)
        first = record["lines"][0]
        self.assertEqual(first["region_ids"], ["DET_002", "DET_001"])
        self.assertEqual(first["region_type"], "table")
        with Image.open(first["crop_path"]) as crop:
            self.assertEqual(crop.size, (20, 10))
        rects = layout_boxes(record, self.path, 100, 80)
        self.assertEqual([r[0] for r in rects], [70, 52, 55, 5])
        self.assertEqual([r[-1] for r in rects], [0, 0, 1, 2])
        first["class_name"] = "body"
        with self.assertRaisesRegex(ValueError, "semantic"):
            layout_boxes(record, self.path, 100, 80)
        self.path.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "does not match"):
            layout_boxes(record, self.path, 100, 80)

    def test_regions_are_not_lines(self):
        result = page_record(self.path, self.image, [detection("body", [0, 0, 100, 80])], self.root)
        self.assertEqual(result["lines"], [])
        self.assertFalse((self.root / "crops").exists())

    def test_ap_one_to_one_class_and_coverage(self):
        box = [0, 0, 20, 8]
        predictions = [detection("body", box), detection("date", box), detection("date", box),
                       detection("text_line", box)]
        rec = score_page(self.page, predictions, self.args)
        metrics = summarize([rec], dataset.CLASSES)
        self.assertEqual(metrics["overall"]["map50_95"], 1)
        self.assertEqual(metrics["overall"]["precision"], 1/3)
        self.assertIsNone(metrics["classes"]["body"]["ap50"])
        self.assertEqual(metrics["classes"]["text_line"]["fp"], 0)
        self.assertEqual([p["status"] for p in error_boxes(rec)], ["confusion", "TP", "duplicate"])

    def test_ap_independent_of_operating_point(self):
        rec = score_page(self.page, [detection("date", [0, 0, 10, 8], 0.1)], self.args)
        metrics = summarize([rec], ["date"])["overall"]
        self.assertEqual(metrics["map50"], 1)
        self.assertAlmostEqual(metrics["map50_95"], 0.1)
        self.assertEqual(metrics["fn"], 1)
        self.assertEqual(error_boxes(rec)[0]["status"], "FN")
        self.assertEqual(validation_thresholds([rec], ["date"])["0.05"]["f1"], 1)

    def test_empty_predictions_and_missing_class(self):
        missed = score_page(self.page, [], self.args)
        scores = summarize([missed], ["date", "table"])
        self.assertEqual(scores["overall"]["map50"], 0)
        self.assertEqual(scores["classes"]["date"]["fn"], 1)
        self.assertIsNone(scores["classes"]["table"]["ap50"])
        no_gt = score_page(dict(self.page, regions=[]), [detection("table", [0, 1, 5, 10])], self.args)
        self.assertEqual(error_boxes(no_gt)[0]["status"], "FP")

    def test_threshold_selection_is_validation_only(self):
        rec = score_page(self.page, [detection("date", [0, 0, 20, 8], 0.15)], self.args)
        curves = {"conf": validation_thresholds([rec], ["date"])}
        settings = {"conf": 0.25, "line_conf": 0.25}
        with self.assertRaises(ValueError):
            select_confidence("test_unseen", [rec], settings, curves)
        self.assertEqual(error_boxes(rec)[0]["status"], "FN")
        select_confidence("val", [rec], settings, curves)
        self.assertEqual(settings["conf"], 0.15)
        self.assertEqual(error_boxes(rec)[0]["status"], "TP")

    def test_held_out_freeze_required(self):
        config = {"conf": 0.2}
        with self.assertRaises(ValueError):
            check_protocol("test", False, config, self.root)
        dataset.write_json(self.root / "freeze.json", config)
        check_protocol("test_unseen", False, config, self.root)
        with self.assertRaises(ValueError):
            check_protocol("test", False, {"conf": 0.3}, self.root)
        dataset.write_json(self.root / "metrics/test.json", {})
        with self.assertRaisesRegex(ValueError, "Already scored"):
            check_protocol("test", False, config, self.root)


if __name__ == "__main__":
    unittest.main()
