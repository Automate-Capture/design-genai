#!/usr/bin/env python3
"""Figures for the README. Run: python3 figures.py  (writes next to this folder)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figkit import Fig  # noqa: E402

OUT = Path(__file__).resolve().parent.parent

W, GAP, X0, H = 140, 15, 20, 56


def col(i):
    return X0 + i * (W + GAP)


def row(f, y, items, prefix):
    """Boxes with a note under each; returns the ids."""
    ids = []
    for i, (title, sub, kind, note) in enumerate(items):
        id_ = f"{prefix}{i}"
        f.box(col(i), y, W, H, title, sub, kind=kind, id=id_)
        if note:
            f.text(col(i) + 2, y + H + 22, note, "note", width=W - 4)
        ids.append(id_)
    for a, b in zip(ids, ids[1:]):
        f.link(a, b)
    return ids


def pipeline() -> Fig:
    """Training on design JSON, then generation from a random vector."""
    f = Fig(
        800, 446,
        "Training: a design JSON of four rectangles becomes a 128-number input and a 512-number "
        "target, and a two-layer network DesignGeneratorNet is trained to map one to the other. "
        "Generation: a random 128-number vector goes through the trained network, the 512 numbers "
        "that come out are turned back into four rectangles, and an HTML step that is not "
        "included in the repository would render them.",
    )
    f.tag(20, 22, "Training")
    row(f, 36, [
        ("Design JSON", "4 regions", "plain", "header, sidebar, content, footer, each with x, y, width, height or null."),
        ("Vectorise", "dataset_builder.py", "plain", "Scaled to a 1000 x 800 canvas. Colours fixed at 0.5. Gives a 128-number input and a 512-number target."),
        ("Network", "DesignGeneratorNet", "accent", "128 > 256 > 512. Linear, ReLU, Linear. SGD, mean squared error, batches of 8 by default."),
        ("model.pt", "weights only", "plain", "No trained file is in the repository."),
    ], "t")
    f.tag(20, 262, "Generation")
    row(f, 276, [
        ("Random vector", "128 numbers", "plain", "Drawn from a standard normal. The design type is not used."),
        ("Trained net", "load_model", "plain", "Forward pass: 512 numbers."),
        ("Back to boxes", "generate.py", "plain", "inverse_vectorize_design: four blocks of 128 numbers become rectangles. A block near zero becomes null."),
        ("Region spec", "plus design_type", "plain", "Same region layout as design2web's detector returns."),
        ("HTML", "html_generator.py", "ghost", "Not in this repository: generate.py needs it from sources/0c16ae7e."),
    ], "g")
    return f


if __name__ == "__main__":
    print(pipeline().save(OUT / "pipeline"))
