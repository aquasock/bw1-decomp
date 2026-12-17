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

| Question | Consult first | Fast records |
|---|---|---|
| Why does MSVC 7.0 `/Yc` fail under wibo, and how is the LHLog PCH built? | COMP | COMP-001 |
| Why do the 1.20/1.30 LHLog units need `/Yu`, and what did it fix? | COMP | COMP-002 |
| How does `project.py` build an MSVC 7.0 PCH with `cl_dir`? | TOOL | TOOL-001 |
| Why do LHGenLog/LHVersion still not flip after the PCH fix? | COMP | COMP-003 |
| Can the whole Linux build run under Wine instead of wibo, and how does a Wine cl_dir unit work? | TOOL | TOOL-002 |
| Does /YX under Wine fix the pch=False exception units? | COMP | COMP-004 |

---

## 4. Fast lookup index

```yaml
COMP-001: "MSVC 7.0 /Yc calls CryptAcquireContextA, which wibo 1.2.0 does not export, so the 1.20/1.30 LHLog PCH is built with Wine while /Yu units stay on wibo"
COMP-002: "MSVC 7.0 /Yu gives the LHLog units the target .bss reverse-first-mention layout, and LHAssert matches in BW1W120 and BW1W130"
TOOL-001: "project.py builds an MSVC 7.0 PCH under Wine, supports cl_dir with /Yu, and maps the PCH path to itself in CL6_MAP so c2.dll can reopen it"
COMP-003: "MSVC 7.0 optimized compiles defer functions with unresolved forward calls; LHGenLog and LHVersion target objects also carry .text$x pad symbols missing from the current sources"
TOOL-002: "configure.py --wrapper wine builds BW1W120 and BW1W130 matching (16 files OK each); project.py runs cl_dir units under Wine with a POSIX shell cd (cl_cwd), since Wine has no working-directory option"
COMP-004: "Wine runs MSVC 6.5 /YX, but standalone /YX compiles of the pch=False NonMatching units give the same hash-order static layout as a compile without the PCH, not their target layouts"
```

---

## 5. Established records

