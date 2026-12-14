# Research notes

## What the project is

A small experiment in learning page layouts as numbers. A design is four rectangles (header, sidebar, content, footer). They are scaled onto a 1000 x 800 canvas and written into vectors, and a two-layer network is trained to map a 128-number input vector to a 512-number target vector holding the same rectangle coordinates at different offsets. Generation feeds the trained network random numbers and reads the output back as rectangles.

The paper in this repository (`paper/DesignGenAI-Young2026.pdf`) is the organisation's own write-up of this project, not an external publication.

## What was measured

Nothing beyond unit and integration tests on small synthetic designs. The repository has no trained model, no dataset of real designs and no evaluation of the generated layouts. In informal CPU runs on 20 toy designs the training loss fell by a small amount and the generated layouts were not coherent (overlapping rectangles, zero-width regions).

## What the earlier text claimed and the code does not support

- **Mapping from design type to layout.** The design type is not an input to the network. It is checked against three names and copied into the output.
- **"Over 80% structural validity" of ten generated pages.** No file in the repository records this. The test that comes closest only checks that pages parse with `HTMLParser` and that at least 8 of 10 differ.
- **Acceleration on the Apple Neural Engine.** `train` calls `ane_trainer` functions if that package is installed, and otherwise runs plain PyTorch on the CPU. No timing comparison exists in the repository.
- **A softmax output layer.** The network ends in a `Linear` layer with no softmax.
- **A reference-quality comparison with other design tools.** None was run.

## Open points

Colour is not learned (every present region is grey). The HTML renderer is not part of the repository. The random inputs used at generation lie outside the range of the training inputs.
