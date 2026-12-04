# Reviewer isolation

During the first phase of a round, a reviewer must be technically unable to read another reviewer's review, notes or
scripts of the same round, and unable to modify the lab. The brief alone does not ensure it: the four reviewers run in
parallel on the same lab folder, so a slow reviewer could open a fast one's finished `REVIEW_X_R.md` or its scripts
in `reviews/`.

**Requirement (first phase, per reviewer X, round R).**
1. The lab folder is mounted read-only for the reviewer (and for the helpers it starts, which run in the same sandbox).
2. The reviewer's only writable places are its own: the file `reports/REVIEW_X_R.md` and the folder `reviews/X_R/`.
   Each is a bind mount of a private organiser-side path (e.g. `<state>/review_out/R/X/`), so nothing the reviewer
   writes appears in the shared lab folder while the round's reviews are being written.
3. The other reviewers' files of round R do not exist in the shared lab folder during the first phase: placeholders,
   if needed as mount points, are empty, and the private outputs of the others are not mounted.
4. When all four first reviews are finished, the orchestrator copies them (review and `reviews/X_R/`) into the lab
   folder, records their SHA-256, and only then starts the rebuttal.

**Reply phase.** The reviewer may then read everything (the brief says so); the lab folder stays read-only and its
reply `reports/REVIEW_X_R_reply1.md` is written the same way (private bind, copied by the orchestrator).

**Briefs.** The paths in `REVIEWER_M_E.md`, `REVIEWER_P.md`, `REVIEWER_S.md` stay valid (`reports/REVIEW_X_R.md`);
scripts go to `reviews/X_R/` instead of `reviews/`. The sentence "except … the other reviewers' reviews of this
round" can stay as information; it is no longer the only barrier.

**Check at build, before launch.** From inside a reviewer sandbox: writing anywhere in the lab except its own file and
folder fails; another reviewer's file of the same round cannot be read (absent or empty) while that reviewer writes.
