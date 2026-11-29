<p align="center">
  <img src="images/SIR-Transformer.png" alt="SIR-Transformer framework" width="100%">
</p>

<h1>SIR-Transformer</h1>

**Language-Guided Semantic Interaction Reasoning for Pedestrian Trajectory Prediction**

## Overview

SIR-Transformer combines motion evidence with language-guided semantic reasoning to identify behaviorally relevant neighbors and model their interactions. The physical–semantic interaction filtering mechanism combines physics-aware candidate selection with language-guided relevance assessment. Motion and social semantics guide a numerical trajectory predictor, whose relation-aware encoder models the distinct influences of retained neighbors.

The language model supplies semantic priors and filtering decisions. It does not directly decode future trajectory coordinates.

## Selected code release

This repository provides selected semantic interfaces and validation utilities from the project. The full prediction backbone, complete training and inference pipelines, trained weights, datasets, and generated semantic caches are not included in this release.

| File | Contents |
| --- | --- |
| `motion_vocab.py` | Motion-state vocabulary and index mappings |
| `llm_selector_schema.py` | Interaction-filtering schema and consistency checks |
| `schemas/motion-social.schema.json` | Structured motion and social relation response format |
| `schemas/interaction-filtering.schema.json` | Candidate retention decision format |
| `validate_semantics.py` | JSON/JSONL validation command |
| `examples/` | Small synthetic response examples |
| `tests/` | Dataset-free validation tests |

The JSON schemas are exported from the current project implementation. The examples are synthetic format demonstrations and are not experimental data or model predictions.

## Semantic interfaces

Motion states describe speed state, speed trend, and direction state. The canonical social relation labels are `none`, `parallel`, `following`, `approaching`, and `collision_risk`. The motion/social response schema also accepts the legacy `group_walking` label for compatibility.

Filtering records contain the candidate agent IDs, selected agent IDs, and one decision per candidate. The first candidate is the target pedestrian and must remain selected first. The selector validator checks duplicate IDs, candidate coverage, selected-agent consistency, confidence values, and the target-retention constraint.

Motion/social validation checks the JSON schema. It does not evaluate whether a relation is physically correct or useful for trajectory prediction. These utilities do not perform LLM reasoning or trajectory prediction.

## Quick start

The released utilities require Python 3.9 or later and `jsonschema`. PyTorch, a GPU, an API key, and trajectory datasets are not required.

```bash
python -m pip install -r requirements.txt
python validate_semantics.py --kind semantics --input examples/motion-social.json
python validate_semantics.py --kind filtering --input examples/interaction-filtering.json
python -m unittest discover -s tests -v
```

To check multiple responses, provide a `.jsonl` or `.ndjson` file containing one JSON object per line. Invalid or empty input returns a nonzero exit status.

## Benchmarks

The accompanying work studies pedestrian trajectory prediction on ETH–UCY, Stanford Drone Dataset (SDD), and NBA trajectories. This selected release is intended to document semantic interfaces; it does not provide an end-to-end benchmark reproduction package.

## Citation

Citation information will be added when the paper or preprint becomes publicly available.

## License

See [LICENSE](LICENSE) for the existing GNU General Public License v3.0 terms. Dataset and external service terms are separate from this code release.
