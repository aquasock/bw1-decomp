#!/usr/bin/env python3
"""Reorder a compiled COFF object's .text and .rdata sections to the target order.

MSVC 7.0 (cl 13.00.9466) emits the functions of an optimized translation unit in an order that
can differ from the original link's local-function order, but the linker places each function's
COMDAT section by its position in the source object.  LHGenLog and LHVersion in LHLog's 1.20 and
1.30 builds need their .text sections (and their .rdata string/structure sections) in the address
order of config/<version>/<module>/symbols.txt for the linked DLL to match.

The transform only rearranges section headers: section data, relocations, and the symbol table
stay in place.  Symbol section indices (including COMDAT association records in aux symbols) are
remapped to the new indices. With --splits and --unit, target addresses are restricted to that
unit's .text and .rdata ranges, which disambiguates local symbol names shared by many units.

    python tools/reorder-object-sections.py <symbols.txt> <in.o> <out.o>
    python tools/reorder-object-sections.py <symbols.txt> <in.o> <out.o> --splits <splits.txt> --unit <unit>
"""

import argparse
import re
import struct
import sys

SECTION_HEADER_SIZE = 40
# Section symbols (storage class STATIC) whose aux record holds an association section index.
STORAGE_STATIC = 3
SECTION_KINDS = (".text", ".rdata")

SYMBOL_LINE = re.compile(r"^(\S+) = \.(\w+):0x([0-9A-Fa-f]+);")


def parse_object(data):
    nsec = struct.unpack_from("<H", data, 2)[0]
    symtab = struct.unpack_from("<I", data, 8)[0]
    nsym = struct.unpack_from("<I", data, 12)[0]
    opt_size = struct.unpack_from("<H", data, 16)[0]
    header_off = 20 + opt_size
    strtab = symtab + nsym * 18

    def name_at(off):
        raw = data[off:off + 8]
        if raw[:4] == b"\0\0\0\0":
            str_off = struct.unpack_from("<I", raw, 4)[0]
            end = data.index(b"\0", strtab + str_off)
            return data[strtab + str_off:end].decode(errors="replace")
        return raw.rstrip(b"\0").decode(errors="replace")

    sections = []
    for i in range(nsec):
        off = header_off + i * SECTION_HEADER_SIZE
        sections.append((i + 1, name_at(off)))

    symbols = []
    for i in range(nsym):
        off = symtab + i * 18
        raw = data[off:off + 8]
        name = name_at(off) if raw != b"\0" * 8 else ""
        value, section, type, storage, naux = struct.unpack_from("<IhHBB", data, off + 8)
        symbols.append((name, value, section, type, storage, naux))

    return nsec, symtab, nsym, header_off, sections, symbols


def primary_symbols(sections, symbols):
    """Map section index to the first real symbol in it and its value."""
    names = {}
    for name, value, section, type, storage, _naux in symbols:
        if (
            section > 0
            and name
            and not name.startswith(".")
            and type in (0, 0x20)
            and storage in (2, 3)
        ):
            current = names.get(section)
            if current is None or value < current[1]:
                names[section] = (name, value)
    return names


