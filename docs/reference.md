# API reference

Everything is in the `design_generator` package. `design_generator.generate` needs the `sources/0c16ae7e/` folder described in [Installation](getting-started/installation.md) before it can be imported.

## `design_generator.model`

### `DesignGeneratorNet(input_dim=128, hidden_dim=256, output_dim=512)`

A `torch.nn.Module`: `fc1 = Linear(input_dim, hidden_dim)`, `ReLU`, `fc2 = Linear(hidden_dim, output_dim)`. `forward(x)` takes `(batch, 128)` and returns `(batch, 512)`.

```python
import torch
from design_generator.model import DesignGeneratorNet

model = DesignGeneratorNet()
print(model(torch.randn(1, 128)).shape)  # torch.Size([1, 512])
```

## `design_generator.dataset_builder`

| Name | What it does |
| :--- | :--- |
| `load_designs(directory)` | Loads the design JSON files in a directory |
| `vectorize_design(design_json, seed=42)` | Returns `(design_vector[128], component_vector[512])`. The seed sets NumPy's global random state; the output does not depend on it |
| `assign_labels(design_jsons)` | Returns integer labels into `DESIGN_TYPES` from which regions are present |
| `DESIGN_TYPES` | `landing`, `dashboard`, `blog` |

Command line: `python -m design_generator.dataset_builder --input-dir DIR --output FILE.npz [--seed 42] [--count N]`. `--count` limits how many designs are loaded.

## `design_generator.train`

| Name | What it does |
| :--- | :--- |
| `load_training_data(input_file)` | Loads the `.npz` file |
| `create_data_loader(design_vectors, component_vectors, batch_size)` | Yields batches |

Command line: `python -m design_generator.train --input FILE.npz [--epochs 5] [--batch-size 8] [--output model.pt] [--log-file loss.json] [--learning-rate 0.01]`. The optimiser is SGD and the loss is mean squared error. `--log-file` writes the loss per epoch as JSON.

## `design_generator.generate`

| Name | What it does |
| :--- | :--- |
| `load_model(model_path)` | Loads weights into `DesignGeneratorNet` in eval mode |
| `sample_design_embedding(design_type, design_types_list, rng)` | Returns 128 numbers from a standard normal distribution. The design type is ignored |
| `generate_design_spec(model, embedding, design_type_label)` | Returns the four regions and `design_type` |
| `inverse_vectorize_design(component_vector)` | Turns 512 numbers into four regions on a 1000 x 800 canvas |
| `generate_html(design_spec, index, output_dir)` | Writes `output_dir/index_<index>/index.html` through the external HTML step; returns the path, or `None` on failure |

Command line: `python -m design_generator.generate --model model.pt [--type landing] [--count 10] [--output ./] [--seed 42]` (also `python -m design_generator`).
