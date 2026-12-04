#!/usr/bin/env python3
"""Organiser, locally: pack the prepared AMLID frames for the upload to Gadi, in two files.
  train.npz        the 217 January frames the lab is given: ids, rgb, lwir, boxes and classes (flat, nbox per frame)
  test_images.npz  the 880 sealed May frames: ids, rgb, lwir only. Their targets are not read and never leave this machine.
Usage: pack_data.py <prepared dir> <out dir>"""
import json, os, sys
import numpy as np

src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
man = json.load(open(os.path.join(src, "manifest.json")))
for split, name, with_targets in (("train", "train", True), ("test", "test_images", False)):
    ids = sorted(os.listdir(os.path.join(src, split))); assert ids == sorted(man[split]), split
    rgb = np.empty((len(ids), 512, 640, 3), np.uint8); lwir = np.empty_like(rgb)      # filled in place: one copy in memory
    for k, u in enumerate(ids):
        rgb[k] = np.load(os.path.join(src, split, u, "rgb.npy")); lwir[k] = np.load(os.path.join(src, split, u, "lwir.npy"))
    out = dict(ids=np.array(ids), rgb=rgb, lwir=lwir)
    if with_targets:
        tg = [np.load(os.path.join(src, split, u, "frame_target.npz"), allow_pickle=False) for u in ids]
        out.update(boxes=np.concatenate([t["boxes"].reshape(-1, 4) for t in tg]).astype(np.int32),
                   classes=np.concatenate([t["classes"].astype(str) for t in tg]), nbox=np.array([len(t["boxes"]) for t in tg]))
    np.savez(os.path.join(dst, f"{name}.npz"), **out)
    print(name, rgb.shape, lwir.shape, f"{int(out['nbox'].sum())} boxes" if with_targets else "no targets", flush=True)
