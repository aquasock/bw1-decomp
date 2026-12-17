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
| How do LHGenLog/LHVersion link from their compiled objects after the PCH fix? | COMP | COMP-003 |
| Can the whole Linux build run under Wine instead of wibo, and how does a Wine cl_dir unit work? | TOOL | TOOL-002 |
| Does /YX under Wine fix the pch=False exception units? | COMP | COMP-004 |
| Why do the 1.00/1.10/Creature Isle LHLog builds need extra symbol/fold/compiler fixes? | COMP | COMP-006 |
| How does RegistryRetrieveVal in LogUtils match all five versions? | COMP | COMP-005 |
| Why does villagernames need reorder_sections and how does the reorder tool handle it? | COMP | COMP-009 |
| How does GJSpline reproduce the 4-byte link padding before its .bss? | COMP | COMP-010 |
| How do CreatureScript's extra 0.7f constant, string COMDATs and 1.30 symbol/padding fixes fit together? | COMP | COMP-011 |

---

## 4. Fast lookup index

```yaml
COMP-001: "MSVC 7.0 /Yc calls CryptAcquireContextA, which wibo 1.2.0 does not export, so the 1.20/1.30 LHLog PCH is built with Wine while /Yu units stay on wibo"
COMP-002: "MSVC 7.0 /Yu gives the LHLog units the target .bss reverse-first-mention layout, and LHAssert matches in BW1W120 and BW1W130"
TOOL-001: "project.py builds an MSVC 7.0 PCH under Wine, supports cl_dir with /Yu, and maps the PCH path to itself in CL6_MAP so c2.dll can reopen it"
COMP-003: "MSVC 7.0 compiles LHGenLog/LHVersion sections out of target order; reordering the COFF .text and .rdata sections to symbols.txt order (reorder_sections) plus the LHLogDebugBreak static fold makes both units Matching in BW1W120 and BW1W130"
TOOL-002: "configure.py --wrapper wine builds BW1W120 and BW1W130 matching (16 files OK each); project.py runs cl_dir units under Wine with a POSIX shell cd (cl_cwd), since Wine has no working-directory option"
COMP-004: "Wine runs MSVC 6.5 /YX, but standalone /YX compiles of the pch=False NonMatching units give the same hash-order static layout as a compile without the PCH, not their target layouts"
TOOL-003: "tools/reorder-object-sections.py and the project.py reorder_sections option sort a compiled COFF object's .text and .rdata sections to symbols.txt address order after the fold step"
COMP-005: "RegistryRetrieveVal matches MSVC 7.0 and MSVC 6.4 targets when a non-volatile bufferSize storage is read through a volatile reference and the dataSize reads use the storage; LogUtils is Matching in all five versions"
COMP-006: "1.00/1.10/Creature Isle LHLog builds need VC6 SP4 symbol names, LHLogDebugBreak static fold and the 6.4 compiler for Creature Isle, then match their original DLLs"
COMP-007: "ScriptMisc has an unnamed 4-byte .bss slot from an unreferenced UnusedStatic, and 1.30 needs a call_rel32 padding row for its matched object"
COMP-008: "VillagerCivic needs VillagerCivicThousand/ClearAreaSearchStep declaration order before GameTimeConstants.h, the VillagerCivicThousand and BuildingSiteFootpathDistance symbols.txt names, and shared COMDAT marks to match"
COMP-009: "villagernames matches with reorder_sections: the vftable COMDAT (+4 symbol) must precede the plain _CellSize .rdata; reorder-object-sections.py now filters target addresses by splits/unit and subtracts the symbol offset, and 1.30 needs four padding_bytes rows"
COMP-010: "GJSpline needs a 4-byte unnamed .bss slot before its symbols to recreate the link alignment padding (OneOverLogHalf at +4, total 20 bytes) and six 1.30 padding_bytes rows; then it matches"
COMP-011: "CreatureScript matches with MoveToPosDistanceScale2 (0.7f, forced by an uncalled inline accessor), comdat marks for its strings/RTTI/SubArgument COMDATs, the 1.30 ScriptTurnOnDesireAndMakeItMaximum symbol corrected to function 0x30, and the 1.20/1.30 padding_bytes rows"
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
  consequence: "The LHLog units in 1.20 and 1.30 should use lhlog_pch like the 1.10 MSVC 6 build. All LHLog units, including LogUtils, are Matching; see COMP-005 for the RegistryRetrieveVal source shape."
  sources:
    - "config/BW1W120/LHLog/symbols.txt (0x1001ED80..0x10022DEC layout)"
    - "tools/project.py and configure.py changes from core-log entry 2"
    - ".ai/core-log.md entry 2"
  verification: "Verified 2026-12-17 by object symbol tables, ninja build/BW1W120/ok (16 files OK, runblack.exe bccccbd3...) and ninja build/BW1W130/ok (16 files OK, runblack.exe 46ce1c49...); decomp-regress report refreshed and LHAssert complete_code/complete_data 0 -> 100%. Revised 2026-12-17 (core-log entry 7): COMP-003's section reorder made LHGenLog and LHVersion Matching, leaving only LogUtils NonMatching in LHLog. Revised 2026-12-17 (core-log entry 8): COMP-005's volatile bufferSize fix made LogUtils match 1.20 and 1.30. Revised 2026-12-17 (core-log entry 9): LogUtils was reverted to NonMatching after verifying 1.00/1.10/Creature Isle (23-byte instruction-scheduling difference in RegistryRetrieveVal); LHAssert, LHGenLog and LHVersion are Matching in all five versions. Revised 2026-12-17 (core-log entry 10): LogUtils is Matching with the COMP-005 storage-plus-volatile-reference shape; all LHLog units are Matching in all five versions."

- record_id: COMP-003
  topic_id: COMP
  title: "MSVC 7.0 optimized compiles emit sections out of target order; section reorder makes LHGenLog and LHVersion match"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "With cl 13.00.9466, /O2 /Og /Ob1 /MT /Z7 compiles of small test translation units emit functions whose callees are defined later in the source after the visible functions (a caller of a forward-defined function moved to the end of the section order), while /Od keeps source order; the LHGenLog compiled call graph has one seven-function SCC whose target order differs from the emitted order. The linker places each compiled function's COMDAT section by its position in the source object, so the compiled object must have its .text and .rdata sections in the target symbol address order before linking. Sorting the compiled .text and .rdata section headers to the addresses in config/<version>/LHLog/symbols.txt (without touching section data or relocations), then folding the compiled LHVersion's static ?LHLogDebugBreak@@YAXXZ copy onto LogUtils' copy, makes the linked LHLog.dll for both BW1W120 and BW1W130 byte-identical to orig/<version>/LHLogR.dll (SHA-1 3c42f20350da2c54eb1ba0a61829b94d9883669a for 1.20). Target .text$x pad symbols pad_00_10014065_text, pad_00_10014085_text and pad_00_100140A8_text are the linker's 0xCC fill between separately aligned compiled .text$x COMDAT sections, not compiler-emitted bytes to add to the source; the linked image reproduces them once the section order is right."
  consequence: "LHGenLog and LHVersion are Matching in configure.py with reorder_sections=True; configure.py adds ?LHLogDebugBreak@@YAXXZ to config.icf_static_folds['LHLog'] for BW1W120 and BW1W130, and tools/project.py runs tools/reorder-object-sections.py after the fold step for units with that option. Do not reorder the source definitions to chase MSVC 7.0's optimized emission order; keep the target address order as the object-layout transform."
  sources:
    - "tools/reorder-object-sections.py, tools/project.py (reorder_sections rule/option), configure.py (LHLog objects and icf_static_folds)"
    - "config/BW1W120/LHLog/symbols.txt and config/BW1W130/LHLog/symbols.txt"
    - "docs/msvc7_lhlog_order.md"
    - ".ai/core-log.md entries 3, 5 and 6"
  verification: "Verified 2026-12-17 by compiling LHGenLog and LHVersion with MSVC 7.0 through Wine, reordering their folded objects' .text and .rdata sections, and running ninja build/BW1W120/ok and build/BW1W130/ok (16 files OK each, LHLog.dll SHA-1 matches). Revised 2026-12-17 (core-log entry 6): the NonMatching blocker from entry 3 is resolved by the object section reorder and LHLogDebugBreak fold; the pad symbols are explained as linker fill and need no source symbols."

- record_id: TOOL-001
  topic_id: TOOL
  title: "Building an MSVC 7.0 PCH with cl_dir requires a PCH path CL6_MAP entry and a Wine wrapper"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "MSVC 7.0's c2.dll reopens the PCH file through the canonical path kept by c1xx; with CL6_MAP that becomes the original tree's C:\\Black path, and wibo/wine fail to open it (CreateFileA filename c:\\black\\build\\bw1w120\\src\\lionhead\\lhlog\\ver4.0\\lhlogpch.pch -> ENOENT). Adding a CL6_MAP pair mapping the PCH output file path to itself as a Z: host path makes the PCH build under Wine and the /Yu unit compile under wibo succeed. tools/project.py passes cl_pch_wrapper for the PCH edge, permits PCH with cl_dir (adding /FI, /Yu and a cl_up-relative /Fp after the dir-cflags rewrite), and adds the per-unit PCH-file CL6_MAP override for cl6+cl_dir+PCH units."
  consequence: "MSVC 7.0 LHLog units can build from within their directory with /Yu; future 1.20/1.30 MSVC 7.0 PCH users must keep the Wine PCH wrapper and the PCH-file CL6_MAP pair. All LHLog units are Matching in 1.20 and 1.30."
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

- record_id: TOOL-003
  topic_id: TOOL
  title: "tools/project.py reorder_sections option runs tools/reorder-object-sections.py after fold for a compiled COFF unit"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "Object option reorder_sections=True adds a reorder_sections ninja rule that runs python tools/reorder-object-sections.py <module>/symbols.txt <in.o> <out.o> --splits <splits.txt> --unit <unit> on the unit's folded object. The tool restricts target symbols to that unit's .text/.rdata ranges, ranks sections by the first real symbol's target address minus its section offset (so a vftable section whose symbol is at +4 still ranks at its locator slot), keeps unmatched sections in their original relative order, remaps symbol and COMDAT-association section indices, and copies section data and relocations without changes. configure.py sets reorder_sections=True on Lionhead/LHLog/ver4.0/LHGenLog.cpp, LHVersion.cpp and Black/villagernames.cpp."
  consequence: "A compiled unit whose compiler section emission order differs from the target can still be linked from source when its functions and read-only data are sorted to the target order; the splits/unit filter avoids misranking duplicate local symbol names such as _CellSize, and the optional fold step runs before the reorder, so the reorder sees the folded object."
  sources:
    - "tools/reorder-object-sections.py"
    - "tools/project.py (Object option, reorder_sections rule, build edge after fold)"
    - "configure.py (LHGenLog.cpp and LHVersion.cpp Object options)"
    - ".ai/core-log.md entries 6 and 11"
  verification: "Verified 2026-12-17 on BW1W120 and BW1W130: ninja build/BW1W120/ok and build/BW1W130/ok both report 16 files OK after removing the stale fold objects and regenerating them through the new reorder edge. Revised 2026-12-17 (core-log entry 11): the rule now passes --splits/--unit and ranks by the first symbol with its section offset subtracted; re-verified on 1.20/1.30 including LHGenLog/LHVersion and villagernames."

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

- record_id: COMP-005
  topic_id: COMP
  title: "RegistryRetrieveVal matches MSVC 7.0 and MSVC 6.4 targets with non-volatile bufferSize storage read through a volatile reference"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "In Lionhead/LHLog/ver4.0/LogUtils.cpp, MSVC 7.0 (cl 13.00.9466, /O2 /Og /Ob1 /MT /Z7 /GX with the LHLogPCH precompiled header) compiles RegistryRetrieveVal at 96.4% when bufferSize is a plain unsigned long: the compiler keeps bufferSize in ebx across the enumeration loop, saves ebx at function entry, swaps the bufferSize/index stack slots, and differs from the target in 36 bytes of register allocation. Declaring bufferSize directly as `volatile unsigned long` matches the 1.20/1.30 target exactly, but the MSVC 6.4 1.00/1.10/Creature Isle target differs from that compile by 23 bytes in two instruction-schedule swaps: the initial volatile store issues after the assertion cmp in the target and before it otherwise, and the bufferSize reload after delete[] largeBuffer issues before add esp,4 in the target and after it otherwise. Keeping non-volatile storage and reading it through a volatile reference (`unsigned long bufferSizeStorage = *val_size; volatile unsigned long& bufferSize = bufferSizeStorage;`) with the two `dataSize = bufferSizeStorage;` reads compiles RegistryRetrieveVal byte-identical to both the 1.20/1.30 MSVC 7.0 target and the 1.00/1.10/Creature Isle MSVC 6.4 target. The 1.00 and 1.10 target function bytes are identical, and Creature Isle ships the 1.10 DLL."
  consequence: "LogUtils.cpp uses the non-volatile storage plus volatile reference shape and LogUtils is Matching in configure.py; all LHLog units are Matching. ninja build/BW1W120/ok and ninja build/BW1W130/ok both report 16 files OK with LogUtils linked from its compiled object. The MSVC 6.4 RegistryRetrieveVal compile matches the original 1.00 and 1.10 DLL function bytes; full 1.00/1.10/Creature Isle executable builds remain blocked by their other missing original files locally."
  sources:
    - "src/Lionhead/LHLog/ver4.0/LogUtils.cpp (RegistryRetrieveVal bufferSize storage and dataSize assignments)"
    - "build/BW1W120/LHLog/obj/Lionhead/LHLog/ver4.0/LogUtils.o and build/BW1W130/LHLog/obj/Lionhead/LHLog/ver4.0/LogUtils.o target objects"
    - "orig/BW1W100/lhlogr.dll, orig/BW1W110/LHLogR.dll, orig/BW1W120/LHLogR.dll, orig/BW1W130/LHLogR.dll"
    - "docs/msvc7_lhlog_order.md LogUtils section"
    - ".ai/core-log.md entries 8, 9 and 10"
  verification: "Verified 2026-12-17 by compiling LogUtils with the build's MSVC 7.0 and 6.4 commands, comparing RegistryRetrieveVal instruction streams and section bytes with the target objects for plain, direct-volatile and storage-plus-reference bufferSize, and running ninja build/BW1W120/ok and build/BW1W130/ok (16 files OK each); the 1.00/1.10 DLL target function bytes match the MSVC 6.4 compile exactly. Revised 2026-12-17 (core-log entry 10): the 23-byte MSVC 6.4 schedule difference is resolved by the storage-plus-volatile-reference shape and LogUtils is Matching."

- record_id: COMP-006
  topic_id: COMP
  title: "1.00/1.10/Creature Isle LHLog builds need VC6 SP4 symbol edits, the LHLogDebugBreak fold and the 6.4 compiler for Creature Isle"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "The original LHLogR.dll files recovered from retail media match config/*/build.sha1: 1.00 from the retail ISO is 30a92037f5b0df604e5fa63aedb4633a6fcdb226, and 1.10 from the 1.1 patch is 34419383df8eafc4c4a755cb84da38e64b598f80; Creature Isle ships the same 34419383... DLL. Rebuilding each LHLog module from source with VC6 SP4 (MSVC/6.4) requires: (a) naming `?LHLogDebugBreak@@YAXXZ` as the function at the DebugBreak import-thunk address and the old `_DebugBreak`/`fn_0x10009a90` name as its label alias, so the static per-unit LHLogDebugBreak copies fold onto it; (b) in BW1W100 symbols, naming the initializer placeholders `_$E_10002680`, `_$E_10002690`, `_$E_100026B0`, `_$E_100026C0` and the helpers `?GetFilterToken@@YAPADPAD0@Z` and `?ContainsText@@YAHPAD0@Z`; (c) syncing config/BW1WCI/LHLog symbols.txt and splits.txt to 1.10's, since the DLL is byte-identical; (d) adding `?LHLogDebugBreak@@YAXXZ` to config.icf_static_folds['LHLog'] for 1.00/1.10/Creature Isle (1.00 also keeps `?ArrayUnwindFilter@@YAHPAU_EXCEPTION_POINTERS@@@Z`); (e) building Creature Isle LHLog with MSVC/6.4 instead of the game's MSVC/6.5, because its LHLogR.dll is 1.10's SP4 build."
  consequence: "configure.py applies the LHLogDebugBreak static fold to 1.00/1.10/1.20/1.30/Creature Isle and uses MSVC/6.4 for Creature Isle LHLog. config/BW1W100/LHLog/symbols.txt, config/BW1W110/LHLog/symbols.txt, config/BW1WCI/LHLog/symbols.txt and config/BW1WCI/LHLog/splits.txt (synced from 1.10) carry the symbol fixes. With these and the COMP-005 LogUtils source shape, the 1.00, 1.10 and Creature Isle LHLogR.dll hashes match their originals."
  sources:
    - "config/BW1W100/LHLog/symbols.txt, config/BW1W110/LHLog/symbols.txt, config/BW1WCI/LHLog/symbols.txt and splits.txt"
    - "configure.py (icf_static_folds, lhlog_compiler_version)"
    - "orig/BW1W100/lhlogr.dll, orig/BW1W110/LHLogR.dll, orig/BW1WCI/LHLogR.dll and config/*/build.sha1"
    - ".ai/core-log.md entry 9"
  verification: "Verified 2026-12-17 by rebuilding the LHLog module for BW1W100, BW1W110 and BW1WCI with the documented original DLLs and comparing the post-patched LHLog.dll SHA-1 with the originals; 1.20 and 1.30 still report 16 files OK with ninja build/*/ok. Full-executable builds for 1.00/1.10/Creature Isle were not run because the other original files are not present locally. Revised 2026-12-17 (core-log entry 10): LogUtils is Matching with the COMP-005 source shape; all LHLog units are Matching."

```

