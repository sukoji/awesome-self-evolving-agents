# Contributing

Contributions are welcome. This list aims to stay *walkable*, so quality and accuracy matter more than volume.

**Start here:** [Contributing guide](docs/contributing-guide.md) — step-by-step for papers, projects, and corrections.

| I want to… | Fast path |
|------------|-----------|
| Add a **paper** | [Suggest paper issue](https://github.com/sukoji/awesome-self-evolving-agents/issues/new?template=suggest-paper.yml) or PR → `README.md` |
| Add an **OSS project** | [Suggest project issue](https://github.com/sukoji/awesome-self-evolving-agents/issues/new?template=suggest-project.yml) or PR → [`COMMUNITY.md`](COMMUNITY.md) |
| Fix a **link / typo / section** | [Correction issue](https://github.com/sukoji/awesome-self-evolving-agents/issues/new?template=correction.yml) — highest priority |

---

## Guidelines (papers)

- **One entry per pull request.** It keeps review honest and history clean.
- **Describe what the work does, not how good it is.** One neutral sentence. "Samples a query-specific system from a supernet" — not "a groundbreaking approach that revolutionizes…".
- **Provide a verifiable link.** A stable arXiv, OpenReview, or venue URL. If you cannot verify a stable ID, say so in the PR and add the entry with a `needs-link` note rather than a guessed identifier. We would rather have a linkless entry than a wrong link.
- **Put it in the right section.** If it spans several, pick the primary one and mention the others in the description.
- **Match the existing format:** `- **Title** — venue'year. [arXiv:ID](url) · [code](https://github.com/org/repo). One sentence.` The code link is optional; include it only for the authors' official repository. The list displays papers in tables; you can submit the plain line above at the end of a section (a maintainer folds it into the table with `.github/scripts/format_entries.py` on the next pass) or copy a neighbouring table row. Both pass the automatic check.

---

## What happens after you open a pull request

Two checks run, and between them they decide whether a human needs to read your
pull request at all.

- **link check** re-resolves every arXiv identifier in the list through the arXiv
  API, compares each returned title with the entry's own, and requests every
  other link.
- **entry guard** looks at your diff. If it only *adds* to `README.md` or
  `COMMUNITY.md`, is at most three lines, matches the entry format, links
  somewhere that answers, and is not already in the list, the pull request is
  put on auto-merge and lands as soon as the checks are green.

Anything else — a reworded description, a new section, a change under
`.github/`, `code/`, or `docs/` — is left for a maintainer, and the guard
comments on the pull request saying which rule sent it there. That is not a
rejection; most substantive contributions land this way.

Once merged, a paper also appears on the searchable page, which
`.github/workflows/publish.yml` rebuilds from `README.md`. There is nothing else
to edit.

---

## Community projects

**Papers** live in `README.md`. **Runnable repos, harnesses, and benchmarks** live in [`COMMUNITY.md`](COMMUNITY.md).

Table row format:

```markdown
| [**RepoName**](https://github.com/org/repo) | author | workflow | One neutral sentence. |
```

Pathway tags: `model` · `memory` · `tool` · `workflow` · `—` (eval-only).

Requirements:

- Public repo with signs of maintenance (commit in ~6 months, or a release tag)
- Implements or **evaluates** self-evolution — not a static agent demo with no learning loop
- One neutral sentence; no marketing copy

After merging, append the project to **Recently added** in `COMMUNITY.md` for one month.

---

## What belongs here

Work where the agent's behavior-generating machinery changes over time from its own operation: automated design, test-time learning, evolving memory, skill acquisition, RL-driven self-improvement, and the safety/evaluation problems these create.

## What does not

One-shot prompting techniques, static frameworks with no learning loop, and non-agentic pre/post-training. Borderline cases are fine to propose — open a PR and we can discuss scope.

## Fixing mistakes

Corrections (wrong attribution, dead link, mis-sectioned entry) are the most valuable PRs of all. No entry is too small to fix.

## Review

- **Corrections:** aim for &lt; 48h
- **New papers / projects:** usually within a week
- Scope questions are normal — we may ask for a short justification

## Code of conduct

Be direct and kind. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
