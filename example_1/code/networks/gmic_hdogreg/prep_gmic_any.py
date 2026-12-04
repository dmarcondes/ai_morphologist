"""Organiser only. Write Cyprus recent views as GMIC inputs: png16, chest wall on the left (GMIC's left-breast
orientation, horizontal_flip NO), exam list with L-CC / L-MLO = the woman's recent views."""
import os, sys, pickle, numpy as np, imageio
split, out = sys.argv[1], sys.argv[2]; D = split if split.startswith("/") else f"/home/user/medical_data/cyprus/prepared/{split}"
exams = []
for u in sorted(os.listdir(D)):
    ex = {"horizontal_flip": "NO", "L-CC": [], "L-MLO": [], "R-CC": [], "R-MLO": [], "uid": u,
          "cancer_label": {"benign": 0, "right_benign": 0, "malignant": 0, "left_benign": 0, "unknown": 0, "right_malignant": 0, "left_malignant": 0}}
    for v, key in (("CC_recent", "L-CC"), ("MLO_recent", "L-MLO")):
        a = np.load(f"{D}/{u}/{v}.npy")
        tissue = (a > 0) & (a < 4090); cols = tissue.sum(0)
        w = a.shape[1]; left, right = cols[: w // 10].sum(), cols[-w // 10:].sum()
        if right > left: a = np.fliplr(a)            # put the chest wall on the left
        name = f"{u}_{key}"; imageio.imwrite(f"{out}/images/{name}.png", a.astype(np.uint16)); ex[key] = [name]
    exams.append(ex)
pickle.dump(exams, open(f"{out}/exam_list_before_cropping.pkl", "wb")); print(len(exams), "exams")
