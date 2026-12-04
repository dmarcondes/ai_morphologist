# Web access (landmines experiment)

WebSearch is **available** to every agent (director, reviewers, helpers, writer, writer's reviewer), so that they can
find the information they need. Only the dataset is blocked.

**How the test set is protected.**
1. The sealed test frames, with their targets, are on the organiser's side, outside every sandbox; no agent can see
   them. An operator is never told which frame it runs on.
2. The dataset (AMLID, Zenodo 18001447) is public. The filtering proxy, the agents' only way out of the sandbox,
   matches host names only (HTTPS hides the path), so it blocks whole sites, listed in
   `code/orchestration/blocklist.txt`: the dataset's home (Zenodo), code-hosting sites and their mirrors, dataset- and
   file-hosting sites, model-weight hosts and web archives. It also refuses any host that resolves to a non-public
   address (this machine, the local network) and any port other than 80 and 443. The Python package index stays open,
   for libraries.
3. WebSearch runs on the model provider's servers and returns text (titles, links, excerpts), not files: it cannot
   deliver the frames or their annotations. Its queries and results are not seen by the proxy; they are in the
   transcripts and are audited after the run.
4. The rule in every prompt: never seek the test set, any copy of this dataset, or targets not given.

Blocking all code-hosting sites also blocks code and papers hosted there; papers remain reachable on their publishers'
sites and on arXiv.