```yaml
- record_id: COMP-001
  topic_id: COMP
  title: "MSVC 7.0 /Yc calls CryptAcquireContextA, which wibo 1.2.0 does not provide"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "MSVC 7.0 (Visual Studio .NET 2002, cl 13.00.9466) cl.exe with /YcLHLogPCH.h aborts under build/tools/wibo 1.2.0 with exit 127. The wibo debug log shows LoadLibraryA(ADVAPI32.dll) loading its builtin advapi32, GetProcAddress(advapi32.dll, CryptAcquireContextA) returning 0, and RaiseException(0xc06d007f, ...). wibo 1.2.0's builtin advapi32 exports CryptAcquireContextW but not CryptAcquireContextA, and 1.2.0 is the latest decompals/wibo release. Running the same cl.exe with the same arguments under Wine 10.0 succeeds and writes a 5.7 MiB VCPCH0 file."
  consequence: "The 1.20 and 1.30 LHLog PCH cannot be generated under wibo on Linux. It is generated by Wine via PrecompiledHeader(..., wrapper=\"wine\"), while the LHLog unit compiles using /Yu stay on wibo against that PCH."
  sources:
    - "tools/project.py (cl_pch_wrapper / pch wrapper handling) and configure.py (lhlog_pch)"
    - "build/tools/wibo 1.2.0 debug output from the /Yc probe, recorded in .ai/core-log.md entry 2"
    - "docs/msvc6_pch.md section 2 and Reproducing notes"
  verification: "Reproduced on 2026-12-17 with the LHLogPCH.h / LHLogPCH.cpp build in BW1W120: wibo exited 127 with the CryptAcquireContextA failure, Wine exited 0 and produced build/BW1W120/src/Lionhead/LHLog/ver4.0/LHLogPCH.pch; the Wine-built PCH was then used by wibo /Yu compiles whose linked LHLog.dll and runblack.exe match the configured hashes."

- record_id: COMP-002
  topic_id: COMP
  title: "MSVC 7.0 /Yu restores the target LHLog .bss reverse-first-mention order"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "For Lionhead/LHLog/ver4.0/LHAssert.cpp compiled as MSVC 7.0, compiling with /Yc-developed LHLogPCH.pch and /FILHLogPCH.h /YuLHLogPCH.h places uninitialised statics in .bss at the offsets in config/BW1W120/LHLog/symbols.txt: _Forced at +0x0, LHAssertIgnoreAllAsserts at +0x4, IgnoreNonLibraryAsserts +0x8, IgnoreLibraryAsserts +0xc, ExitPressed +0x10, DebugPressed +0x14, AssertDebugStack +0x18, LHAssertCustomDraw +0x401c through AssertLockInitialised +0x406c. Without /Yu the same unit emitted the name-hash order and LHLog.dll failed its hash with 55 differing bytes in 23 ranges. With the PCH enabled and LHAssert flipped to Matching, ninja build/BW1W120/ok and ninja build/BW1W130/ok both report 16 files OK."
  consequence: "The LHLog units in 1.20 and 1.30 should use lhlog_pch like the 1.10 MSVC 6 build; LHAssert is Matching in both versions. The remaining NonMatching LHLog units (LHGenLog, LHVersion, LogUtils) can be evaluated against their PCH-built objects next."
  sources:
    - "config/BW1W120/LHLog/symbols.txt (0x1001ED80..0x10022DEC layout)"
    - "tools/project.py and configure.py changes from core-log entry 2"
    - ".ai/core-log.md entry 2"
  verification: "Verified 2026-12-17 by object symbol tables, ninja build/BW1W120/ok (16 files OK, runblack.exe bccccbd3...) and ninja build/BW1W130/ok (16 files OK, runblack.exe 46ce1c49...); decomp-regress report refreshed and LHAssert complete_code/complete_data 0 -> 100%."

- record_id: COMP-003
  topic_id: COMP
  title: "MSVC 7.0 optimized compiles defer forward-called functions and LHGenLog/LHVersion have missing .text$x pads"
  status: INFERRED
  verified_date: 2026-12-17
  statement: "With cl 13.00.9466, /O2 /Og /Ob1 /MT /Z7 compiles of small test translation units emit functions whose callees are defined later in the source after the visible functions (a caller of a forward-defined function moved to the end of the section order), while /Od keeps source order. LHGenLog's compiled object has one call-graph SCC of seven functions: CreateLogTextT, RawLogT, LogWin32ErrorT, LogWin32ErrorS, GetFileName, SetLocalError and VCreateLogText. The target order puts them at CreateLogTextT, RawLogT, LogWin32ErrorT, LogWin32ErrorS, GetFileName, SetLocalError, VCreateLogText; the compiled object puts them at VCreateLogText, ..., CreateLogTextT, LogWin32ErrorT, LogWin32ErrorS, GetFileName, SetLocalError, RawLogT. Simple reordering of the source definitions to target order, or to the BW1W110 target order with GetTimeString moved, did not reproduce the 1.20 target order. LHGenLog and LHVersion also have target .text$x pad symbols (pad_00_10014065_text, pad_00_10014085_text, pad_00_100140A8_text) whose bytes are absent from the current compiled section layout: target LHGenLog has four .text$x sections (0xb, 0x15, 0xb, 0x15) and three .xdata$x sections (0x8, 0x24, 0x1c), while compiled has two 0x15 .text$x sections and two 0x24 .xdata$x sections."
  consequence: "LHGenLog (99.58% code, 100% data) and LHVersion (99.92% code, 100% data) stay NonMatching: flipping either changes LHLog.dll and fails its build.sha1 hash. Matching them needs a source/object ordering model for MSVC 7.0 (the forward-call deferral and SCC ordering are not simple topological order) plus the missing .text$x/.xdata$x shape, not just the PCH fix."
  sources:
    - "tools/decomp-diff.py --unit LHGenLog and --unit LHVersion output in .ai/core-log.md entries 3 and 5"
    - "config/BW1W120/LHLog/symbols.txt pad_00_10014065_text, pad_00_10014085_text, pad_00_100140A8_text"
    - "MSVC 7.0 cl.exe (build/compilers/MSVC/7.0) local test compiles and object section dumps on 2026-12-17"
  verification: "Inferred from local compiler experiments and object dumps on 2026-12-17; test files and probe scripts are under /tmp and were not committed. The exact deferral/SCC emission rule and the origin of the target .text$x pads remain unverified."

- record_id: TOOL-001
  topic_id: TOOL
  title: "Building an MSVC 7.0 PCH with cl_dir requires a PCH path CL6_MAP entry and a Wine wrapper"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "MSVC 7.0's c2.dll reopens the PCH file through the canonical path kept by c1xx; with CL6_MAP that becomes the original tree's C:\\Black path, and wibo/wine fail to open it (CreateFileA filename c:\\black\\build\\bw1w120\\src\\lionhead\\lhlog\\ver4.0\\lhlogpch.pch -> ENOENT). Adding a CL6_MAP pair mapping the PCH output file path to itself as a Z: host path makes the PCH build under Wine and the /Yu unit compile under wibo succeed. tools/project.py passes cl_pch_wrapper for the PCH edge, permits PCH with cl_dir (adding /FI, /Yu and a cl_up-relative /Fp after the dir-cflags rewrite), and adds the per-unit PCH-file CL6_MAP override for cl6+cl_dir+PCH units."
  consequence: "MSVC 7.0 LHLog units can build from within their directory with /Yu; future 1.20/1.30 MSVC 7.0 PCH users must keep the Wine PCH wrapper and the PCH-file CL6_MAP pair."
  sources:
    - "tools/project.py (cl_pch rule, pch variables, cl_dir branch, cl6_overrides PCH path)"
    - "configure.py (PrecompiledHeader wrapper parameter, lhlog_pch)"
    - "docs/msvc6_pch.md section 2 and /Yc paragraph"
    - ".ai/core-log.md entry 2"
  verification: "Verified 2026-12-17 by regenerating build.ninja, building the Wine PCH edge, then wibo /Yu object compiles and both full matching builds (BW1W120 and BW1W130, 16 files OK each)."

- record_id: TOOL-002
  topic_id: TOOL
  title: "The full matching build runs under Wine on Linux, and Wine cl_dir units change directory with a POSIX cd"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "python configure.py --version BW1W120 --wrapper wine and --version BW1W130 --wrapper wine followed by ninja build/<V>/ok build every compiler (MSVC 6.4, 6.5, ICC 5.0.1, MSVC 7.0) under Wine 10.0 and report 16 files OK for both versions. Wine has no working-directory option, so tools/project.py gives a cl_dir unit with a POSIX Wine wrapper a cl_cwd variable of 'cd <cl_dir> && ' placed ahead of CL6_MAP and the wrapper in the cl, cl_label and cl_pch rules, and sets label_up for the label step. The default wibo configuration is unchanged and both matching builds still report 16 files OK."
  consequence: "Linux users can choose the compiler wrapper: wibo is the default and the LHLog 7.0 PCH still builds through Wine; --wrapper wine is a complete alternative build path, including cl_dir units and /YX. Do not fold CL6_MAP into the same shell command before a cd, because POSIX does not keep the assigned env variable for the following command."
  sources:
    - "tools/project.py cl_cwd/cl_label/cl_pch rule changes and cl_dir branch"
    - "docs/msvc6_pch.md section 2"
    - ".ai/core-log.md entry 4"
  verification: "Verified 2026-12-17 with full ninja build/BW1W120/ok and build/BW1W130/ok under --wrapper wine (16 files OK each), then the same two builds with the default wibo configuration (16 files OK each)."

- record_id: COMP-004
  topic_id: COMP
  title: "MSVC 6.5 /YX runs under Wine but does not give the pch=False exception units their target layouts"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "MSVC 6.5 /YX aborts under wibo 1.2.0 (missing kernel32 MoveFileExW) but exits 0 under Wine 10.0 and writes a PCH. Compiling the NonMatching pch=False units (EditorIconBase, GestureSystemMatch, MPFEDatabase, MPFEGameStartMessages, SpellShield, TotemStatue, Town, VillagerStates, WorshipTotem) standalone with /YX and a scratch PCH produced the same uninitialised-static .bss order as the current pch=False object for EditorIconBase, MPFEGameStartMessages, SpellShield, TotemStatue, UtilsMath and WorshipTotem, a different non-target order for GestureSystemMatch, and for MPFEDatabase the same order except the guard numbering; none matched its target layout better than the current pch=False build."
  consequence: "The build keeps pch=False for those units and does not add an /YX build mode. /YX under Wine can still be used for experiments; it does not settle whether the original used /YX or per-file /Yu overrides."
  sources:
    - "docs/msvc6_pch.md sections 4 and /Yc paragraph"
    - "MSVC 6.5 cl.exe /YX local Wine compiles compared with target objects on 2026-12-17, .ai/core-log.md entry 4"
  verification: "Verified 2026-12-17 by comparing COFF .bss and .text symbol order of the /YX objects against build/BW1W120/obj/Black/<Unit>.o and the current build/BW1W120/src/Black/<Unit>.o; no trial flip was attempted because no layout matched."
```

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
