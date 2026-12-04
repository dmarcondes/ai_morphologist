# tools/

## Operators

An operator is a directory `operators/<name>/` containing `operator.py`, which defines:

```python
def run(unit: dict) -> dict:
    # unit = {"id": str, "images": {"rgb": np.ndarray, "lwir": np.ndarray},
    #         "meta": {"rows": int, "cols": int, "month": str, "time_of_day": str}}
    # returns {"mines": np.ndarray (n, 3), rows [y, x, score] in pixels of the frame ((0, 3) when none), "threshold": float}
```

`data/<id>/` (`<id>`: `f0001` to `f0217`, numbered in the order of the flights, so consecutive ids are usually
consecutive frames of one flight) holds the two images (`rgb.npy`, `lwir.npy`, uint8 arrays of shape (512, 640, 3)),
the metadata (`frame.json`) and the targets (`frame_target.npz`: `boxes`, int32 (n, 4) rows `[y0, x0, y1, x1]`,
inclusive 0-based indices of the arrays' pixels; `classes`, the class of each box). Helper modules may sit next to `operator.py`.

The final operator is run by the organiser on each test frame in a sandbox with no network, one thread, read-only
access to `operators/final/` and to `tools/library/`, and the limits of `PROBLEM.md`. `unit["id"]` is always
`"unit"`: the operator is not told which frame it runs on. An answer not in the form above, or with more than 5,000
rows, counts as an empty answer, as does a frame over the limits of `PROBLEM.md` (1 minute, 4 GB of peak memory);
the operator's process cannot allocate more than 4 GB (a `MemoryError` beyond) and is killed after 2 minutes.

## Libraries

- Python 3.14 with numpy 2.3, scipy 1.16, scikit-image 0.26, networkx 3.7, numba 0.64, sympy 1.14, Pillow 12, imageio and tifffile; matplotlib 3.10 for figures. The same packages are available to the final operator.
- You may install other packages with `pip install --target tools/library <package>`; `tools/library/` is on the final operator's path.
