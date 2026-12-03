# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Playground for testing object detectors on conveyor-belt images. SAM 3 (text-prompted segmentation) is the first model under test. uv pins SAM 3 to a commit of `facebookresearch/sam3` in `[tool.uv.sources]` of `pyproject.toml`. torch comes from the CUDA 12.8 wheel index.

## Commands

```
uv sync
uv run python -m detector_playground.cli data/samples/conveyor_3.jpg cardboard magazine "sheet of paper"
uv run pytest tests/acceptance/test_look_for_items.py::test_cardboard_found_when_present
```

- Tests and the CLI need a CUDA GPU and the gated `facebook/sam3` weights (`uv run hf auth login` once). Inference runs in bfloat16 under `torch.autocast`.
- CI runs pre-commit, `uv sync --locked` and pyright. It does not run the tests.
- The `pytorch-detector-playground` script entry point (`detector_playground:main`) is a placeholder. The CLI is the `detector_playground.cli` module.
- Ruff runs from pre-commit hooks. It is not a project dependency.

## Architecture

- `detectors/sam3.py`: `Sam3Segmenter.segment(prompts, path)` returns `{prompt: {"masks", "boxes", "scores"}}` with tensors. It caches the image embedding of the last loaded path and resets prompts between calls.
- `visualization.py`: `plot_detections` draws each prompt's masks and boxes in one colour, picked by the prompt's position in the result dict.
- `tests/acceptance/` uses a DSL/driver split. Tests call `SortingLine.look_for(item, on=<scene name>)` (`dsl.py`). `Sam3Driver` (`driver.py`) maps scene names to images in `data/samples/` and returns one label per detection. A new detector gets a new driver. The tests stay unchanged.
- The acceptance test modules import `dsl` and `driver` as top-level modules, through pytest's rootdir sys.path insertion. One session-scoped fixture loads the model once.
- `learning/` and `learning-sam3/` are local teaching workspaces, excluded through `.git/info/exclude`. pyright checks `src` and `tests`.

## Development
<!-- setup-repo:start (rewritten by setup-repo sync) -->
- Checks: `uvx pre-commit run --all-files`.
- Commit hooks report Ruff findings and change nothing. Fixes: `uvx pre-commit run ruff-fix --hook-stage manual --all-files`, then `ruff-format-fix`.
- `main` accepts only pull requests that pass the `check` CI job.
<!-- setup-repo:end -->
- Tests and types: `uv run pytest` and `uv run pyright`.
- When commands, hooks or CI change, update the lines above this one and the Development docs.