- record_id: COMP-007
  topic_id: COMP
  title: "ScriptMisc has an unnamed 4-byte .bss slot from an unreferenced UnusedStatic, and 1.30 needs its call_rel32 padding row"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "The BW1W120 ScriptMisc target .bss range 0x00D99004..0x00D9900C contains `_white` at +0x4 and an unnamed 4-byte slot at 0x00D99008; the same 8-byte layout exists in all five versions. Adding `static uint32_t UnusedStatic = 0;` to ScriptMisc.cpp fills the slot, and naming it `_UnusedStatic` in the version symbols files matches the compiled object. In 1.30 the target additionally holds a five-byte call at 0x0071234B to 0x004034F9 in the gap after the white initializer, so `config/BW1W130/padding.txt` needs `0x0071234B call_rel32 0x004034F9  # ScriptMisc` when ScriptMisc is linked from its compiled object."
  consequence: "ScriptMisc is Matching in configure.py; all five version symbols files name `_UnusedStatic`, and BW1W130's padding table restores its padding call. Adding an unreferenced zero-initialized static is the general way to fill an unnamed target .bss slot; matching a 1.30 unit whose target has SafeDisc call padding requires the corresponding padding row."
  sources:
    - "src/Black/ScriptMisc.cpp"
    - "config/BW1W100/symbols.txt, config/BW1W110/symbols.txt, config/BW1W120/symbols.txt, config/BW1W130/symbols.txt, config/BW1WCI/symbols.txt"
    - "config/BW1W130/padding.txt"
    - ".ai/core-log.md entry 10"
  verification: "Verified 2026-12-17 with decomp-diff object comparisons and ninja build/BW1W120/ok and build/BW1W130/ok (16 files OK each) after ScriptMisc was set to Matching and the padding row added."

