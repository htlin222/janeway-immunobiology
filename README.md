# Janeway’s Immunobiology in Shorts

An English animation series based on Kenneth Murphy, Casey Weaver and Leslie Berg’s *Janeway’s Immunobiology*, 10th edition (W. W. Norton, 2022, ebook ISBN 9780393884678). [Publisher’s companion site](https://digital.wwnorton.com/janeway10)

The [episode map](curriculum/episode-map.md) follows the book from Chapter 1 through Chapter 16 and Appendices I–IV. The [chapter design](curriculum/chapter-design.md) specifies the teaching progression and visual treatment. The machine-readable map and source ledger use physical PDF pages so an editor can locate the material in the supplied file. The [glossary cross-reference](curriculum/glossary-crossrefs.json) maps glossary pages to the relevant chapter reel ranges.

## Opening batch

| Reel | Lesson |
| --- | --- |
| 001 | How vaccination began |
| 002 | What did antibodies reveal? |
| 003 | Where do immune cells come from? |
| 004 | Meet the immune cells in the lineage tree |
| 005 | When does a microbe become a pathogen? |
| 006 | What protects us before antibodies? |
| 007 | How does a cell know there is danger? |
| 008 | Which cells answer the first alarm? |
| 009 | How do innate cells recognize microbes? |
| 010 | How does a local alarm recruit help? |

Each reel package includes a 1080 × 1920 MP4, English SRT file, cover image, scene contact sheet, and a YouTube description with references. The drawings follow the textbook’s visual vocabulary of clean outlines, simplified cell anatomy and color-coded compartments. The frame function, visual match cuts and restrained motion draw on the [mograph-library](https://github.com/htlin222/mograph-library/tree/9c1419fb3f1d77ca2191d326d9b2a5f86daa427f), especially its shared-element transitions and toon-style outlines. The artwork is drawn for this series.

The offline player advances through the opening reels in order. Open `index.html` from the unzipped release bundle. The player links to the video, separate English captions and references for each reel. [Redesigned opening release](https://github.com/htlin222/janeway-immunobiology/releases/tag/janeway-opening-redesign)

## Production

Rebuild the index from the workspace root with `python3 scripts/index_curriculum.py ./*.pdf`. Indexing uses Poppler’s `pdftotext`. The source PDF stays in the local workspace, and the curriculum ledger stores locators and fingerprints for teaching passages.

This public repository uses the workflow and planner from [action-as-cpu](https://github.com/htlin222/action-as-cpu/tree/1a938ba7d85feb1c764bf2485d5da479794776f4). The job fans out one independent reel to each runner for this opening release. Narration, frame generation, encoding, format checks, and release merging run on standard GitHub-hosted runners. [Render workflow](.github/workflows/compute.yml)

The revised pilot draws its shots from the narration. The vaccination reel uses a historical timeline, the serum reel uses a laboratory bench, the lineage reel opens inside bone marrow, and the inflammation reel follows a blood vessel into tissue. The storyboard code uses narration cue timings for actions such as antibody binding, signal propagation, and leukocyte crossing.

The opening release can be reproduced by dispatching the `compute` workflow on the source revision with job `janeway-opening`, ten shards, and a fresh release tag. The authored JSON files in [the reel directory](jobs/janeway-opening/reels) contain narration, scene names, citations and the closing handoff.

The map is a provisional production schedule. Assigned source blocks track editorial scope. Academic coverage becomes auditable when an editor records how each source claim is taught and checks it against the rendered episode. See the [coverage workflow](curriculum/chapter-design.md#checking-coverage).
