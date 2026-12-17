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
`symbols.txt`, `splits.txt` and unit name, so target addresses are restricted to that
unit's `.text`/`.rdata` ranges and repeated local symbol names such as `_CellSize` are
disambiguated. The tool ranks a section by its first real symbol's target address
minus the symbol's section offset (needed for vftable sections whose symbol sits at +4
behind the locator slot). It moves only section headers; section data, relocations and
symbols stay put, and section indices in symbols and COMDAT association records are
remapped. `Black/villagernames.cpp` uses the same option so its `??_7VillagerName@@6B@`
vftable COMDAT precedes the unit's plain `.rdata` `_CellSize` in the linked image.

Two details matter:

- The target `.text$x` pad symbols (`pad_00_10014065_text`, `pad_00_10014085_text`,
  `pad_00_100140A8_text`) are the linker's 0xCC fill between separately aligned
  compiled `.text$x` COMDAT sections, not bytes the compiler emitted in a source
  function. No pad source is needed.
- `LHLogMacros.h` defines a static `LHLogDebugBreak`. Every unit that uses a log macro
  emits a COMDAT copy; link.exe's `/OPT:ICF` folded all copies onto one image copy
  (LogUtils' function at `0x10008D00` in 1.20/1.30). `configure.py` lists
  `?LHLogDebugBreak@@YAXXZ` in `config.icf_static_folds["LHLog"]` so the fold step
  removes the duplicates before the reorder.

With both changes, `LHGenLog` and `LHVersion` are `Matching` in `configure.py`, and
`ninja build/BW1W120/ok` and `ninja build/BW1W130/ok` both report `16 files OK`
(LHLog.dll SHA-1 `3c42f20350da2c54eb1ba0a61829b94d9883669a` for 1.20).

The 1.00/1.10/Creature Isle builds use VC6 SP4 and resolve the same statics to the
DebugBreak import thunk; their `symbols.txt` files now name that copy `?LHLogDebugBreak@@YAXXZ`
as a function and fold the per-unit copies onto it too. `BW1W100` needed `fn_`/`lbl_`
initializer and filter-helper names filled in, and Creature Isle's LHLog config synced to
1.10's (the DLL is 1.10's, hash `34419383df8eafc4c4a755cb84da38e64b598f80`) and built with
MSVC/6.4; with those fixes `ninja` reproduces the original `LHLogR.dll` hashes for 1.00,
1.10 and Creature Isle as well.

## LogUtils

After LHGenLog and LHVersion, `LogUtils.cpp` was the last NonMatching LHLog unit. Its
`RegistryRetrieveVal` differed only in register allocation: MSVC 7.0 kept `bufferSize` in
`ebx` across the loop, saved `ebx` at function entry and swapped the `bufferSize`/`index`
stack slots. Declaring `bufferSize` as `volatile unsigned long` reproduces the 1.20/1.30
object's code exactly (the loop reloads it from its stack slot and `ebx` is saved after the
early return), but MSVC 6.4 builds for 1.00/1.10/Creature Isle still differed by 23 bytes in
two instruction-schedule swaps: the initial volatile store issued before the assertion `cmp`
rather than after it, and the `bufferSize` reload after `delete[] largeBuffer` issued after
the `add esp,4` cleanup rather than before it.

Keeping the variable's storage non-volatile and reading it through a volatile reference
reproduces both compilers' objects byte-for-byte:

```cpp
unsigned long bufferSizeStorage = *val_size;
volatile unsigned long& bufferSize = bufferSizeStorage;
```

with the two `dataSize = bufferSize` statements reading `bufferSizeStorage`. The 1.00 and
1.10 `RegistryRetrieveVal` target bytes are identical, and Creature Isle ships 1.10's DLL.
With `LogUtils` set to `Matching`, `ninja build/BW1W120/ok` and `ninja build/BW1W130/ok`
both report `16 files OK`; the MSVC 6.4 compile of `RegistryRetrieveVal` matches the original
1.00 and 1.10 DLL function bytes exactly.