- record_id: COMP-008
  topic_id: COMP
  title: "VillagerCivic needs ordered .rdata float definitions, a named FootpathDistance symbol and shared COMDAT marks"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "The VillagerCivic target .rdata order is 1000.0f, ClearAreaSearchStep (10.0f), NumDaysInYear (365.25f), SecondsInDay (86400.0f) in all versions; MSVC lays these plain constants in source declaration order, so the two VillagerCivic.cpp definitions must precede the GameTimeConstants.h include. The 1000.0f slot is defined in source as `const float VillagerCivicThousand = 1000.0f;` with an inline accessor (so MSVC emits the unused const) and named `_VillagerCivicThousand` at the .rdata start in all five version symbols files. The target 0x00C23704 .data start in 1.20 is a 40.0f static whose symbol is absent from the original symbol list; naming it `_BuildingSiteFootpathDistance` at the .data start in the version symbols files matches it. The `__real@4@3ffbe147ae0000000000` 0.11f constant and the VillagerCivic source-path string literal need `comdat` marks in the version symbols files so lld-link keeps the image copy when VillagerCivic is linked as compiled; tools/mark-shared-comdats.py --version BW1W120 --unit VillagerCivic --apply adds them for 1.20 (the corresponding symbols were marked in 1.00/1.10/Creature Isle and 1.30 from the same COMDAT set)."
  consequence: "VillagerCivic is Matching in configure.py; keep its two .rdata definitions ahead of the GameTimeConstants.h include, keep the `VillagerCivicThousand` definition and its inline accessor, and keep the `_VillagerCivicThousand` and `_BuildingSiteFootpathDistance` symbol entries, and keep the shared COMDAT marks. Its remaining COMDAT extras (vector iterators, ctype guard and anonymous real constants) are discarded or folded by the linker."
  sources:
    - "src/Black/VillagerCivic.cpp"
    - "config/BW1W100/symbols.txt, config/BW1W110/symbols.txt, config/BW1W120/symbols.txt, config/BW1W130/symbols.txt, config/BW1WCI/symbols.txt"
    - "tools/mark-shared-comdats.py"
    - ".ai/core-log.md entry 10"
  verification: "Verified 2026-12-17 with decomp-diff section/object comparisons and ninja build/BW1W120/ok and build/BW1W130/ok (16 files OK each) after VillagerCivic was set to Matching."

