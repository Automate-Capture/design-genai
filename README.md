# DesignGenAI

DesignGenAI trains a small two-layer PyTorch network on page layouts (a header, sidebar, content area and footer, each a rectangle) and samples new layouts from it by feeding it random numbers.

**Status.** An experimental implementation, run from a source checkout. The repository contains training and generation code and no trained model. It records no measurement of how good the generated layouts are; the tests use small synthetic inputs.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)
[Documentation](https://automate-capture.github.io/design-genai/)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/figures/pipeline-dark.svg">
    <img src="docs/assets/figures/pipeline-light.svg" alt="Training: a design JSON of four rectangles becomes a 128-number input and a 512-number target, and a two-layer network DesignGeneratorNet is trained to map one to the other. Generation: a random 128-number vector goes through the trained network, the 512 numbers that come out are turned back into four rectangles, and an HTML step that is not included in the repository would render them." width="820">
  </picture>
</p>

A design here is a JSON file with the keys `header`, `sidebar`, `content` and `footer`, each `null` or `{"x", "y", "width", "height"}` in pixels. `dataset_builder` scales these onto a 1000 x 800 canvas and writes them into two vectors: a 128-number input and a 512-number target, which hold the same rectangle coordinates at different offsets. Colours are not read from the design; every present region gets the constant 0.5. `train` fits `DesignGeneratorNet` (`Linear`, `ReLU`, `Linear`, 128 to 256 to 512) to map input to target with SGD and mean squared error, and saves the weights.

`generate` draws a random 128-number vector from a standard normal distribution, runs it through the network and reads the 512 numbers back as four rectangles. **The design type is not used.** `--type landing` only checks that the name is one of `landing`, `dashboard` or `blog` and copies it into the output as `design_type`. Those three names are also how `dataset_builder` labels training designs, by which regions are present, and the labels are saved in the `.npz` file but `train` does not use them. The random inputs are not like the training inputs, which lie between 0 and 1, so what the network produces from them is whatever it extrapolates; the repository has no evaluation of it.

**"ANE".** The name refers to the Apple Neural Engine. `train.py` uses a function from the separate [ane-trainer](https://github.com/Automate-Capture/ane-trainer) package if it is installed and otherwise runs a plain PyTorch step on the CPU. That repository says nothing in it runs on the Neural Engine yet. `train.py` with `ane_trainer` installed is untested.

**Part of a small set.** The region dictionary it produces is the one [design2web](https://github.com/Automate-Capture/design2web) returns from `detect_layout_regions`. `generate.py` renders its output by calling `generate_html_structure`, `generate_css` and `write_output` from a `sources/0c16ae7e/` folder that is not in this repository; design2web's `html_generator.py` and `output_writer.py` define functions with those names. [design-loop-ai](https://github.com/Automate-Capture/design-loop-ai) looks for the same `sources/0c16ae7e/` folder, and [webgenai](https://github.com/Automate-Capture/webgenai) returns the same region format from a trained classifier.

## Install

The repository is not on PyPI. Clone it and install NumPy and PyTorch:

```bash
git clone https://github.com/Automate-Capture/design-genai.git
cd design-genai
pip install numpy torch
```

The repository is `design-genai`; the Python package is `design_generator`. Run the commands below from the checkout (Python 3.10 or later). `pip install -e .` works; use an editable install, because `generate` looks for `sources/` next to the package.

`design_generator.generate` loads three files at import time and fails with `FileNotFoundError` if they are missing, including for `python -m design_generator`. They are not in this repository. If you have a [design2web](https://github.com/Automate-Capture/design2web) checkout next to this one, copy its files:

```bash
mkdir -p sources/0c16ae7e
cp ../design2web/html_generator.py ../design2web/output_writer.py ../design2web/types.py sources/0c16ae7e/
```

(`types.py` is needed because those two files load it from their own folder.) Without this step only `design_generator.model`, `dataset_builder` and `train` can be used.

## Try it

This makes twenty toy layouts, trains for a few seconds on the CPU, and generates three pages. The toy data only shows that the pieces connect; it is not a dataset.

```python
# make_toy_designs.py
import json
from pathlib import Path

Path("designs").mkdir(exist_ok=True)
for i in range(20):
    h = 60 + 3 * i
    with_sidebar = i % 2 == 0
    design = {
        "header": {"x": 0, "y": 0, "width": 1000, "height": h},
        "sidebar": {"x": 0, "y": h, "width": 200 + 5 * i, "height": 640 - h} if with_sidebar else None,
        "content": {"x": 200 if with_sidebar else 0, "y": h, "width": 800 if with_sidebar else 1000, "height": 640 - h},
        "footer": {"x": 0, "y": 700, "width": 1000, "height": 100},
    }
    Path(f"designs/d{i}.json").write_text(json.dumps(design))
```

```bash
python make_toy_designs.py
python -m design_generator.dataset_builder --input-dir designs --output training_data.npz
python -m design_generator.train --input training_data.npz --epochs 20 --output model.pt
python -m design_generator.generate --model model.pt --type landing --count 3 --output out
```

The last command writes `out/index_0/index.html` to `out/index_2/index.html` (the program logs at warning level only, so it prints nothing on success). In two unseeded CPU runs of these commands (20 toy designs, 20 epochs) the final loss was between 0.0165 and 0.0178, a small drop from the first epoch, and layouts generated from the random inputs were not coherent: rectangles overlapped or had zero width. Those runs are not recorded in the repository. All page colours are grey (`rgb(128, 128, 128)`), because no colour is learned.

The spec can also be inspected without writing HTML (this still needs the `sources/` folder, for the import):

```python
import numpy as np
from design_generator.dataset_builder import DESIGN_TYPES
from design_generator.generate import generate_design_spec, load_model, sample_design_embedding

model = load_model("model.pt")
rng = np.random.default_rng(42)
embedding = sample_design_embedding("landing", DESIGN_TYPES, rng)
print(generate_design_spec(model, embedding, "landing"))
# {'header': {'x': ..., 'y': ..., 'width': ..., 'height': ...}, 'sidebar': ..., 'content': ..., 'footer': ..., 'design_type': 'landing'}
```

## Reference

### Modules

| Module | What it provides |
|---|---|
| `design_generator.model.DesignGeneratorNet(input_dim=128, hidden_dim=256, output_dim=512)` | The network. `forward(x)` takes `(batch, 128)` and returns `(batch, 512)` |
| `design_generator.dataset_builder` | `load_designs(directory)`, `vectorize_design(design_json, seed=42)` returning `(design_vector[128], component_vector[512])`, `assign_labels(design_jsons)`, constant `DESIGN_TYPES`. CLI flags `--input-dir`, `--output`, `--seed`, `--count` |
| `design_generator.train` | `load_training_data(input_file)`, `create_data_loader(design_vectors, component_vectors, batch_size)`. CLI flags `--input`, `--epochs` (5), `--batch-size` (8), `--output` (`model.pt`), `--log-file`, `--learning-rate` (0.01) |
| `design_generator.generate` | `load_model(model_path)`, `sample_design_embedding(design_type, design_types_list, rng)`, `generate_design_spec(model, embedding, design_type_label)`, `inverse_vectorize_design(component_vector)`, `generate_html(design_spec, index, output_dir)`. CLI flags `--model`, `--type` (`landing`), `--count` (10), `--output` (`./`), `--seed` (42) |

`--log-file` writes the loss per epoch as JSON.

### Repository layout

```
design_generator/    the package: model, dataset_builder, train, generate
tests/               pytest tests
docs/                MkDocs site source
paper/               write-up (see below)
docs/assets/figures/ the figure above, and src/figures.py that rebuilds it
```

### The paper in this repository

`paper/DesignGenAI-Young2026.pdf` (source `paper/main.tex`) is the organisation's write-up of this project, not an external paper. It reports results, for example that most generated pages had valid structure. No file in the repository records those results, so none are repeated here. This is one of the organisation's experimental implementations; published code alone does not establish independent reproduction or production readiness.

## Licence

MIT. See [LICENSE](LICENSE).