def unit_ranges(splits_path, unit):
    """Return the .text/.rdata address ranges of one unit in splits.txt."""
    ranges = {}
    current = None
    with open(splits_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line and not line[0].isspace() and line.rstrip().endswith(":"):
                current = line.rstrip()[:-1]
                continue
            match = re.match(r"\s+\.(\w+)\s+start:(0x[0-9A-Fa-f]+) end:(0x[0-9A-Fa-f]+)", line)
            if match and current == unit:
                ranges[match.group(1)] = (int(match.group(2), 16), int(match.group(3), 16))
    return ranges


def target_addresses(symbols_path, ranges=None):
    """Map target symbol name to its .text/.rdata addresses, ignoring symbols not in those kinds."""
    addresses = {}
    with open(symbols_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = SYMBOL_LINE.match(line)
            if not match or f".{match.group(2)}" not in SECTION_KINDS:
                continue
            kind, address = match.group(2), int(match.group(3), 16)
            if ranges is not None:
                bounds = ranges.get(kind)
                if bounds is None or not (bounds[0] <= address < bounds[1]):
                    continue
            addresses.setdefault(match.group(1), set()).add(address)
    return {name: sorted(values) for name, values in addresses.items()}


def reorder(symbols_path, in_path, out_path, splits_path=None, unit=None):
    data = bytearray(open(in_path, "rb").read())
    nsec, symtab, nsym, header_off, sections, symbols = parse_object(data)
    primary = primary_symbols(sections, symbols)
    ranges = unit_ranges(splits_path, unit) if splits_path and unit else None
    addresses = target_addresses(symbols_path, ranges)

    order = {}
    for kind in SECTION_KINDS:
        slots = [sid for sid, name in sections if name == kind]
        # Local symbols such as _CellSize recur in many units; anchor this object's
        # duplicate names to the unique symbols of the same section kind.
        unique_addresses = []
        for sid in slots:
            symbol = primary.get(sid)
            if symbol is not None:
                values = addresses.get(symbol[0])
                if values is not None and len(values) == 1:
                    unique_addresses.append(values[0] - symbol[1])
        anchor = sorted(unique_addresses)[len(unique_addresses) // 2] if unique_addresses else None
        ranked = []
        unranked = []
        for slot_pos, sid in enumerate(slots):
            symbol = primary.get(sid)
            values = addresses.get(symbol[0]) if symbol is not None else None
            if values:
                if len(values) == 1 or anchor is None:
                    address = values[0]
                else:
                    address = min(values, key=lambda value: abs(value - anchor))
                ranked.append((address - symbol[1], slot_pos, sid))
            else:
                unranked.append(sid)
        ranked.sort(key=lambda item: (item[0], item[1]))
        order[kind] = [sid for _, _, sid in ranked] + unranked

    headers = [
        bytes(data[header_off + i * SECTION_HEADER_SIZE:header_off + (i + 1) * SECTION_HEADER_SIZE])
        for i in range(nsec)
    ]
    new_headers = []
    old_to_new = {}
    next_slot = {kind: iter(order[kind]) for kind in SECTION_KINDS}
    for old_index in range(1, nsec + 1):
        kind = sections[old_index - 1][1]
        if kind in next_slot:
            source_index = next(next_slot[kind])
            new_headers.append(headers[source_index - 1])
            old_to_new[source_index] = old_index
        else:
            new_headers.append(headers[old_index - 1])
            old_to_new[old_index] = old_index

    if sorted(old_to_new) != list(range(1, nsec + 1)) or sorted(old_to_new.values()) != list(range(1, nsec + 1)):
        raise SystemExit("section permutation is incomplete")

    # Remap section indices in the symbol table and in COMDAT association aux records.
    i = 0
    while i < nsym:
        off = symtab + i * 18
        _value, section, _type, storage, naux = struct.unpack_from("<IhHBB", data, off + 8)
        if section > 0:
            struct.pack_into("<h", data, off + 12, old_to_new.get(section, section))
        for aux in range(naux):
            aux_off = off + 18 + aux * 18
            if storage == STORAGE_STATIC and data[aux_off + 14] == 5:  # IMAGE_AUX_SYMBOL_TYPE_SECTION_DEFINITION
                assoc = struct.unpack_from("<h", data, aux_off + 12)[0]
                if assoc > 0:
                    struct.pack_into("<h", data, aux_off + 12, old_to_new.get(assoc, assoc))
        i += 1 + naux

    for i, header in enumerate(new_headers):
        data[header_off + i * SECTION_HEADER_SIZE:header_off + (i + 1) * SECTION_HEADER_SIZE] = header

    open(out_path, "wb").write(data)
    print(f"reordered {in_path} -> {out_path} (.text {len(order['.text'])}, .rdata {len(order['.rdata'])})")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("symbols")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--splits", help="splits.txt restricting target addresses to one unit")
    parser.add_argument("--unit", help="unit name in splits.txt")
    args = parser.parse_args()
    reorder(args.symbols, args.input, args.output, args.splits, args.unit)


if __name__ == "__main__":
    main()
