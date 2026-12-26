"""Checks everything an app asks of macOS: messages.py SYS.blood,MORE.blood messages.txt PARTS.o... [-- linked]
(taken from clottr and Specimen, changed to work for more than one app)

Reads who gets each message from the .blood files and writes the list that link.sh holds against the real
classes on the Mac. Fails if a message has no receiver, if the linked program sends one that isn't
listed, or if the code reaches a selector by counting from another one: Apple's linker sorts them, so
that ends at the wrong one. Every symbol the linked program leaves open has to be declared in
those files or named in tools/runtime-symbols.txt, which holds what Blood's runtime needs."""
import pathlib, re, sys
from macho import MachO

def split(text):
    """Parameters at the outer level."""
    parts, depth, last = [], 0, ''
    for i, c in enumerate(text):
        if c in '<([': depth += 1
        if c in '>)]' and text[i - 1] != '-': depth -= 1
        if c == ',' and depth == 0: parts.append(last); last = ''
        else: last += c
    return [p for p in parts + [last] if p.strip()]

KINDS = {'f64': 'd', 'f32': 'f', 'bool': 'B', 'i32': 'i', 'u32': 'i', 'i16': 's', 'u16': 's', 'Rect': 'R', 'Point': 'P', 'Moment': 'T', '': 'v'}
def kind(blood):
    return KINDS.get(blood.strip(), 'w')  # everything else is one word of 8 bytes

sys_files, list_file, *rest = sys.argv[1:]
sys_text = "\n".join(pathlib.Path(p).read_text() for p in sys_files.split(","))
linked = rest[rest.index('--') + 1] if '--' in rest else None
objects = rest[:rest.index('--')] if '--' in rest else rest
faults, listed, lines = [], set(), set()
for line in sys_text.split("\n"):
    m = re.search(r'@objc\("([^"]+)"\) fn (\w+)\((.*)$', line)
    if not m: continue
    selector, name, tail = m.groups()
    code, _, who = tail.partition(' // ')
    depth, end = 1, 0
    while depth:
        depth += {'(': 1, ')': -1}.get(code[end], 0); end += 1
    params = split(code[:end - 1])
    back = code[end:].strip().removeprefix('->').strip()
    listed.add(selector)
    if selector.count(':') != len(params) - 1: faults.append(f'{name}: {selector} takes {selector.count(":")} values, {len(params) - 1} are declared')
    if not re.fullmatch(r'([+-]\w+ ?)+', who.strip()): faults.append(f'{name}: nobody is named who gets {selector}')
    shape = kind(back) + ''.join(kind(p.split(':', 1)[1]) for p in params[1:])
    for one in who.split(): lines.add(f'{one[0]} {one[1:]} {selector} {shape}')
open(list_file, 'w').write('\n'.join(sorted(lines)) + '\n')

slots = 0
for o in objects:
    file = MachO(o)
    names = list(file.nm())
    here = {n for n, letter in names if letter == 's' and n.startswith('_OBJC_SELECTOR_REFERENCES_')}
    if any('MergedGlobals' in n for n, _ in names): faults.append(f'{o}: selectors are merged into one block')
    reached = set(file.offsets())
    if here - reached: faults.append(f'{o}: {len(here - reached)} of {len(here)} selectors are not reached by name')
    slots += len(here)
if linked:
    sent = set(MachO(linked).names())
    # The runtime and Blood's own package send these themselves.
    for s in sorted(sent - listed - {'UTF8String', 'description', 'isKindOfClass:', 'name', 'reason', 'respondsToSelector:'}): faults.append(f'{s} is sent but not listed')
if linked:
    text = sys_text
    known = {'_' + n for n in re.findall(r'\) (?:-> [^=\n]+ )?= "(\w+)"', text) + re.findall(r'@c_symbol\("(\w+)"\)', text)}
    known |= {'_OBJC_CLASS_$_' + n for n in re.findall(r'@objc_class\("(\w+)"\)', text)}
    known |= set(pathlib.Path(__file__).with_name('runtime-symbols.txt').read_text().split())
    open_ones = set(MachO(linked).missing())
    for s in sorted(open_ones - known): faults.append(f'{s} is neither declared nor known to be in macOS')
    for s in sorted(open_ones):
        if s.startswith('_aorta_') or s.startswith('_blood'): faults.append(f'{s} is our own and missing')
for f in faults: print('FAIL ', f)
print(f'{len(lines)} messages listed with their receivers, {slots} selectors in the code, all reached by name' if not faults else f'{len(faults)} faults')
sys.exit(1 if faults else 0)