- record_id: COMP-009
  topic_id: COMP
  title: "villagernames needs reorder_sections to place its vftable COMDAT before plain _CellSize"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "The target villagernames linked .rdata has `??_7VillagerName@@6B@` at 0x0099A9BC (with its locator slot at 0x0099A9B8) before `_CellSize` at 0x0099A9C0. The compiled object emits the plain `.rdata` `_CellSize` section before the vftable COMDAT, so a direct link puts CellSize first and shifts the vftable relocation by 4 bytes (first difference at 0x00762862 in 1.20). `Black/villagernames.cpp` is set to Matching with `reorder_sections=True`; `tools/reorder-object-sections.py` now ranks sections by the first real symbol's target address minus its section offset and filters target addresses with the unit's splits ranges, which handles the +4 vftable symbol and duplicate local names like `_CellSize`. The 1.30 target also has four SafeDisc padding runs in the unit (`0x007675F1`, `0x00767678`, `0x00767747`, `0x00767B99`) restored by `config/BW1W130/padding.txt`."
  consequence: "villagernames is Matching in configure.py with reorder_sections=True; the reorder rule passes splits/unit so duplicate local symbol names resolve to this unit's address, and 1.30 needs the villagernames padding rows. The first real symbol (not only value-0 symbols) with its offset subtracted is the general ranking for sections whose first symbol sits after a prefix such as a vftable locator."
  sources:
    - "src/Black/villagernames.cpp"
    - "config/BW1W120/symbols.txt, config/BW1W130/symbols.txt, config/BW1W130/padding.txt"
    - "config/BW1W120/splits.txt, config/BW1W130/splits.txt"
    - "tools/reorder-object-sections.py, tools/project.py"
    - "docs/msvc7_lhlog_order.md"
    - ".ai/core-log.md entry 11"
  verification: "Verified 2026-12-17 with decomp-diff object comparisons, a 1.20 link trial showing the 0x00762862 vftable relocation shift before reorder, then ninja build/BW1W120/ok and build/BW1W130/ok both reporting 16 files OK after the reorder change and 1.30 padding rows."


