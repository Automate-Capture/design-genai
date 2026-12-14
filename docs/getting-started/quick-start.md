# Quick start

This makes twenty toy layouts, trains for a few seconds on the CPU, and generates three pages. The toy data only shows that the pieces connect; it is not a dataset. Finish [Installation](installation.md) first, including the `sources/0c16ae7e/` step.

Save this as `make_toy_designs.py` in the checkout:

```python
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

Then run:

```bash
python make_toy_designs.py
python -m design_generator.dataset_builder --input-dir designs --output training_data.npz
python -m design_generator.train --input training_data.npz --epochs 20 --output model.pt
python -m design_generator.generate --model model.pt --type landing --count 3 --output out
```

The last command writes `out/index_0/index.html` to `out/index_2/index.html`. `train` logs the loss per epoch; `generate` logs at warning level only, so it prints nothing on success.

## What to expect

In two CPU runs of these commands (20 toy designs, 20 epochs, unseeded) the final loss was about 0.0165 to 0.0178, a small drop from the first epoch. Layouts generated from the random inputs were not coherent: rectangles overlapped or had zero width. These runs are not recorded in the repository. All page colours are grey (`rgb(128, 128, 128)`), because no colour is learned.

## Look at the layout without writing HTML

This still needs the `sources/` folder, for the import:

```python
import numpy as np
from design_generator.dataset_builder import DESIGN_TYPES
from design_generator.generate import generate_design_spec, load_model, sample_design_embedding

model = load_model("model.pt")
rng = np.random.default_rng(42)
embedding = sample_design_embedding("landing", DESIGN_TYPES, rng)
print(generate_design_spec(model, embedding, "landing"))
```

It prints a dictionary with the keys `header`, `sidebar`, `content`, `footer` (each `None` or `x`, `y`, `width`, `height`) and `design_type`.
