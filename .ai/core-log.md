## 1 COMMIT Unreleased 2026-12-17T09:27:36-07:00

#### Coming From:

Unreleased 579c315

#### Purpose:

Establish the `.ai` project-control folder for bw1-decomp by creating its engineering reference library and active engineering log from the sibling-project template.

#### Outcome:

`.ai/core-reference.md` now exists with the inherited schema_version 1 header, operating rules, topic catalog, active routing, fast lookup index, established-records, open-reference-gaps, retired-record-ids and record-template sections, and `.ai/core-log.md` begins with this entry as entry 1. No records, routes, lookup entries or gaps are recorded yet, and the topic catalog reserves the BIN, COMP, FMT, TOOL and REF namespaces for facts to be filled in as work proceeds. No source code, build configuration or generated artifact changed, and no build, deployment or user test applied because this was a documentation-only cycle; the repository remains on `main` at `579c315`, which carries the 50-function dupe-harvest matches and the `LHJpeg` `Matching` flip, with decrypted originals present locally only for BW1W120 and BW1W130. `.ai/core.md` was not modified. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` unchanged, and validated this entry as number 1 of the 100-entry ring buffer with a four-field header, six canonical sections in order, a one-sentence Purpose, single-paragraph Outcome and Next Steps, eligible Files Modified, allowed Status values and the trailing `---`.

#### Next Steps:

Resume decompilation work on `main` under the `.ai` workflow: choose the next approved unit, implement and verify it against the BW1W120 and BW1W130 hashes, and add the facts and cycle results to `core-reference.md` and `core-log.md` as they are established. Acquiring decrypted originals for BW1W100, BW1W110 and BW1WCI remains open if five-version verification is needed.

#### Files Modified:

None.

#### Status:

- Build: N/A
- Deployment: N/A
- User Test: N/A

---

## 2 COMMIT Unreleased 2026-12-17T09:44:13-07:00

#### Coming From:

Unreleased 8fed8c7

#### Purpose:

Unblock the 1.20/1.30 LHLog precompiled header so LHAssert can be flipped to Matching without disturbing the target `.bss` layout.

#### Outcome:

MSVC 7.0's `/Yc` fails under wibo 1.2.0 because its builtin `advapi32` lacks `CryptAcquireContextA`, so `configure.py` now enables `lhlog_pch` for BW1W120 and BW1W130 with `wrapper="wine"` and `tools/project.py` builds that PCH through Wine while leaving the `/Yu` unit compiles on wibo. `tools/project.py` also supports a precompiled header on `cl_dir` units, adding the `/FI`, `/Yu` and `cl_up`-relative `/Fp` flags there, and maps the MSVC 7.0 PCH file path to itself as a `Z:` path in `CL6_MAP` because `c2.dll` reopens it through the canonical path kept by `c1xx`. With `LHAssert.cpp` now set to `Matching`, its `.bss` offsets match `config/BW1W120/LHLog/symbols.txt` and `ninja build/BW1W120/ok` as well as `ninja build/BW1W130/ok` both report `16 files OK`; `decomp-regress.py --refresh` shows `LHAssert` at complete_code and complete_data 100% (0 -> 3725 code bytes, 0 -> 16780 data bytes), with the only negative report delta being the pre-existing `ViscousLiquid` `.data` score from the earlier dupe-harvest commits relative to the stale `baseline.json`. `docs/msvc6_pch.md` records the Wine PCH requirement and the `cl_dir` mapping. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the full `.ai/` diff, confirmed `.ai/core.md` was not changed, verified entry 2 follows the four-field header and six-section template with allowed Status values and a trailing `---`, and confirmed the log count is 2 of 100.

#### Next Steps:

Evaluate the remaining NonMatching LHLog units (`LHGenLog`, `LHVersion`, `LogUtils`) against their new PCH-built objects, and refresh the stale `build/BW1W120/baseline.json` from current `main` before the next regression comparison.

#### Files Modified:

- configure.py
- tools/project.py
- docs/msvc6_pch.md

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---