- record_id: COMP-010
  topic_id: COMP
  title: "GJSpline reproduces the 4-byte link padding before its .bss with an unreferenced uninitialised static"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "In the target image the preceding GJProperty bss symbols end 4 bytes before Black/GJSpline.cpp's bss start (for example 0x00D066C4 vs 0x00D066C8 in 1.20, with the same gap in 1.00/1.10/1.30/Creature Isle) because the GJSpline slot is 8-byte aligned. The compiled GJSpline object's `.bss` contains only 4-byte symbols so its section is 4-byte aligned, lld-link starts it without the 4-byte pad, and the first relocation difference is the `_OneOverLogHalf` store at 0x00590000 (0x00D066C4 instead of 0x00D066C8). Declaring `static int AlignmentPad;` (uninitialised, unreferenced) before `static int Unused = 0;` makes the compiler reserve an unnamed 4-byte .bss slot at offset 0, placing `_OneOverLogHalf` at +4 and the other three symbols at +8/+12/+16 for a 20-byte section; after the link padding this gives all target addresses. The 1.30 target also has six text padding runs in the unit (0x005935D7, 0x005936B1, 0x005938B6, 0x005939E2, 0x00593CAA, 0x00593DA8) restored by config/BW1W130/padding.txt."
  consequence: "GJSpline is Matching in configure.py; keep the AlignmentPad declaration ahead of the used statics and the six BW1W130 padding rows. An unreferenced uninitialised static gives a unit's bss section a reserved unnamed slot without adding a symbol to the image; this is the source-level way to reproduce link-time bss alignment padding."
  sources:
    - "src/Black/GJSpline.cpp"
    - "config/BW1W120/symbols.txt, config/BW1W120/splits.txt, config/BW1W130/symbols.txt, config/BW1W130/splits.txt"
    - "config/BW1W130/padding.txt"
    - "docs/msvc6_data_order.md"
    - ".ai/core-log.md entry 12"
  verification: "Verified 2026-12-17 by compiling GJSpline and checking the bss symbol offsets (OneOverLogHalf +4, Unused +8, materials +12/+16) and by ninja build/BW1W120/ok and ninja build/BW1W130/ok both reporting 16 files OK; the same 4-byte gap was checked in the symbol/split ranges of all five versions."

