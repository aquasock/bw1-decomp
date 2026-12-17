# MSVC 7.0 LHGenLog/LHVersion object order (LHLog 1.20/1.30)

`LHGenLog.cpp` and `LHVersion.cpp` in Black & White 1.20/1.30 are built by MSVC 7.0
(`cl 13.00.9466`). With the LHLog paths precompiled, their compiled code and data are
byte-identical to the target functions, but the object's section order is not the
target's: `cl` emits the optimized functions in a different order (LHGenLog has one
seven-function call-graph SCC, `CreateLogTextT`, `RawLogT`, `LogWin32ErrorT`,
`LogWin32ErrorS`, `GetFileName`, `SetLocalError`, `VCreateLogText`, and changes the
order relative to `config/BW1W120/LHLog/symbols.txt`).

The linker places each function's COMDAT section by its position in the source
object, so the target DLL is reproduced by sorting the compiled object's `.text` and
`.rdata` section headers to the target symbol address order. This is what the
`reorder_sections=True` option on those two units does: after `dtk coff fold` runs,
`tools/project.py` invokes `tools/reorder-object-sections.py` with the module's
`symbols.txt`. The tool moves only section headers; section data, relocations and
symbols stay put, and section indices in symbols and COMDAT association records are
remapped.

Two details matter:

- The target `.text$x` pad symbols (`pad_00_10014065_text`, `pad_00_10014085_text`,
  `pad_00_100140A8_text`) are the linker's 0xCC fill between separately aligned
  compiled `.text$x` COMDAT sections, not bytes the compiler emitted in a source
  function. No pad source is needed.
- `LHLogMacros.h` defines a static `LHLogDebugBreak`. MSVC 7.0 emits a COMDAT copy
  in LHVersion (a 16-byte section); the original link folded it onto LogUtils' copy
  at `0x10008D00`. `configure.py` lists `?LHLogDebugBreak@@YAXXZ` in
  `config.icf_static_folds["LHLog"]` for 1.20/1.30 so the fold step removes that
  duplicate before the reorder. The 1.00/1.10 symbols name `LHLogDebugBreak` as an
  alias label instead, so that fold is not applied to them.

With both changes, `LHGenLog` and `LHVersion` are `Matching` in `configure.py`, and
`ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`
(LHLog.dll SHA-1 `3c42f20350da2c54eb1ba0a61829b94d9883669a` for 1.20).
The 1.00/1.10/Creature Isle builds were not testable here because their original
DLLs are not in `orig/`.

## LogUtils

After LHGenLog and LHVersion, `LogUtils.cpp` was the last NonMatching LHLog unit. Its
`RegistryRetrieveVal` differed only in register allocation: MSVC 7.0 kept `bufferSize` in
`ebx` across the loop, saved `ebx` at function entry and swapped the `bufferSize`/`index`
stack slots. Declaring `bufferSize` as `volatile unsigned long` reproduces the target
object's code exactly (the loop reloads it from its stack slot and `ebx` is saved after the
early return), so `LogUtils` is now `Matching` in both BW1W120 and BW1W130.
