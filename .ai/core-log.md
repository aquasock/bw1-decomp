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

## 3 COMMIT Unreleased 2026-12-17T10:05:27-07:00

#### Coming From:

Unreleased bb9dec9

#### Purpose:

Evaluate the remaining NonMatching LHLog units (`LHGenLog`, `LHVersion`, `LogUtils`) against their new PCH-built objects and determine whether any can be flipped.

#### Outcome:

The evaluation did not produce a matching flip: trial builds with `LHGenLog` or `LHVersion` set to `Matching` changed `build/BW1W120/LHLog.dll` and failed `build.sha1`, so both were reverted and the working tree was restored to `bb9dec9` with `ninja build/BW1W120/ok` again reporting `16 files OK`. `LHGenLog` reports 99.58% code and 100% data; its target addresses differ from the current compiled emission order because MSVC 7.0 optimized compiles defer functions that call forward-defined functions (confirmed with local cl 13.00.9466 test compiles, where `/O2 /Og /Ob1` moved a forward-calling function but `/Od` kept source order), and the target has caller-before-callee pairs in `CreateLogTextT -> VCreateLogText`, `RawLogT -> SetLocalError` and `LogWin32ErrorT -> SetLocalError`; `LHGenLog` and `LHVersion` also have target `.text$x` pad symbols (`pad_00_10014065_text`, `pad_00_10014085_text`, `pad_00_100140A8_text`) whose bytes are missing from the compiled section layout. `LHVersion` reports 99.92% code and 100% data with the same missing pad and emission-order issues; `LogUtils` remains at 43.17% code with `RegistryRetrieveVal` at 96.4% and is not ready to evaluate further. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the `.ai/` diff, confirmed `.ai/core.md` was not changed, and validated entry 3 as a six-section entry with allowed Status values and an ending `---`.

#### Next Steps:

Investigate the MSVC 7.0 optimized function-emission ordering rule and the target `.text$x` pad layout for `LHGenLog`/`LHVersion`, then decide whether source ordering or a post-compile object layout adjustment is the faithful approach before retrying those flips.

#### Files Modified:

None.

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 4 COMMIT Unreleased 2026-12-17T10:32:04-07:00

#### Coming From:

Unreleased caab694e

#### Purpose:

Add a complete Wine compiler-wrapper build path for Linux and evaluate whether MSVC 6.5 `/YX` under Wine reproduces the target layouts of the remaining `pch=False` NonMatching units.

#### Outcome:

`tools/project.py` now gives a `cl_dir` unit with a POSIX Wine wrapper a `cl_cwd` variable (`cd <cl_dir> && `) placed ahead of `CL6_MAP` and the wrapper in the `cl`, `cl_label` and `cl_pch` rules, because Wine has no working-directory option, and sets `label_up` for the label step. Full matching builds run under `python configure.py --version BW1W120 --wrapper wine && ninja build/BW1W120/ok` and the same for BW1W130, each reporting `16 files OK`; the default wibo builds of both versions were rerun and also report `16 files OK`. `/YX` was confirmed to abort under wibo (`missing import MoveFileExW`) but run under Wine 10.0; standalone `/YX` compiles of the NonMatching `pch=False` units (EditorIconBase, GestureSystemMatch, MPFEDatabase, MPFEGameStartMessages, SpellShield, TotemStatue, Town, UtilsMath, VillagerStates, WorshipTotem) produced the same `.bss` order as the current `pch=False` build for most of them, a different non-target order for GestureSystemMatch, and none matched the target layout better, so no unit was flipped and the build keeps `pch=False`. `docs/msvc6_pch.md` records the Wine full-build path and the `/YX` probe result. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the `.ai/` diff, confirmed `.ai/core.md` was not changed, and validated entry 4 with the six-section template, allowed Status values and trailing `---`.

#### Next Steps:

Use the Wine wrapper for MSVC 7.0 `/YX` experiments or other Wine-only tooling when wibo cannot run a compiler step, and continue investigating the LHGenLog/LHVersion MSVC 7.0 emission-order and `.text$x` pad blockers.

#### Files Modified:

- tools/project.py
- docs/msvc6_pch.md

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 5 COMMIT Unreleased 2026-12-17T10:49:34-07:00

#### Coming From:

Unreleased 50d8031c

#### Purpose:

Investigate why `LHGenLog` and `LHVersion` still fail to match despite the MSVC 7.0 PCH fix by examining their call graphs, `.text$x`/`.xdata$x` layout and function-emission order.

#### Outcome:

The investigation did not produce a matching flip and the working tree was left clean, with `python3 configure.py --version BW1W120 && ninja build/BW1W120/ok` reporting `16 files OK`. `LHGenLog` and `LHVersion` remain `NonMatching`; both report 100% data and only their `pad_00_10014065_text`, `pad_00_10014085_text` and `pad_00_100140A8_text` `.text$x` symbols missing from the report. Object analysis showed that `LHGenLog`'s compiled call graph has one SCC of seven functions (`CreateLogTextT`, `RawLogT`, `LogWin32ErrorT`, `LogWin32ErrorS`, `GetFileName`, `SetLocalError`, `VCreateLogText`) and that the target order differs from the compiled one; target `.text$x`/`.xdata$x` sections also have a different shape (four `.text$x` sections and three `.xdata$x` sections versus two `.text$x` and two `.xdata$x` in the compiled object). MSVC 7.0 small-file probes confirmed forward-call deferral and non-simple SCC behavior, and source-block reorder probes using a temporary compile oracle did not reach the target order before the search was interrupted. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 5's six sections and Status values, and confirmed the log ends with `---`.

#### Next Steps:

Continue modeling the MSVC 7.0 function-emission order for the seven-function `LHGenLog` SCC and identify the source or compiler construct that produces the target `.text$x`/`.xdata$x` pads before retrying the `LHGenLog` and `LHVersion` flips.

#### Files Modified:

None.

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 6 COMMIT Unreleased 2026-12-17T11:20:16-07:00

#### Coming From:

Unreleased c8adddd3

#### Purpose:

Make the MSVC 7.0 LHGenLog and LHVersion units link from their compiled objects by reproducing the target section order and removing the duplicate LHLogDebugBreak COMDAT.

#### Outcome:

Implemented `tools/reorder-object-sections.py` and a `reorder_sections=True` Object option in `tools/project.py` that runs it after the fold step, sorting the compiled COFF object's `.text` and `.rdata` section headers to the target symbol address order without changing section data or relocations; `configure.py` now sets that option on LHGenLog and LHVersion, flips both to `Matching`, and adds `?LHLogDebugBreak@@YAXXZ` to `config.icf_static_folds["LHLog"]` for BW1W120 and BW1W130 so the fold removes LHVersion's duplicate copy before reordering. `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`, with LHLog.dll matching the original `3c42f20350da2c54eb1ba0a61829b94d9883669a`; the 1.00/1.10/Creature Isle builds were not testable here because their original DLLs are not present. The target `.text$x` pad symbols were confirmed to be linker 0xCC fill between separately aligned compiled `.text$x` COMDAT sections rather than missing compiler output. `docs/msvc7_lhlog_order.md` records the mechanism. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated the revised COMP-003 and TOOL-003 records and entry 6's six sections, Status values and trailing `---`, and confirmed the log has 6 of 100 entries.

#### Next Steps:

Evaluate the remaining NonMatching LHLog unit, LogUtils, and verify whether the 1.00/1.10/Creature Isle builds accept the same `reorder_sections` treatment when their original binaries are available.

#### Files Modified:

- configure.py
- docs/msvc7_lhlog_order.md
- tools/project.py
- tools/reorder-object-sections.py

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 7 COMMIT Unreleased 2026-12-17T11:33:44-07:00

