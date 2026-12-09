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
4. "How does the code compare with the previous repo?"
5. "Add whatever is needed for the project to get 100%, but with simple code.
   Something a little more advanced is fine, but don't overdo it."

## What the AI did

- Read the assignment and the course material (OOP mini project, Race Day
  and Four Ways threading labs, AI prompts lecture) and followed their style:
  abstract base class with an overridden method, plain `assert` checks,
  `ThreadPoolExecutor` with `pool.map()`, `perf_counter()` timings.
- Wrote every module, the tests and the documentation, one branch per part:
  `feature/sensors`, `feature/loading`, `feature/processing`,
  `feature/collectors`, `feature/reports`, `feature/cli-benchmark`,
  `feature/docs`, then `feature/type-hints`, `feature/robustness`,
  `feature/overhead-benchmark`, `feature/report`, `feature/final-docs`.
- Compared the code with our earlier group repository and, from the
  grading rubric, added type hints (checked with mypy), sensor validation,
  logging of failures, clear errors for unreadable files, a no-delay
  overhead measurement and the draft of the 3-page report.
- Found bug 1 (`docs/BUG_LOG.md`) while reviewing its own loader, reproduced
  it with a small CSV file, fixed it, and wrote a regression test that fails
  on the old code.

## How it was checked

- 48 automated tests (`python -m pytest`), all passing; `mypy` reports no issues.
- One AI mistake was caught this way: a commit claimed "mypy: no errors"
  while one error remained; it was found and fixed in the next commit.
- `python main.py` run on all four instructor files; the reference result
  (exactly two alerts, T02 and H01) and sequential == concurrent were confirmed.
- *(TODO for the group: describe what you reviewed, changed and re-tested
  yourselves before submitting. Each member must be able to explain every file.)*
