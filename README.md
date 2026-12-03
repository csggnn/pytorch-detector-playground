# pytorch-detector-playground

Playground for testing object detectors on conveyor-belt images. SAM 3 (text-prompted segmentation) is the first model under test.

## Requirements

uv installs the Python dependencies, including SAM 3 from [facebookresearch/sam3](https://github.com/facebookresearch/sam3) at the commit pinned in `pyproject.toml`. These are not managed by uv:

- **SAM 3 weights.** The [facebook/sam3](https://huggingface.co/facebook/sam3) checkpoint on Hugging Face is gated. Request access on the model page, then log in once with `uv run hf auth login`. The first run downloads the weights to `~/.cache/huggingface`.
- **NVIDIA GPU with CUDA.** torch comes from the CUDA 12.8 wheel index. Inference runs in bfloat16 on `cuda`. Tested on an 8 GB laptop GPU.
- **Tk** for the CLI plot window: `sudo apt install python3-tk`. Without it, matplotlib cannot open a window.

## Usage

Run commands from the repository root.

```
uv sync
uv run pytest                                                    # acceptance tests
uv run python -m detector_playground.cli data/samples/conveyor_3.jpg cardboard magazine "sheet of paper"
```

The CLI prints the detection count per prompt and plots each prompt's masks and boxes in one colour:

![Cardboard, magazine and sheet of paper detections on conveyor_3.jpg](docs/images/conveyor_3_detections.png)

## Development

Requirements: [uv](https://docs.astral.sh/uv/). It runs pre-commit and its hooks.

One-time setup:

```
uv sync
uvx pre-commit install
```

Commands:

```
uvx pre-commit run --all-files                                   # all hooks: hygiene, Ruff, shellcheck, gitleaks, zizmor
uv run pyright                                                   # type check
uv run pytest                                                    # acceptance tests (GPU and SAM 3 weights)
uvx pre-commit run ruff-fix --hook-stage manual --all-files      # apply Ruff lint fixes
uvx pre-commit run ruff-format-fix --hook-stage manual --all-files  # apply Ruff formatting
```

CI (`.github/workflows/ci.yml`) runs on each pull request and each push to `main`. Its `check` job runs the pre-commit hooks, `uv sync --locked` and pyright. The acceptance tests need a CUDA GPU and the gated weights, so they run locally only. `check` is a required status check on `main`.

Automation:

- Dependabot updates GitHub Actions, pre-commit hooks and uv packages weekly. Minor and patch updates merge automatically after CI passes.
- CodeRabbit reviews pull requests. Comment `@coderabbitai review` on a pull request to start a review.

### Changing SAM 3

SAM 3 changes live in a fork of `facebookresearch/sam3`. This project currently installs `facebookresearch/sam3` at a pinned commit. The fork becomes the pinned source after updating the pin in step 4, so CI and Dependabot can resolve it.

1. Fork once, clone the fork into `../sam3`, and add it as a remote:
   ```
   gh repo fork facebookresearch/sam3 --clone=false
   git clone https://github.com/<owner>/sam3.git ../sam3
   git -C ../sam3 remote add fork https://github.com/<owner>/sam3.git
   ```
2. While editing, install the checkout in editable mode. Set `sam3 = { path = "../sam3", editable = true }` in `[tool.uv.sources]` of `pyproject.toml`, then run `uv lock`. Edits in `../sam3` take effect without a reinstall. Do not commit this source: CI has no `../sam3`, so `uv sync --locked` fails there.
3. Commit the change in `../sam3` and push it: `git -C ../sam3 push fork <branch>`.
4. Pin the pushed commit: set `sam3 = { git = "https://github.com/<owner>/sam3", rev = "<commit sha>" }`, run `uv lock`, and commit `pyproject.toml` and `uv.lock`.

## License

MIT. See [LICENSE](LICENSE).