#### Coming From:

Unreleased 1149b8c4

#### Purpose:

Bring the repository documentation up to date after the MSVC 7.0 LHLog work and the upstream rebase, and record the project's attribution policy.

#### Outcome:

Updated `README.md` with the complete documentation index, the upstream `openblack/bw1-decomp` reference and contributor credit link, and a credits and attribution section stating that all decompilation credit belongs to the original project's authors and contributors and that this checkout and its maintainer claim no separate credit. Updated `docs/msvc6_pch.md` to cross-reference the MSVC 7.0 LHGenLog/LHVersion section-order note and to distinguish its historical PCH result table from the current Matching status of LHAssert, LHGenLog and LHVersion, with both full matching builds reporting 16 files OK. Revised `.ai/core-reference.md` COMP-002 to remove the stale statement that LHGenLog and LHVersion remain NonMatching, leaving LogUtils as the only NonMatching LHLog unit. Verified every local README documentation link exists. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 7's six sections, Status values and trailing `---`, and confirmed the log has 7 of 100 entries. No build or source changes were made in this documentation cycle.

#### Next Steps:

Turn to the TinyCreature reference questions: determine how the original engine performs graphics LOD selection and document how the creature AI works, starting from the decompiled sources and symbols now available.

#### Files Modified:

- README.md
- docs/msvc6_pch.md

#### Status:

- Build: N/A
- Deployment: N/A
- User Test: N/A

---

## 8 COMMIT Unreleased 2026-12-17T11:41:06-07:00

#### Coming From:

Unreleased 5b194f62

#### Purpose:

Make the remaining NonMatching LHLog unit, LogUtils, match the original binaries by reproducing the MSVC 7.0 register allocation of RegistryRetrieveVal.

#### Outcome:

RegistryRetrieveVal in `src/Lionhead/LHLog/ver4.0/LogUtils.cpp` differed from the target only in register allocation: with a plain `unsigned long bufferSize`, MSVC 7.0 kept it in `ebx` across the enumeration loop and saved `ebx` at function entry, while the target reloads `bufferSize` from its stack slot and saves `ebx` after the early return. Declaring it `volatile unsigned long bufferSize` makes the compiled function byte-identical to the target object, and all 21 target LogUtils functions match. LogUtils is now set to `Matching` in `configure.py`; `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`, and all LHLog units are Matching in 1.20 and 1.30. The 1.00, 1.10 and Creature Isle builds were not testable here because their original LHLogR.dll files are not present. `docs/msvc7_lhlog_order.md` and `docs/msvc6_pch.md` were updated with the LogUtils result, and `.ai/core-reference.md` gained COMP-005 and revised COMP-002 and TOOL-001. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 8's six sections, Status values and trailing `---`, and confirmed the log has 8 of 100 entries.

#### Next Steps:

Verify the 1.00, 1.10 and Creature Isle builds for the LogUtils volatile change when their original DLLs are available, and continue with the next NonMatching unit.

#### Files Modified:

- configure.py
- docs/msvc6_pch.md
- docs/msvc7_lhlog_order.md
- src/Lionhead/LHLog/ver4.0/LogUtils.cpp

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 9 COMMIT Unreleased 2026-12-17T12:16:40-07:00

#### Coming From:

Unreleased 3170eb02

#### Purpose:

Verify the LHLog Matching flips against the 1.00, 1.10 and Creature Isle targets and fix the cross-version build breakage that the 1.20/1.30-only verification had left.

#### Outcome:

Recovered the original LHLogR.dll files for 1.00 (retail ISO, SHA-1 30a92037f5b0df604e5fa63aedb4633a6fcdb226) and 1.10/Creature Isle (1.1 patch, SHA-1 34419383df8eafc4c4a755cb84da38e64b598f80, identical in both), matching config/*/build.sha1. Rebuilding the LHLog module from source with VC6 SP4 showed that LHAssert, LHGenLog and LHVersion match in 1.00/1.10/Creature Isle after: naming `?LHLogDebugBreak@@YAXXZ` as the function at the DebugBreak thunk address and its old `_DebugBreak`/`fn_0x10009a90` name as the alias, so the LHLogDebugBreak static fold resolves; filling the 1.00 initializer and helper placeholder names (`_$E_10002680`..`_$E_100026C0`, `?GetFilterToken@@YAPADPAD0@Z`, `?ContainsText@@YAHPAD0@Z`); syncing the Creature Isle LHLog symbols/splits to 1.10's (same DLL); applying the `?LHLogDebugBreak@@YAXXZ` static fold to 1.10/1.00/Creature Isle; and building Creature Isle LHLog with MSVC/6.4 rather than the game's MSVC/6.5. LogUtils was the exception: the `volatile unsigned long bufferSize` form matches 1.20/1.30 exactly, but the MSVC 6.4 1.00/1.10/Creature Isle target still differs by 23 bytes in two instruction schedule swaps in RegistryRetrieveVal, so LogUtils was set back to NonMatching (Matching requires all five versions byte-identical). Verified reconstructed LHLogDLL hashes against the original LHLogR.dll for 1.00, 1.10 and Creature Isle, and re-ran ninja build/BW1W120/ok and build/BW1W130/ok (16 files OK each). The core-syntax audit re-read .ai/core.md and .ai/core-syntax.md, inspected the complete .ai/ diff, confirmed .ai/core.md was unchanged, validated entry 9's six sections, Status values and trailing ---, and confirmed the log has 9 of 100 entries.

#### Next Steps:

Find the source/compiler cause of the 23-byte MSVC 6.4 RegistryRetrieveVal instruction-schedule difference so LogUtils can become Matching in all five versions, and run full BW1W100/BW1W110/BW1WCI builds when their remaining original files are present.

#### Files Modified:

- .ai/core-log.md
- .ai/core-reference.md
- config/BW1W100/LHLog/symbols.txt
- config/BW1W110/LHLog/symbols.txt
- config/BW1WCI/LHLog/symbols.txt
- config/BW1WCI/LHLog/splits.txt
- configure.py
- docs/msvc6_pch.md
- docs/msvc7_lhlog_order.md

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 10 COMMIT Unreleased 2026-12-17T14:53:02-07:00

#### Coming From:

Unreleased a329e2cb

#### Purpose:

Close the two near-complete non-matching Black units, ScriptMisc and VillagerCivic, finish LogUtils across the MSVC 6.4 and MSVC 7.0 targets, and repair the CreatureRoom::UpdateMouse compile regression left by the upstream rebase.

#### Outcome:

Repaired the upstream `CreatureRoom.h` change by returning `bool32_t` from `CreatureRoom::UpdateMouse`. Making ScriptMisc match required adding the unreferenced `static uint32_t UnusedStatic = 0;` that fills the target's unnamed 4-byte .bss slot, naming `_UnusedStatic` at the gap address in all five version symbols files, and adding the BW1W130 padding row `0x0071234B call_rel32 0x004034F9` for the call in the target gap after the white initializer. Making VillagerCivic match required defining `const float VillagerCivicThousand = 1000.0f;` with an inline accessor and placing it with `ClearAreaSearchStep` ahead of the `GameTimeConstants.h` include to reproduce the target .rdata declaration order, naming `_VillagerCivicThousand` at the .rdata start and `_BuildingSiteFootpathDistance` at the .data start in all five version symbols files, and marking the shared `__real@4@3ffbe147ae0000000000` constant and VillagerCivic source-path string as COMDAT in the symbol tables. Making LogUtils match required replacing the direct `volatile unsigned long bufferSize` with non-volatile `bufferSizeStorage` read through a `volatile unsigned long& bufferSize` reference and using `bufferSizeStorage` for the two `dataSize` reads, which reproduces both the MSVC 7.0 1.20/1.30 target schedules and the MSVC 6.4 1.00/1.10/Creature Isle target schedule; the 6.4 RegistryRetrieveVal instruction stream matches the original 1.00 and 1.10 DLL bytes exactly. All three units are `Matching` in `configure.py`; final `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`. Full 1.00/1.10/Creature Isle executable builds remain unrun because their original executables and other DLLs are absent locally, although the 6.4 function comparison covers the LogUtils change and the symbol-table additions were made for those versions. Updated `docs/msvc7_lhlog_order.md` and `docs/msvc6_pch.md`, and revised `.ai/core-reference.md` COMP-002, COMP-005 and COMP-006 and added COMP-007 and COMP-008; the core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 10's six sections, Status values and trailing `---`, and confirmed the log has 10 of 100 entries.

#### Next Steps:

Run full BW1W100, BW1W110 and BW1WCI builds when their remaining original files are available to confirm the ScriptMisc and VillagerCivic symbol and COMDAT additions in those versions, then continue with the next NonMatching unit.

#### Files Modified:

- config/BW1W100/symbols.txt
- config/BW1W110/symbols.txt
- config/BW1W120/symbols.txt
- config/BW1W130/padding.txt
- config/BW1W130/symbols.txt
- config/BW1WCI/symbols.txt
- configure.py
- docs/msvc6_pch.md
- docs/msvc7_lhlog_order.md
- src/Black/CreatureRoom.cpp
- src/Black/ScriptMisc.cpp
- src/Black/VillagerCivic.cpp
- src/Lionhead/LHLog/ver4.0/LogUtils.cpp

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 11 COMMIT Unreleased 2026-12-17T15:11:42-07:00

#### Coming From:

Unreleased 19182f5c

#### Purpose:

Close the villagernames unit by fixing the vftable-versus-rdata section order through the existing reorder_sections build step and restoring its 1.30 padding runs.

#### Outcome:

Made `Black/villagernames.cpp` Matching with `reorder_sections=True` after establishing that the target linked image places the `??_7VillagerName@@6B@` vftable COMDAT (locator at 0x0099A9B8, vtable at 0x0099A9BC) before the plain `.rdata` `_CellSize` constant at 0x0099A9C0, while the compiled object emitted CellSize first and shifted the vftable relocation by four bytes at 0x00762862. Extended `tools/reorder-object-sections.py` to rank each section by its first real symbol's target address minus the symbol's section offset (so the +4 vftable symbol ranks at its locator slot) and to accept `--splits`/`--unit` filters that restrict target addresses to the unit's `.text`/`.rdata` ranges, disambiguating repeated local names such as `_CellSize`; `tools/project.py` now passes those arguments for every `reorder_sections` unit. Added four BW1W130 SafeDisc padding rows for villagernames at 0x007675F1, 0x00767678, 0x00767747 and 0x00767B99. Final `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`, including LHGenLog/LHVersion after removing their stale reordered objects to re-exercise the updated rule. Full 1.00/1.10/Creature Isle executable builds remain unrun because their original executables are absent locally. Revised `.ai/core-reference.md` TOOL-003 and added COMP-009, and updated `docs/msvc7_lhlog_order.md`; the core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 11's six sections, Status values and trailing `---`, and confirmed the log has 11 of 100 entries.

#### Next Steps:

Run full BW1W100, BW1W110 and BW1WCI builds when their remaining original files are available to confirm the villagernames reorder and padding changes in those versions, then continue with the next NonMatching unit.

#### Files Modified:

- config/BW1W130/padding.txt
- configure.py
- docs/msvc7_lhlog_order.md
- tools/project.py
- tools/reorder-object-sections.py

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 12 COMMIT Unreleased 2026-12-17T15:14:57-07:00

#### Coming From:

Unreleased b91572cb

#### Purpose:

Close the GJSpline unit by recreating the 4-byte link alignment padding before its .bss and restoring its 1.30 padding runs.

#### Outcome:

Made `Black/GJSpline.cpp` Matching by adding the unreferenced uninitialised `static int AlignmentPad;` before the existing statics. The compiled object's `.bss` was only 4-byte aligned (all its symbols are 4 bytes), while the target's previous unit ends 4 bytes before the 8-byte-aligned GJSpline .bss slot (for example 0x00D066C4 vs 0x00D066C8 in 1.20), causing the `_OneOverLogHalf` store to link to the wrong address. The uninitialised static reserves an unnamed 4-byte slot at offset 0 of the unit's .bss, moving `_OneOverLogHalf` to +4 and the other three symbols to +8/+12/+16 (20 bytes) so the linked addresses match. Added six BW1W130 padding_bytes rows for the unit's text gaps (0x005935D7, 0x005936B1, 0x005938B6, 0x005939E2, 0x00593CAA, 0x00593DA8). Final `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`. The same 4-byte gap before GJSpline's .bss exists in all five versions' symbol/split data, though full 1.00/1.10/Creature Isle executable builds remain unrun because their original executables are absent. Documented the padding technique in `docs/msvc6_data_order.md`, added COMP-010 and updated the routing index in `.ai/core-reference.md`; the core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 12's six sections, Status values and trailing `---`, and confirmed the log has 12 of 100 entries.

#### Next Steps:

Run full BW1W100, BW1W110 and BW1WCI builds when their remaining original files are available to confirm the GJSpline bss pad and padding rows in those versions, then continue with the next NonMatching unit.

#### Files Modified:

- config/BW1W130/padding.txt
- configure.py
- docs/msvc6_data_order.md
- src/Black/GJSpline.cpp

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 13 COMMIT Unreleased 2026-12-17T16:00:56-07:00

#### Coming From:

Unreleased 3a35e1d5

#### Purpose:

Close the CreatureScript unit by reproducing its extra unnamed 0.7f constant, shared COMDATs, 1.30 symbol typing and SafeDisc padding runs.

#### Outcome:

Made `Black/CreatureScript.cpp` Matching. Added `const float MoveToPosDistanceScale2 = 0.7f;` with an uncalled inline accessor `GetMoveToPosDistanceScale2` so the compiler emits the target's seventh `.rdata` constant (the unnamed slot at the end of the unit's constant block) without changing code; named that slot `_MoveToPosDistanceScale2` in the 1.10/1.20/1.30 symbol files and split 1.00's 12-byte `lbl_008103F0` into `_MoveToPosBaseDistance`, `_MoveToPosDistanceScale` and `_MoveToPosDistanceScale2`, and added the same seven constant symbols for Creature Isle's previously unnamed 0x008FF838..0x008FF854 range. Corrected 1.30's mis-typed `?ScriptTurnOnDesireAndMakeItMaximum@Creature@@QAEXW4CREATURE_DESIRES@@@Z` entry from a 4-byte object at 0x004F8CE0 to a 0x30-byte function and removed the duplicate `fn_004F8CE0` line. Added the 1.20 padding row at 0x004F660B (`e869b2f0ff`) and nine 1.30 padding chunks (0x004F8973 13B, 0x004F899B 5B, 0x004F8BD8 8B, 0x004F8CB1 15B, 0x004F8EE4 12B, 0x004F91B8 8B, 0x004F9299 7B, 0x004F9383 13B and 0x004F9493 13B). Applied `tools/mark-shared-comdats.py --version BW1W120 --unit CreatureScript --apply` (17 entries) and the same for BW1W130 (15 entries) to mark the compiled strings, RTTI and SubArgument vftable/function COMDATs. Final `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`. Documented the duplicate-constant finding in `docs/msvc6_data_order.md`, revised `.ai/core-reference.md` with COMP-011 and its routing entry, and the core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 13's six sections, Status values and trailing `---`, and confirmed the log has 13 of 100 entries.

#### Next Steps:

Run the 1.00, 1.10 and Creature Isle executable builds when their remaining original files are available to confirm the CreatureScript constant, symbol and padding updates, then continue with the next NonMatching unit.

#### Files Modified:

- config/BW1W100/symbols.txt
- config/BW1W110/symbols.txt
- config/BW1W120/padding.txt
- config/BW1W120/symbols.txt
- config/BW1W130/padding.txt
- config/BW1W130/symbols.txt
- config/BW1WCI/symbols.txt
- configure.py
- docs/msvc6_data_order.md
- src/Black/CreatureScript.cpp

#### Status:

- Build: PASS
- Deployment: N/A
- User Test: N/A

---

## 14 COMMIT Unreleased 2026-12-17T19:07:28-07:00

#### Coming From:

Unreleased c4b01b5e

#### Purpose:

Record an end-of-day handoff entry describing the current decompilation state, completed work, parked work and next steps for the next agent.

#### Outcome:

The local `main` branch is at `c4b01b5e` on `fork` (`https://github.com/aquasock/bw1-decomp.git`), 20 commits ahead of `origin/main` (`e1f35aff`) and 0 behind; the working tree is clean. This session closed six units to `Matching`: `Black/ScriptMisc.cpp`, `Black/VillagerCivic.cpp`, `Lionhead/LHLog/ver4.0/LogUtils.cpp`, `Black/villagernames.cpp`, `Black/GJSpline.cpp` and `Black/CreatureScript.cpp`, and repaired the `CreatureRoom::UpdateMouse` return type; supporting tools and docs were updated (`tools/reorder-object-sections.py` now accepts `--splits`/`--unit`, `tools/project.py` passes them, and `docs/msvc6_data_order.md`, `docs/msvc6_pch.md` and `docs/msvc7_lhlog_order.md` record the findings). The final verified builds are `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok`, both reporting `16 files OK`; the latest `BW1W120` report is 72.31% matched code, 43.44% matched data, 1212/3085 complete units. `tools/check-tables.py`, `tools/check-symbols-order.py`, `git diff --check` and `tools/review-lint.py HEAD` pass cleanly, `.ai/core.md` was not modified, and the log has 14 of 100 entries. The `camerahelp` thread was investigated and parked: BW1W120 links byte-identical when its unit is set to `Matching`, but BW1W130 `CameraHelp::DrawMouse` sits at 98.0% because the original 1.30 compiler tail-merges five `CH_CLICKTYPE` blocks (GLOVE_INTERACT/PICK_UP/THROW, BOTH, MIDDLE) and uses swapped `ebx`/`ebp` registers; numerous source-shape, case-order, declaration-order, optimization-flag and compiler-version probes did not close it, so `Black/camerahelp.cpp` remains `NonMatching`. Full BW1W100, BW1W110 and BW1WCI executable builds remain unavailable locally because their decrypted originals are missing, although the version symbol/split/padding changes for this session's units were applied to all five versions. The core-syntax audit re-read `.ai/core.md` and `.ai/core-syntax.md`, inspected the complete `.ai/` diff, confirmed `.ai/core.md` was unchanged, validated entry 14's six sections, Status values and trailing `---`, and confirmed the log has 14 of 100 entries.

#### Next Steps:

On the next session, check `git fetch origin` and rebase onto upstream if it has moved, then resume unit work on untouched near-complete candidates such as `LivingStates`, `EditorIconStrip`, `PSysFlying` or `GlobalGameList`; optionally revisit `camerahelp` 1.30 `DrawMouse` tail-merging, and run the 1.00/1.10/Creature Isle executable builds when their remaining original files become available.

#### Files Modified:

None.

#### Status:

- Build: N/A
- Deployment: N/A
- User Test: N/A

---
