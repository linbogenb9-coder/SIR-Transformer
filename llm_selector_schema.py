"""Schema and validation for frozen offline LLM selector caches.

Stage 1 semantic caches label the physically preselected top-K candidates.
This Stage 2 selector cache asks an LLM to reason over that already-small
semantic scene and freeze which candidates should be kept by the model.
"""
from __future__ import annotations

import json
from typing import Any, Dict, Mapping


SELECTOR_SCHEMA_VERSION = "selector_v1"
ID_SCHEMA = {"oneOf": [{"type": "integer"}, {"type": "string"}]}
INFLUENCE_TYPES = ("primary", "direct", "indirect", "context", "none")

LLM_SELECTOR_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "schema_version",
        "candidate_original_agent_ids",
        "selected_original_agent_ids",
        "decisions",
    ],
    "properties": {
        "schema_version": {"const": SELECTOR_SCHEMA_VERSION},
        "sample_id": {"type": "string"},
        "sample_fingerprint": {"type": "string"},
        "selector_signature": {"type": "string"},
        "candidate_original_agent_ids": {
            "type": "array",
            "minItems": 1,
            "items": ID_SCHEMA,
        },
        "selected_original_agent_ids": {
            "type": "array",
            "minItems": 1,
            "items": ID_SCHEMA,
        },
        "decisions": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["agent_id", "keep", "influence_type", "confidence", "reason"],
                "properties": {
                    "agent_id": ID_SCHEMA,
                    "keep": {"type": "boolean"},
                    "influence_type": {"enum": list(INFLUENCE_TYPES)},
                    "confidence": {"type": "number", "minimum": 0.0, "maximum": 1.0},
                    "reason": {"type": "string"},
                },
            },
        },
    },
}


class LLMSelectorSchemaError(ValueError):
    """Raised when a Stage 2 selector cache record is invalid."""


def _agent_key(agent_id: Any) -> str:
    return f"{type(agent_id).__name__}:{agent_id}"


def _schema_validate(payload: Mapping[str, Any]) -> None:
    try:
        import jsonschema  # type: ignore
    except Exception:
        return
    try:
        jsonschema.validate(instance=payload, schema=LLM_SELECTOR_SCHEMA)
    except Exception as exc:
        raise LLMSelectorSchemaError(f"LLM selector schema validation failed: {exc}") from exc


def validate_llm_selector_response(payload: Mapping[str, Any]) -> Mapping[str, Any]:
    if not isinstance(payload, Mapping):
        raise LLMSelectorSchemaError("LLM selector response must be a JSON object")

    if payload.get("schema_version") != SELECTOR_SCHEMA_VERSION:
        raise LLMSelectorSchemaError(
            f"Unsupported schema_version={payload.get('schema_version')!r}; "
            f"expected {SELECTOR_SCHEMA_VERSION!r}"
        )
    _schema_validate(payload)

    candidates = list(payload.get("candidate_original_agent_ids", []))
    selected = list(payload.get("selected_original_agent_ids", []))
    decisions = list(payload.get("decisions", []))
    if not candidates:
        raise LLMSelectorSchemaError("candidate_original_agent_ids must be non-empty")
    if not selected:
        raise LLMSelectorSchemaError("selected_original_agent_ids must be non-empty")

    candidate_keys = [_agent_key(x) for x in candidates]
    selected_keys = [_agent_key(x) for x in selected]
    if len(set(candidate_keys)) != len(candidate_keys):
        raise LLMSelectorSchemaError("candidate_original_agent_ids contains duplicates")
    if len(set(selected_keys)) != len(selected_keys):
        raise LLMSelectorSchemaError("selected_original_agent_ids contains duplicates")
    if selected_keys[0] != candidate_keys[0]:
        raise LLMSelectorSchemaError("The primary pedestrian must remain selected first")
    missing_selected = set(selected_keys) - set(candidate_keys)
    if missing_selected:
        raise LLMSelectorSchemaError(
            "selected_original_agent_ids must be a subset of candidate_original_agent_ids"
        )

    decision_keys = []
    keep_keys = []
    for idx, item in enumerate(decisions):
        if not isinstance(item, Mapping):
            raise LLMSelectorSchemaError(f"decisions[{idx}] must be an object")
        key = _agent_key(item.get("agent_id"))
        if key not in set(candidate_keys):
            raise LLMSelectorSchemaError(f"decisions[{idx}] has unknown agent_id={item.get('agent_id')!r}")
        decision_keys.append(key)
        if not isinstance(item.get("keep"), bool):
            raise LLMSelectorSchemaError(f"decisions[{idx}].keep must be boolean")
        if item.get("influence_type") not in INFLUENCE_TYPES:
            raise LLMSelectorSchemaError(f"decisions[{idx}].influence_type is invalid")
        conf = item.get("confidence")
        if not isinstance(conf, (int, float)) or not 0.0 <= float(conf) <= 1.0:
            raise LLMSelectorSchemaError(f"decisions[{idx}].confidence must be in [0, 1]")
        if not isinstance(item.get("reason"), str) or not item.get("reason").strip():
            raise LLMSelectorSchemaError(f"decisions[{idx}].reason must be a non-empty string")
        if item["keep"]:
            keep_keys.append(key)

    if len(set(decision_keys)) != len(decision_keys):
        raise LLMSelectorSchemaError("decisions contains duplicate agent_id entries")
    if set(decision_keys) != set(candidate_keys):
        raise LLMSelectorSchemaError("decisions must cover every candidate_original_agent_ids entry")
    if set(keep_keys) != set(selected_keys):
        raise LLMSelectorSchemaError("selected_original_agent_ids must match decisions where keep=true")

    return payload


def canonicalize_selector_response(payload: Mapping[str, Any]) -> Dict[str, Any]:
    validate_llm_selector_response(payload)
    return json.loads(json.dumps(payload, ensure_ascii=False, sort_keys=True))
