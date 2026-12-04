"""S2_B helper: exact 1-D k-means (copied from S2_B_truth.py)."""
import numpy as np
def kmeans1d(x, k):
    # exact optimal 1-D k-means by DP on sorted values
    xs = np.sort(x); n = len(xs); cs = np.concatenate([[0], np.cumsum(xs)]); cs2 = np.concatenate([[0], np.cumsum(xs ** 2)])
    def cost(a, b):  # [a,b)
        m = b - a; s = cs[b] - cs[a]; return cs2[b] - cs2[a] - s * s / m
    D = np.full((k + 1, n + 1), np.inf); B = np.zeros((k + 1, n + 1), int); D[0, 0] = 0
    for j in range(1, k + 1):
        for b in range(j, n + 1):
            a = np.arange(j - 1, b); m = b - a; sm = cs[b] - cs[a]
            v = D[j - 1, a] + cs2[b] - cs2[a] - sm * sm / m
            q = int(np.argmin(v)); D[j, b] = v[q]; B[j, b] = a[q]
    cuts = []; b = n
    for j in range(k, 0, -1): a = B[j, b]; cuts.append((a, b)); b = a
    cuts = cuts[::-1]; cent = np.array([xs[a:b].mean() for a, b in cuts])
    bounds = [(xs[a], xs[b - 1]) for a, b in cuts]
    lab = np.argmin(np.abs(x[:, None] - cent[None]), 1)
    return cent, lab, D[k, n], bounds
