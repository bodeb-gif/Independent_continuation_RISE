# Two paper branches — November 9, 2026

The author clarified that the two papers should use branches of this existing
project. The separate LOC repository was created in error. Its local checkout
and GitHub copy have both been removed.
The existing project, Git history, source exports, results, and manuscripts are
retained. Its workspace directory remains `Bode_Econ`.

| Branch | Active paper | Evidence boundary |
| --- | --- | --- |
| `Bode_Econ` | Economics submission | Annual ProQuest 1900–2010 and validated modern 2011–2026, with period-specific denominators |
| `LOC_validation` | LOC validation and methods | LOC source extraction and interpretation; earlier gold and consensus evidence retain their provenance limits |

The current local branch is renamed from `main` to `Bode_Econ`. Both branches
start from a checkpoint of the complete current version-controlled project,
including the previously uncommitted manuscript revisions and nonignored new
project files. LOC receives its own branch instructions and paper plan. Data
availability in a branch does not authorize pooling the two corpora.

Switch from the repository root:

```bash
git switch Bode_Econ
git switch LOC_validation
```

Commit work before switching when it should belong to only one paper. Branches
share this directory; ignored local caches and environments are not branch
snapshots. Keep original exports unchanged and write new results under the
appropriate corpus directory. ProQuest human validation stays with the economics
argument; LOC development evidence is not a replacement for it.

This setup creates local branches. The existing origin and its remote branches
are retained; no full-workspace checkpoint is published to the public origin as
part of this correction. Useful LOC planning files and partial OCR inputs were
retained on `LOC_validation` before removing the standalone sibling checkout.

Deletion of `bodeb-gif/Bode_LOC_Validation` completed on November 9, 2026 after
the author completed GitHub reauthorization. The GitHub API returned HTTP 404
after deletion, confirming that the mistakenly created repository was removed.
The existing project repository and both local paper branches remain intact.
