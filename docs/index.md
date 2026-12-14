# DesignGenAI

DesignGenAI trains a small two-layer PyTorch network on page layouts (a header, sidebar, content area and footer, each a rectangle) and samples new layouts from it by feeding it random numbers.

!!! note "Status"
    An experimental implementation, run from a source checkout. The repository contains training and generation code and no trained model. It records no measurement of how good the generated layouts are; the tests use small synthetic inputs.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/pipeline-dark.svg">
  <img src="assets/figures/pipeline-light.svg" alt="Training: a design JSON of four rectangles becomes a 128-number input and a 512-number target, and a two-layer network is trained to map one to the other. Generation: a random 128-number vector goes through the trained network, the 512 numbers that come out are turned back into four rectangles, and an HTML step that is not included in the repository would render them." width="820">
</picture>

## What it does

- **`dataset_builder`** reads design JSON files (keys `header`, `sidebar`, `content`, `footer`, each `null` or `{"x", "y", "width", "height"}` in pixels), scales them onto a 1000 x 800 canvas and writes a 128-number input vector and a 512-number target vector per design to an `.npz` file.
- **`train`** fits `DesignGeneratorNet` (`Linear`, `ReLU`, `Linear`; 128 to 256 to 512) with SGD and mean squared error and saves the weights.
- **`generate`** draws a random 128-number vector from a standard normal distribution, runs the network and reads the 512 numbers back as four rectangles. The design type (`landing`, `dashboard`, `blog`) is checked against that list and copied into the output; it does not change the layout.

Colours are not learned. Every present region gets the constant 0.5, so the generated pages are grey.

## Limits

- No trained model and no evaluation of the generated layouts are in the repository. The earlier claim of "over 80% structural validity" has no recorded result behind it.
- `generate` imports `html_generator.py` and `output_writer.py` from a `sources/0c16ae7e/` folder that is not in the repository. Without them the module fails on import. See [Installation](getting-started/installation.md).
- "ANE" refers to the Apple Neural Engine. `train` calls a function from the separate `ane-trainer` package if it is installed and otherwise runs a plain PyTorch step on the CPU. No Neural Engine run was made.

## Pages

- [Installation](getting-started/installation.md) and [Quick start](getting-started/quick-start.md): the commands, run end to end on toy data.
- [Architecture](architecture.md): the modules and the data flow.
- [API reference](reference.md): the functions and command-line flags.
- [Research](research.md): what the project is and what it does not show.
