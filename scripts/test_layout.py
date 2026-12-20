"""Layout regressions with tiny synthetic pages. No weights, network or dataset needed."""
import argparse
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

import export_layout_annotations as dataset
import layout_field_review as review
import validate_layout_dataset as validation
from evaluate_layout import (check_protocol, error_boxes, score_page, select_confidence, summarize,
                             validation_thresholds)
from predict_layout import (
    Detectors, detector_args, detector_settings, field_confidence, fuse_scales, image_sizes,
    open_page, page_record, pixel_box,
)
from train_layout_yolo import region_subset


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
        self.args = SimpleNamespace(conf=0.25, line_conf=0.25, lines="lines.pt", line_height_scale=1.0)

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

    def test_source_filter_only_affects_training(self):
        pages = [self.page, dict(self.page, annotation_source="gemini", page_id="other")]
        pages.extend(dict(self.page, page_id=s, split=s) for s in ("val", "test", "test_unseen"))
        folder = self.root / "regions"
        config = region_subset(pages, folder, self.root, "label_studio")
        data = json.loads(config.read_text(encoding="utf-8"))
        selected = Path(data["train"]).read_text(encoding="utf-8").splitlines()
        self.assertEqual(selected, [(folder / "images/train" / self.path.name).resolve().as_posix()])
        self.assertEqual(data["names"], list(dataset.TASKS["regions"]))
        for split in ("val", "test", "test_unseen"):
            self.assertEqual(data[split], f"images/{split}")
        with self.assertRaisesRegex(ValueError, "No training pages"):
            region_subset(pages[1:], folder, self.root, "label_studio")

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

    def test_fusion_keeps_nested_labels_and_counts_each_resolution_once(self):
        a = detection("text_line", [0, 0, 20, 8], 0.9)
        duplicate = detection("text_line", [1, 0, 21, 8], 0.7)
        b = detection("text_line", [4, 0, 24, 8], 0.3)
        body = detection("body", [0, 0, 20, 8], 0.8)
        line, region = fuse_scales([[a, duplicate, body], [b]], 0.4)
        self.assertEqual(line["bbox_xyxy"], [1, 0, 21, 8])
        self.assertAlmostEqual(line["confidence"], 0.6)
        self.assertEqual(region["class_name"], "body")
        self.assertAlmostEqual(region["confidence"], 0.4)
        self.assertEqual(fuse_scales([[], []], 0.4), [])

    def test_multiscale_inference_threshold_matches_evaluation(self):
        detectors = Detectors.__new__(Detectors)
        detectors.models = {"lines": (None, image_sizes("640,768"))}
        detectors.args = SimpleNamespace(**vars(self.args), iou=0.4)
        boxes = [[detection("text_line", [0, 0, 20, 8], 0.4)], []]
        with patch.object(detectors, "_view", side_effect=boxes * 2):
            self.assertEqual(detectors.predict(self.image), [])
            ranked = detectors.predict(self.image, for_ap=True)
        self.assertEqual(ranked[0]["confidence"], 0.2)
        self.assertEqual(image_sizes("640"), 640)
        with self.assertRaises(argparse.ArgumentTypeError):
            image_sizes("640,640")

    def test_region_ensemble_does_not_change_line_votes(self):
        detectors = Detectors.__new__(Detectors)
        detectors.models = {"regions": ("primary", 448), "lines": ("lines", [640, 768])}
        detectors.region_views = [("extra", 640)]
        detectors.args = SimpleNamespace(**vars(self.args), iou=0.55, region_fusion_iou=0.5)
        # IoU = 0.5: the regions fuse but the lines remain two independent votes.
        boxes = [[detection(name, [x, 0, x+30, 10], 0.8)]
                 for name in ("date", "text_line") for x in (0, 10)]
        with patch.object(detectors, "_view", side_effect=boxes):
            results = detectors.predict(self.image)
        self.assertEqual(results[0], detection("date", [5, 0, 35, 10], 0.8))
        self.assertEqual([d["confidence"] for d in results], [0.8, 0.4, 0.4])

    def test_ensemble_settings_lock_weights_and_operating_points(self):
        parser = argparse.ArgumentParser()
        detector_args(parser)
        base = ["--regions", str(self.path)]
        original = detector_settings(parser.parse_args(base))
        self.assertNotIn("region_views", original)
        extra = self.root / "extra.pt"
        extra.write_bytes(b"first")
        args = parser.parse_args(base + ["--region-view", str(extra), "640",
                                        "--region-fusion-iou", "0.5", "--field-conf", "date=0.1"])
        settings = detector_settings(args)
        self.assertEqual(settings["region_fusion_iou"], 0.5)
        self.assertEqual(settings["field_conf"], {"date": 0.1})
        self.assertEqual(settings["region_views"], [{"sha256": dataset.digest(extra), "size": 640}])
        extra.write_bytes(b"second")
        self.assertNotEqual(settings, detector_settings(args))

    def test_blank_and_overlapping_field_review_excludes_held_out(self):
        self.page["regions"] = [
            dict(id="date", label="date", bbox=[0, 0, 40, 20]),
            dict(id="ref", label="reference_no", bbox=[0, 0, 40, 20]),
        ]
        with patch.object(validation, "ROOT", self.root):
            flags = list(validation.review_candidates([self.page, dict(self.page, split="test")]))
        self.assertEqual([f["reason"] for f in flags],
                         ["little dark ink", "little dark ink", "field IoU > 0.8"])

    def review_task(self):
        self.page["regions"][0]["id"] = "date1"
        with patch.object(review, "ROOT", self.root):
            task = review.make_task(self.page, set(), dataset.digest(self.path))
        task["annotations"] = [{"result": [
            *task["predictions"][0]["result"],
            {"from_name": "review", "to_name": "image", "type": "choices",
             "value": {"choices": ["checked_all_three", "no_reference_no", "no_stamp_signature"]}}
        ]}]
        return task

    def test_correction_copy_preserves_other_classes_and_original_labels(self):
        self.page["regions"].append(dict(id="b", label="body", bbox=[0, 0, 20, 8]))
        self.page["regions"].append(dict(id="l", label="text_line", bbox=[0, 0, 20, 8]))
        self.assertEqual(list(review.conflicts(self.page)), ["same box: body / date"])
        task = self.review_task()
        with self.assertRaisesRegex(ValueError, "identical"):
            review.reviewed_regions(self.page, task["annotations"][0])
        task["annotations"][0]["result"][0]["value"]["width"] = 15
        export = self.root / "human.json"
        dataset.write_json(export, [task])
        with (patch.object(review, "ROOT", self.root), patch.object(review, "PAGES", self.path),
              patch.object(dataset, "ROOT", self.root), patch.object(dataset, "PAGES", self.path)):
            corrections = review.training_corrections([self.page], export)
            dataset.export([self.page], self.root / "dataset")
        self.assertEqual(corrections[self.path.stem][:2], self.page["regions"][1:])
        original = self.root / "dataset/regions"
        run = self.root / "run"
        region_subset([self.page], original, run, "label_studio", corrections)
        listing = Path((run / "train.txt").read_text().strip())
        self.assertEqual(listing.read_bytes(), self.path.read_bytes())
        label = Path("labels/train") / (self.path.stem + ".txt")
        self.assertIn("0.15000000", (run / "reviewed" / label).read_text())
        self.assertIn("0.20000000", (original / label).read_text())

    def test_reviews_reject_unconfirmed_or_invalid_edits(self):
        for flag in ("no_date", "contains_personal_data", "skip_bad_image", "unknown"):
            ann = self.review_task()["annotations"][0]
            ann["result"][1]["value"]["choices"].append(flag)
            with self.assertRaises(ValueError):
                review.reviewed_regions(self.page, ann)
        ann = self.review_task()["annotations"][0]
        ann["result"].pop()
        with self.assertRaisesRegex(ValueError, "confirmation"):
            review.reviewed_regions(self.page, ann)
        for key, value in (("width", 0), ("x", 90), ("rotation", 10)):
            ann = self.review_task()["annotations"][0]
            ann["result"][0]["value"][key] = value
            with self.assertRaises(ValueError):
                review.reviewed_regions(self.page, ann)

    def test_reviews_reject_leakage_stale_or_ambiguous_tasks(self):
        task = self.review_task()
        export = self.root / "human.json"
        with patch.object(review, "ROOT", self.root), patch.object(review, "PAGES", self.path):
            for split in ("val", "test", "test_unseen"):
                dataset.write_json(export, [task])
                with self.assertRaisesRegex(ValueError, "only eligible"):
                    review.training_corrections([dict(self.page, split=split)], export)
            for tasks in ([dict(task, annotations=[])], [task, task],
                          [dict(task, data=dict(task["data"], image_sha256="stale"))]):
                dataset.write_json(export, tasks)
                with self.assertRaises(ValueError):
                    review.training_corrections([self.page], export)

    def test_line_height_calibration_preserves_region_and_thin_lines(self):
        detectors = Detectors.__new__(Detectors)
        detectors.models = {"regions": (None, 448), "lines": (None, 768)}
        detectors.args = self.args
        detectors.args.line_height_scale = 0.86
        original = [5, 10, 75, 60]
        thin = [0, 0, 80, 1]
        views = [[detection("body", original)],
                 [detection("text_line", original), detection("text_line", thin)]]
        with patch.object(detectors, "_view", side_effect=views):
            predictions = detectors.predict(self.image)
        self.assertEqual([d["bbox_xyxy"] for d in predictions],
                         [original, [5, 14, 75, 56], thin])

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

    def test_field_thresholds_preserve_ranked_ap_and_other_classes(self):
        for value in ("text_line=0.4", "date=0.1,date=0.2", "date=nan", "date=0"):
            with self.assertRaises(argparse.ArgumentTypeError):
                field_confidence(value)
        self.args.field_conf = field_confidence("date=0.1,reference_no=0.5")
        detectors = Detectors.__new__(Detectors)
        detectors.args = self.args
        boxes = [detection(n, [0, 0, 20, 8], score) for n, score in
                 (("date", 0.15), ("body", 0.15), ("reference_no", 0.3))]
        for size in (448, [448, 512]):
            detectors.models = {"regions": (None, size)}
            self.args.iou = 0.55
            with patch.object(detectors, "_view", return_value=boxes):
                self.assertEqual(detectors.predict(self.image), boxes[:1])
                record = score_page(self.page, detectors.predict(self.image, for_ap=True), self.args)
            self.assertEqual(len(record["ranked"]), 3)
            self.assertEqual([d["class_name"] for d in error_boxes(record)], ["date"])
            config = {"conf": 0.25, "line_conf": 0.25, "field_conf": {"date": 0.5}}
            select_confidence("val", [record], config, {"date": validation_thresholds([record], ["date"])})
            self.assertEqual(config["field_conf"]["date"], 0.15)
            self.assertEqual(config["conf"], 0.25)
            self.assertEqual(summarize([record], ["date"])["overall"]["map50"], 1)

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
