#!/usr/bin/env python3
"""Reorder a compiled COFF object's .text and .rdata sections to the target order.

MSVC 7.0 (cl 13.00.9466) emits the functions of an optimized translation unit in an order that
can differ from the original link's local-function order, but the linker places each function's
COMDAT section by its position in the source object.  LHGenLog and LHVersion in LHLog's 1.20 and
1.30 builds need their .text sections (and their .rdata string/structure sections) in the address
order of config/<version>/<module>/symbols.txt for the linked DLL to match.

The transform only rearranges section headers: section data, relocations, and the symbol table
stay in place.  Symbol section indices (including COMDAT association records in aux symbols) are
remapped to the new indices.

    python tools/reorder-object-sections.py <symbols.txt> <in.o> <out.o>
"""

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
    """Map section index to the name of the section's own symbol."""
    names = {}
    for name, value, section, type, storage, _naux in symbols:
        if (
            section > 0
            and value == 0
            and name
            and not name.startswith(".")
            and type in (0, 0x20)
            and storage in (2, 3)
        ):
            names.setdefault(section, name)
    return names


def target_addresses(symbols_path):
    """Map target symbol name to its .text/.rdata address, ignoring symbols not in those kinds."""
    addresses = {}
    with open(symbols_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = SYMBOL_LINE.match(line)
            if match and f".{match.group(2)}" in SECTION_KINDS:
                addresses.setdefault(match.group(1), int(match.group(3), 16))
    return addresses


def reorder(symbols_path, in_path, out_path):
    data = bytearray(open(in_path, "rb").read())
    nsec, symtab, nsym, header_off, sections, symbols = parse_object(data)
    primary = primary_symbols(sections, symbols)
    addresses = target_addresses(symbols_path)

    order = {}
    for kind in SECTION_KINDS:
        slots = [sid for sid, name in sections if name == kind]
        ranked = []
        unranked = []
        for slot_pos, sid in enumerate(slots):
            name = primary.get(sid)
            if name in addresses:
                ranked.append((addresses[name], slot_pos, sid))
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
    if len(sys.argv) != 4:
        sys.exit(f"usage: {sys.argv[0]} <symbols.txt> <in.o> <out.o>")
    reorder(sys.argv[1], sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
