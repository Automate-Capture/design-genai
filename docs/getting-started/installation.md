# Installation

The package is not on PyPI. Install it from a clone (Python 3.10 or later):

```bash
git clone https://github.com/Automate-Capture/design-genai.git
cd design-genai
pip install -e ".[dev]"
```

The repository is `design-genai`; the Python package is `design_generator`. The dependencies are NumPy and PyTorch (`pytest` and `ruff` with the `dev` extra).

## Files that `generate` needs

`design_generator.generate` loads `html_generator.py` and `output_writer.py` from `sources/0c16ae7e/` in the checkout at import time and fails with `FileNotFoundError` if they are missing. That includes `python -m design_generator`. They are not in this repository. If you have a [design2web](https://github.com/Automate-Capture/design2web) checkout next to this one, copy its files:

```bash
mkdir -p sources/0c16ae7e
cp ../design2web/html_generator.py ../design2web/output_writer.py ../design2web/types.py sources/0c16ae7e/
```

(`types.py` is needed because those two files load it from their own folder.) Without this step only `design_generator.model`, `dataset_builder` and `train` can be used. Because the folder is found relative to the checkout, use an editable install (`-e`) or run from the checkout.

## Optional: ane-trainer

`train` uses `train_step` and `maybe_convert_to_ane` from [ane-trainer](https://github.com/Automate-Capture/ane-trainer) if it is installed, and local fallbacks otherwise. The run with `ane_trainer` installed was not tested.
