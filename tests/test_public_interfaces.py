"""Checks for the selected public semantic interfaces; no datasets required."""

import json
from pathlib import Path
import tempfile
import unittest

from validate_semantics import validate_file, validate_record


ROOT = Path(__file__).resolve().parents[1]


def example(name):
    with (ROOT / "examples" / name).open(encoding="utf-8") as stream:
        return json.load(stream)


class PublicInterfaceTests(unittest.TestCase):
    def setUp(self):
        self.semantic = example("motion-social.json")
        self.filtering = example("interaction-filtering.json")

    def test_semantic_example(self):
        validate_record(self.semantic, "semantics")

    def test_filtering_example(self):
        validate_record(self.filtering, "filtering")

    def test_unknown_relation_is_rejected(self):
        self.semantic["relations"][0]["relation"] = "invalid_relation"
        with self.assertRaises(Exception):
            validate_record(self.semantic, "semantics")

    def test_invalid_confidence_is_rejected(self):
        self.filtering["decisions"][0]["confidence"] = 1.1
        with self.assertRaises(Exception):
            validate_record(self.filtering, "filtering")

    def test_duplicate_candidates_are_rejected(self):
        self.filtering["candidate_original_agent_ids"].append(
            self.filtering["candidate_original_agent_ids"][0]
        )
        with self.assertRaises(ValueError):
            validate_record(self.filtering, "filtering")

    def test_primary_agent_is_required(self):
        self.filtering["selected_original_agent_ids"] = self.filtering[
            "candidate_original_agent_ids"
        ][1:]
        with self.assertRaises(ValueError):
            validate_record(self.filtering, "filtering")

    def test_jsonl_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.jsonl"
            path.write_text(json.dumps(self.semantic) + "\n\n", encoding="utf-8")
            self.assertEqual(validate_file(path, "semantics"), 1)

    def test_empty_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.jsonl"
            path.write_text("\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                validate_file(path, "semantics")


if __name__ == "__main__":
    unittest.main()
