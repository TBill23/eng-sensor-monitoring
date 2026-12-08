# AI use

**Tool:** Claude Code (Anthropic, model Claude Opus 5.5), used in the
Claude desktop app.

## Main prompts (translated from Greek)

1. "The project description is in this folder. Download all the relevant
   content the professor uploaded to the Teams channel (not big files such
   as whole books), and use the way she teaches us to build the project.
   Create a new branch for every part of the project."
2. "I want the code to be simple but effective, as if written by someone who
   is learning Python now, but with religious care."
3. "Make a new repo." / "OK, yes, commit and continue."

## What the AI did

- Read the assignment and the course material (OOP mini project, Race Day
  and Four Ways threading labs, AI prompts lecture) and followed their style:
  abstract base class with an overridden method, plain `assert` checks,
  `ThreadPoolExecutor` with `pool.map()`, `perf_counter()` timings.
- Wrote every module, the tests and the documentation, one branch per part:
  `feature/sensors`, `feature/loading`, `feature/processing`,
  `feature/collectors`, `feature/reports`, `feature/cli-benchmark`,
  `feature/docs`.
- Found bug 1 (`docs/BUG_LOG.md`) while reviewing its own loader, reproduced
  it with a small CSV file, fixed it, and wrote a regression test that fails
  on the old code.

## How it was checked

- 44 automated tests (`python -m pytest`), all passing.
- `python main.py` run on all four instructor files; the reference result
  (exactly two alerts, T02 and H01) and sequential == concurrent were confirmed.
- *(TODO for the group: describe what you reviewed, changed and re-tested
  yourselves before submitting. Each member must be able to explain every file.)*
