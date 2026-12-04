# Web access of the run

WebSearch is **available** to every agent (director, reviewers, helpers, writer, writer's reviewer), so that they can
find the information they need. Only the test data are blocked.

**How the test data are protected.**
1. The sealed test images and targets are on the organiser's side, outside every sandbox; no agent can see them.
2. The dataset is public. Its download hosts and copies are blocked by the filtering proxy, the agents' only way out of
   the sandbox: `zenodo.org`, web archives (`web.archive.org`, `archive.org`, `archive.ph`, `archive.today`,
   `archive.is`), `kaggle.com`, `figshare.com`; model-weight hosts too (`huggingface.co`, `hf.co`,
   `download.pytorch.org`).
3. WebSearch runs on the model provider's servers and returns text (titles, links, excerpts), not files: it cannot
   deliver the test images. Its queries and results are not seen by the proxy; they are in the transcripts and are
   audited after the run.
4. The rule in every prompt: never seek the test set, any copy of this dataset, or targets not given.

The dataset authors' publication hosts are not blocked: they hold no test data.

*History.* Earlier the same day WebSearch had been disabled because it bypasses the proxy; the author reversed that
decision: the agents must be able to search, and only the test data must be blocked.
