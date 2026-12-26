"""Reads the few things tools/messages.py needs from 64-bit Mach-O files, without LLVM's own tools.

  macho.py nm FILE            every symbol: U for one that is missing, s for a local one, S for one of ours
  macho.py missing FILE       only the names that are missing
  macho.py offsets FILE       the symbols that code reaches by their offset in a page (ARM64_RELOC_PAGEOFF12)
  macho.py names FILE         the names of Objective-C messages the program sends"""
import struct, sys

PAGEOFF12 = 4

class MachO:
    def __init__(self, path):
        d = self.d = open(path, 'rb').read()
        magic, cpu, _, _, count = struct.unpack_from('<5I', d)
        if magic != 0xFEEDFACF or cpu != 0x0100000C: raise ValueError(f'{path} is no 64-bit Mach-O file for arm64')
        self.sections, self.symbols = [], []
        at = 32
        for _ in range(count):
            kind, size = struct.unpack_from('<2I', d, at)
            if kind == 0x19:  # LC_SEGMENT_64
                for i in range(struct.unpack_from('<I', d, at + 64)[0]):
                    s = at + 72 + 80 * i
                    name, segment = (d[s + k:s + k + 16].split(b'\0')[0].decode() for k in (0, 16))
                    _, length, start, _, relocations, n = struct.unpack_from('<2Q4I', d, s + 32)
                    self.sections.append((segment, name, start, length, relocations, n))
            if kind == 2:  # LC_SYMTAB
                symbols, n, strings, _ = struct.unpack_from('<4I', d, at + 8)
                for i in range(n):
                    name, how, section, _, value = struct.unpack_from('<IBBHQ', d, symbols + 16 * i)
                    end = d.index(b'\0', strings + name)
                    self.symbols.append((d[strings + name:end].decode(), how, section, value))
            at += size

    def nm(self):
        """Name and letter. Notes for a debugger are left out."""
        for name, how, _, _ in self.symbols:
            if how & 0xE0: continue
            yield name, 'U' if how & 0x0E == 0 else 'S' if how & 1 else 's'

    def missing(self): return [n for n, letter in self.nm() if letter == 'U']

    def offsets(self):
        for _, _, _, _, at, n in self.sections:
            for i in range(n):
                word = struct.unpack_from('<iI', self.d, at + 8 * i)[1]
                if word >> 28 == PAGEOFF12 and word >> 27 & 1: yield self.symbols[word & 0xFFFFFF][0]

    def names(self):
        for segment, name, start, length, _, _ in self.sections:
            if (segment, name) == ('__TEXT', '__objc_methname'):
                yield from (t.decode() for t in self.d[start:start + length].split(b'\0') if t)

if __name__ == '__main__':
    m = MachO(sys.argv[2])
    if sys.argv[1] == 'nm': [print(l, n) for n, l in m.nm()]
    else: [print(n) for n in getattr(m, sys.argv[1])()]
