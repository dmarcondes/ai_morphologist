# tools/

## Operators

An operator is a directory `operators/<name>/` containing `operator.py`, which defines:

```python
def run(unit: dict) -> dict:
    # unit = {"id": str, "images": {image_name: np.ndarray}, "meta": {image_name: dict}}
    # returns {image_name: {"mc": ..., "region_labels": ..., "region_scores": ...,
    #                       "mc_threshold": ..., "region_threshold": ...}}
```

`data/<woman>/` holds the images (`<image>.npy`), their metadata (`<image>.json`) and the targets
(`<image>_target.npz`). Helper modules may sit next to `operator.py`.

The final operator is run by the organiser on each test woman in a sandbox with no network, one thread, read-only
access to `operators/final/` and to `tools/library/`, and the limits of `PROBLEM.md`. The woman's id is `"unit"`.

## Libraries

- Python 3.14 with numpy 2.3, scipy 1.16, scikit-image 0.26, networkx 3.7, numba 0.64, sympy 1.14, Pillow 12, imageio and tifffile; matplotlib 3.10 for figures. The same packages are available to the final operator.
- You may install other packages with `pip install --target tools/library <package>`; `tools/library/` is on the final operator's path.
