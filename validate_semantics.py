"""Validate the public SIR semantic interfaces without model weights or data."""

import argparse
import json
from pathlib import Path

from jsonschema import Draft7Validator

from llm_selector_schema import validate_llm_selector_response


ROOT = Path(__file__).resolve().parent
SCHEMAS = {
    "semantics": "motion-social.schema.json",
    "filtering": "interaction-filtering.schema.json",
}


def validate_record(record, kind):
    """Check semantic JSON structure, and selector consistency for filtering."""
    if kind not in SCHEMAS:
        raise ValueError("kind must be 'semantics' or 'filtering'")
    with (ROOT / "schemas" / SCHEMAS[kind]).open(encoding="utf-8") as stream:
        schema = json.load(stream)
    Draft7Validator(schema).validate(record)
    if kind == "filtering":
        validate_llm_selector_response(record)


def validate_file(path, kind):
    path = Path(path)
    count = 0
    with path.open(encoding="utf-8-sig") as stream:
        if path.suffix.lower() in {".jsonl", ".ndjson"}:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    validate_record(json.loads(line), kind)
                except Exception as exc:
                    raise ValueError("{}:{}: {}".format(path, line_number, exc)) from exc
                count += 1
        else:
            validate_record(json.load(stream), kind)
            count = 1
    if count == 0:
        raise ValueError("Input contains no records")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="A JSON or JSONL file")
    parser.add_argument("--kind", required=True, choices=sorted(SCHEMAS))
    args = parser.parse_args()
    try:
        count = validate_file(args.input, args.kind)
    except Exception as exc:
        parser.exit(1, "Validation failed: {}\n".format(exc))
    print("Validated {} {} record(s).".format(count, args.kind))


if __name__ == "__main__":
    main()
