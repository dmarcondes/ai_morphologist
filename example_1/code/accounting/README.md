# Time and price of the run

`run_accounting.py` computes the **Reasoning** hours and the **Price** column of Table 1 of [the paper](https://www.alphaxiv.org/abs/2612.post-learning-era) from the
transcripts in `../../results/transcripts/`. The **Running** hours are read from `../../results/logs/run.log`: the
wall-clock time of the lab's sessions, without the waits for the author's decisions.

- **Reasoning:** hours during which at least one agent was generating a reply. Tool runs and waits are not counted.
- **Price:** the usage recorded for each session, at the list API prices of December 2026 (in the script). This is
  what the same usage would cost through the API.

The moments are the end of each round's director session and the writer's freeze before the test, from `run.log`.
From the folder of the example:

```bash
python3 code/accounting/run_accounting.py . 2026-11-21T15:16:49+11:00 2026-11-22T01:22:01+11:00 2026-11-22T21:24:52+11:00
```

| Up to | Reasoning (h) | Price (US$) |
|---|---|---|
| Round 1 | 2.03 | 63.97 |
| Round 2 | 7.16 | 308.91 |
| Writer's freeze | 12.46 | 653.31 |

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
