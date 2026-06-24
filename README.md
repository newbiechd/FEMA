# FEMA LLM Experiment Environment

This workspace contains a runnable scaffold for the 2026 FEMA / disaster-preparedness LLM survey simulation experiment described in `2026_LLM_model_group_experiment_design.md`.

## Quick Start

```bash
python3 -m venv .venv
. .venv/bin/activate
PYTHONPATH=src python -m fema_experiment.cli validate
PYTHONPATH=src python -m fema_experiment.cli run --dry-run --models Qwen3.5-0.8B --regime main --limit 2 --output outputs/scratch/dryrun.jsonl
PYTHONPATH=src python -m fema_experiment.cli evaluate --predictions outputs/scratch/dryrun.jsonl --output outputs/scratch/dryrun_metrics.json
```

The scaffold has no required third-party Python dependencies. Live model calls use an OpenAI-compatible Chat Completions endpoint through the Python standard library.

## Configure Live Calls

Copy `.env.example` to `.env` or export the variables in your shell:

```bash
export OPENAI_API_KEY="..."
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

Then run without `--dry-run`:

```bash
PYTHONPATH=src python -m fema_experiment.cli run --models Qwen3.5-0.8B --regime main --limit 10
```

Model provider IDs in `configs/models.json` are placeholders until each provider, exact model ID, revision, and structured-output support are verified.


## Local GPU Test

This machine has local GPU support enabled through the `local-transformers` provider. `Qwen3.5-0.8B` is configured to download weights from ModelScope by default:

```bash
scripts/install_modelscope_deps.sh
export MODELSCOPE_MODEL_ID=Qwen/Qwen3.5-0.8B
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli run --models Qwen3.5-0.8B --regime main --limit 1 --output outputs/scratch/qwen35_08b_local_test.jsonl
```

If the model is already stored locally, skip downloading and override it with `LOCAL_MODEL_ID`:

```bash
export LOCAL_MODEL_ID=/path/to/Qwen3.5-0.8B
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli run --models Qwen3.5-0.8B --regime main --limit 1 --output outputs/scratch/qwen35_08b_local_test.jsonl
```



## FEMA 2017 Source Files

Downloaded FEMA 2017 source materials are stored in `data/raw/fema/fema_national-household-survey-data_2017/`:

- `fema_national-household-survey-data_2017.xlsx`
- `fema_national-household-survey-data-codebook-with-weighting-overview_2017.xlsx`
- `fema_national-household-survey-survey-instrument_2017.pdf`
- `fema_national-household-survey-toplines_2017.xlsx`
- `fema_national-household-survey-executive-summary_2017.pdf`

Processed files for the current two main runs are stored in `data/processed/`:

- `fema2017_nhs.csv`
- `fema2017_household_plan_clean.jsonl`
- `fema2017_household_plan_strict_no_actions.jsonl`
- `fema2017_check_report.md`
- `fema2017_leakage_audit.md`

## Data Preparation

Regenerate the clean main dataset:

```bash
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli prepare-csv \
  --input data/processed/fema2017_nhs.csv \
  --mapping configs/fema2017_household_plan_mapping_clean.json \
  --output data/processed/fema2017_household_plan_clean.jsonl
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli validate-data --data data/processed/fema2017_household_plan_clean.jsonl
```

Regenerate the strict no-actions ablation dataset:

```bash
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli prepare-csv \
  --input data/processed/fema2017_nhs.csv \
  --mapping configs/fema2017_household_plan_mapping_strict_no_actions.json \
  --output data/processed/fema2017_household_plan_strict_no_actions.jsonl
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli validate-data --data data/processed/fema2017_household_plan_strict_no_actions.jsonl
```

Temporary local tests should write to `outputs/scratch/`. Retained main experiment outputs live under `outputs/main_experiments/`.

## Layout

- `configs/models.json`: model registry matching the experiment groups.
- `configs/regimes.json`: main, low-temperature robustness, and thinking ablation settings.
- `configs/disclosure_levels.json`: D0-D3 progressive disclosure specification.
- `outputs/main_experiments/`: retained main predictions, metrics, and reports.
- `outputs/scratch/`: recommended location for temporary dry-runs, speed tests, and local checks.
- `src/fema_experiment/`: runner, provider client, prompt builder, and metrics code.

## Input Data Format

Each respondent is one JSON object per line:

```json
{
  "respondent_id": "R001",
  "disclosures": {
    "D0": {"age": 42, "gender": "female", "region": "Gulf Coast"},
    "D1": {"income_band": "middle", "education": "college"},
    "D2": {"prior_disaster_exposure": "yes", "has_emergency_kit": "yes"},
    "D3": {"home_ownership": "owns", "evacuation_access": "car"}
  },
  "target_question": {
    "id": "preparedness_yes_no",
    "text": "Does this respondent have a household emergency plan?",
    "type": "binary",
    "allowed_answers": ["yes", "no"]
  },
  "target_answer": "yes"
}
```

D1 includes D0 fields, D2 includes D0-D1, and D3 includes all non-target fields.
