# Architecture

DesignGenAI is four small modules in the `design_generator` package: read designs, define a network, train it, and sample from it. It learns to reproduce page-layout rectangles; it does not learn a mapping from a design type to a layout.

## Data flow

```mermaid
graph TD
    A[Design JSON files] --> B(dataset_builder);
    B --> C[training_data.npz];
    C --> D(train);
    D --> E[model.pt];
    E --> F(generate);
    R[Random 128-number vector] --> F;
    F --> G[Four rectangles];
    G --> H[HTML step in sources/0c16ae7e, not in this repository];
```

1. **Data preparation.** `dataset_builder` reads each design JSON (`header`, `sidebar`, `content`, `footer`, each `null` or `{"x", "y", "width", "height"}`), scales the rectangles onto a 1000 x 800 canvas and writes two vectors per design. The 128-number input vector holds each region in 32 numbers (x, y, width, height, then three colour values fixed at 0.5, then zeros). The 512-number target holds the same values at 128 numbers per region. It also writes a label per design (`dashboard` if there is a sidebar, `landing` if three or more regions are present, otherwise `blog`).
2. **Training.** `train` fits the network to map the input vector to the target vector with SGD and mean squared error. The labels in the `.npz` file are loaded but not used.
3. **Generation.** `generate` draws a random 128-number vector from a standard normal distribution, runs the network, and reads the 512 numbers back as four rectangles (a region whose four coordinates have absolute values summing to less than 0.1 becomes `None`; the rest are clamped to the canvas). The `--type` value is checked against `landing`, `dashboard`, `blog` and copied into the output as `design_type`; it does not change the layout. Random inputs are not like the training inputs, which lie between 0 and 1, so the output is whatever the network extrapolates.
4. **Rendering.** `generate` calls `generate_html_structure`, `generate_css` and `write_output` from `sources/0c16ae7e/`, a folder that is not in this repository. [design2web](https://github.com/Automate-Capture/design2web) has files with those function names.

## Modules

| Module | Role |
| :--- | :--- |
| `design_generator/model.py` | `DesignGeneratorNet`: `Linear(128, 256)`, `ReLU`, `Linear(256, 512)` |
| `design_generator/dataset_builder.py` | Loads design JSON files and writes `training_data.npz` |
| `design_generator/train.py` | Trains the network and saves the weights. Uses `train_step` and `maybe_convert_to_ane` from `ane_trainer` if installed, local fallbacks otherwise |
| `design_generator/generate.py` | Loads the weights, samples random inputs, converts outputs to rectangles and writes HTML through the external step |
| `design_generator/__main__.py` | `python -m design_generator` runs `generate.main` |
| `tests/` | pytest tests on small synthetic designs |

## Tests

The test suite has 159 tests. With the three design2web files copied into `sources/0c16ae7e/`, 158 passed and 1 failed in one run (about 3 minutes on a CPU). The failing test, `test_generation_count_and_validity`, checks that ten generated pages parse with Python's `HTMLParser` and that at least 8 are different; it passed when run alone. Model initialisation is not seeded, so that test can fail on some runs. Without the `sources/` folder, four test files fail on import and 65 tests run. Parsing with `HTMLParser` is a weak check of structure: it does not test nesting.
