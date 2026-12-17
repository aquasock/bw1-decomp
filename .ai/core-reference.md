# BW1-DECOMP TECHNICAL REFERENCE

> **Project:** bw1-decomp (Black & White 1 matching decompilation)
> **Purpose:** The authoritative lookup for externally defined facts this project depends on: the original game binaries and their hashes, the compiler and library toolchain that built them, the file formats they use, and the reference repositories and documentation the decompilation is checked against.
> **Authority:** Per `.ai/core.md`, consult this file before looking anything up online and open the record behind any fact before acting on it. A record is authoritative only to the extent of its `status` and cited `sources`. When a better or newer source is found online, add or revise a record and notify the user.

This file records what an outside source (a datasheet, vendor manual, compiler documentation, original binary, external repository, or direct observation on this bench) establishes, plus observations that confirm or refute it. It does not record project history, build results, or discussion; those belong in `core-log.md`.

---

## 1. AI operating rules

```yaml
schema_version: 1

record_kinds:
  - BIN         # original binaries, hashes, section layouts, version differences
  - COMP        # MSVC 6.0, Intel C++ 5.0 and header/library behavior as observed
  - FMT         # PE/COFF, MSVC object file, static library and game data formats
  - TOOL        # build and analysis toolchain: dtk, lld-link, ninja, objdiff, Python tools
  - REF         # upstream repositories, Mac symbol maps and external reference documents

statuses:
  VERIFIED:   "Primary source cited AND confirmed on this project's binaries or tools."
  SOURCED:    "Primary source cited; not yet confirmed on this project's binaries or tools."
  INFERRED:   "Derived from secondary sources, reverse inspection, or consistent observation; no primary source. Flag before relying on it."

rules:
  - "One fact or one tightly coupled fact group per record."
  - "Every record cites at least one source with enough detail to re-check it: repository path and commit, file and line, symbol name and address, document and section, or tool version and artifact digest."
  - "Separate what the source establishes (statement) from what it means for this project (consequence)."
  - "Diagnostic or implementation limits chosen by this project are never recorded as standard, compiler, or binary limits."
  - "A record holds what is true now. When a fact changes or proves wrong, edit the record in place: revise statement and consequence, update verified_date and sources, and end verification with 'Revised <date> (core-log entry N): <what changed>'. Git and core-log.md keep the history; this file does not."
  - "Before acting on a record, check that the cited paths and symbols still exist; fix the record in the same cycle if they do not."
  - "Never reuse a record_id. When a record is folded into another, or split, move its id to the retired-id table in section 8 with the record that now holds its facts, after checking that every fact still true has been carried across."
  - "An INFERRED record must say how it was inferred, in verification."
  - "A fact that came from measurement against the original binaries or build tools is a source: cite the log entry and the tool or script that produced it."
  - "Do not record facts here that cannot be checked against the repository, the original binaries, or a cited external source."
```

---

## 2. Topic catalog

```yaml
- topic_id: BIN
  name: "Original binaries"
  description: "Original game executables and DLLs: expected SHA-1 hashes, PE section layouts, file sizes, version differences and decryption provenance."

- topic_id: COMP
  name: "Compiler and language behavior"
  description: "MSVC 6.0 SP4/SP5, Visual Studio .NET 2002, Intel C++ 5.0.1 and static CRT behavior observed in the original build: calling conventions, code generation, COMDAT and inlining rules."

- topic_id: FMT
  name: "File and object formats"
  description: "PE/COFF details, MSVC object and static library layout, COFF COMDAT rules, and game data formats referenced by the decompilation."

- topic_id: TOOL
  name: "Toolchain and workflow tools"
  description: "decomp-toolkit, lld-link, compilers, objdiff, ninja, Python helper scripts and version pins used by `configure.py`."

- topic_id: REF
  name: "Reference sources"
  description: "Upstream repositories, Mac PPC symbol maps, original documentation and sibling projects that supply names, layouts or behavior."
```

---

## 3. Active routing

No routing entries recorded yet.

---

## 4. Fast lookup index

No entries recorded yet.

---

## 5. Established records

No records recorded yet.

---

## 6. Open reference gaps

No reference gaps recorded yet.

---

## 7. Source priority for the first milestone

1. This repository's `.ai/core.md`, this reference library and `core-log.md`.
2. Original binaries in `orig/<VERSION>/` and `config/<VERSION>/build.sha1`.
3. This repository's own documentation (`docs/`, `AGENTS.md`, `configure.py`, `config/`).
4. `openblack/openblack` for runtime behavior and data layouts.
5. Microsoft's MSVC 6.0, Visual Studio .NET and DirectX 7.0 reference material.
6. Upstream `openblack/bw1-decomp` commits and issues (read-only; local work is not pushed there).
7. Sibling projects under `/run/media/vash/GIT` for toolchain and reference format conventions.

---

## 8. Retired record IDs

None.

---

## 9. Record template

```yaml
- record_id: <TOPIC>-<NNN>
  topic_id: <TOPIC>
  title: "Short factual title"
  status: SOURCED
  verified_date: YYYY-MM-DD
  statement: "What the source establishes."
  consequence: "What that fact means for bw1-decomp."
  sources:
    - "Repository commit and path, or document and exact section"
  verification: "How the record was checked and what remains unverified."
```