- record_id: COMP-011
  topic_id: COMP
  title: "CreatureScript matches with the extra 0.7f constant, string COMDAT marks, and 1.30 symbols/padding"
  status: VERIFIED
  verified_date: 2026-12-17
  statement: "The target CreatureScript .rdata holds seven 4-byte internal constants in all versions: MaxFloat, AttitudeFeedbackDecay, NumDaysInYear, SecondsInDay, MoveToPosBaseDistance (22.0f), MoveToPosDistanceScale (0.7f) and a second unnamed 0.7f slot at the end of the range (for example lbl_008D15C8 in 1.20, lbl_008D65D0 in 1.30, and the last 4 bytes of the 12-byte lbl_008103F0 in 1.00). Adding `const float MoveToPosDistanceScale2 = 0.7f;` plus an uncalled inline accessor `GetMoveToPosDistanceScale2` emits the slot in plain .rdata with no code change, and the split entries are named `_MoveToPosDistanceScale2` (and the 1.00 range is split into `_MoveToPosBaseDistance`, `_MoveToPosDistanceScale`, `_MoveToPosDistanceScale2` at 0x008103F0/4/8). The 1.20 unit has a 5-byte SafeDisc call padding at 0x004F660B (`e869b2f0ff`). In 1.30 the target's `?ScriptTurnOnDesireAndMakeItMaximum@Creature@@QAEXW4CREATURE_DESIRES@@@Z` was mis-typed as an object size 4 at 0x004F8CE0 before `fn_004F8CE0` size 0x30; changing the symbol to a function of size 0x30 and removing the duplicate fn symbol matches the compiled function. The 1.30 target also has nine padding chunks: 13 bytes at 0x004F8973 after the SecondsPerYear initializer's ret (inside the 0x20-byte _$E_004F8960 slot), and 5/8/15/12/8/7/13/13 bytes at 0x004F899B, 0x004F8BD8, 0x004F8CB1, 0x004F8EE4, 0x004F91B8, 0x004F9299, 0x004F9383 and 0x004F9493. Compiled strings, RTTI and SubArgument vftables/functions need comdat marks in config/BW1W120/symbols.txt and config/BW1W130/symbols.txt; tools/mark-shared-comdats.py --version V --unit CreatureScript --apply added them (17 entries in 1.20, 15 in 1.30). Both ninja build/BW1W120/ok and ninja build/BW1W130/ok report 16 files OK."
  consequence: "CreatureScript is Matching in configure.py; keep the extra 0.7f constant with its inline accessor, the shared COMDAT marks, the corrected 1.30 ScriptTurnOnDesireAndMakeItMaximum symbol, and the 1.20/1.30 padding rows. An unnamed repeated const slot can be reproduced with a duplicate const declaration forced by an uncalled inline accessor; a 1.30 symbol mis-typed as a 4-byte object before a fn_ symbol should be corrected to a function entry."
  sources:
    - "src/Black/CreatureScript.cpp"
    - "config/BW1W100/symbols.txt, config/BW1W110/symbols.txt, config/BW1W120/symbols.txt, config/BW1W130/symbols.txt, config/BW1WCI/symbols.txt"
    - "config/BW1W120/padding.txt, config/BW1W130/padding.txt"
    - "docs/msvc6_data_order.md"
    - ".ai/core-log.md entry 13"
  verification: "Verified 2026-12-17 with decomp-diff object section comparisons and ninja build/BW1W120/ok and ninja build/BW1W130/ok both reporting 16 files OK; 1.00/1.10/Creature Isle were not linked because their original executables are absent locally, but their split/symbol layouts were updated to the same seven-constant shape."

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
