"""Compares the C functions that a .blood file declares with the headers of the system it runs on, and the
functions that macOS calls in our own code with their definitions. (Taken from clottr and Specimen, changed.)

  functions.py own FOLDER...                      our own functions, both sides
  functions.py list SYS.blood > functions.txt     what is declared, one function per line
  functions.py check functions.txt                on the Mac, with Apple's headers
  functions.py check functions.txt unix           anywhere, only the functions every Unix has

A letter stands for how a value travels: p an address, 1 2 4 8 a whole number of that many bytes, d and f
floating point, v nothing, and from A on a structure, one letter for every 8 bytes. A number where the
header wants an address is a fault, unless the .blood file says that it is one."""
import os, re, subprocess, sys, tempfile

# creat isn't among them: how large a mode is differs.
UNIX = 'calloc free getpid memcpy usleep kill alarm exit write dlopen dlsym'.split()
STRUCTS = {'Rect': 32, 'Point': 16, 'Moment': 24, 'ShortcutId': 8, 'Serial': 8, 'Ratio': 8}
KINDS = {'f64': 'd', 'f32': 'f', 'bool': '1', 'u8': '1', 'i16': '2', 'u16': '2', 'i32': '4', 'u32': '4', 'i64': '8', 'u64': '8', '': 'v'}

def split(text):
    parts, depth, last = [], 0, ''
    for i, c in enumerate(text):
        if c in '<([': depth += 1
        if c in '>)]' and text[i - 1] != '-': depth -= 1
        if c == ',' and depth == 0: parts.append(last); last = ''
        else: last += c
    return [p.strip() for p in parts + [last] if p.strip()]

def declared(name):
    for line in open(name):
        m = re.match(r'\s*fn \w+\((.*)$', line)
        if not m or ' = "' not in line: continue
        code, _, note = m[1].partition(' // ')
        depth, end = 1, 0
        while depth: depth += {'(': 1, ')': -1}.get(code[end], 0); end += 1
        symbol = re.search(r'= "(\w+)"', code[end:])[1]
        if symbol.startswith('aorta_'): continue
        addresses = note.removeprefix('address:').split() if note.startswith('address:') else []
        back = code[end:].split('=')[0].strip().removeprefix('->').strip()
        shape = 'p' if 'result' in addresses else KINDS.get(back) or (chr(65 + STRUCTS[back] // 8 - 1) if back in STRUCTS else 'p')
        for p in split(code[:end - 1]):
            how, kind = p.split(':', 1); kind = kind.strip(); words = how.split()
            if 'mut' in words or '@ptr' in words or words[-1] in addresses: shape += 'p'
            elif kind in STRUCTS: shape += chr(65 + STRUCTS[kind] // 8 - 1) if 'move' in words else 'p'
            else: shape += KINDS.get(kind, 'p')
        yield symbol, shape

APPLE = ''.join(f'#import <{h}>\n' for h in '''AppKit/AppKit.h Carbon/Carbon.h CoreGraphics/CoreGraphics.h CoreMedia/CoreMedia.h CoreText/CoreText.h
    CoreVideo/CoreVideo.h ImageIO/ImageIO.h IOSurface/IOSurface.h VideoToolbox/VideoToolbox.h sys/sysctl.h sys/stat.h signal.h fcntl.h malloc/malloc.h objc/runtime.h objc/message.h os/lock.h dispatch/dispatch.h pthread.h pthread/qos.h mach/mach_time.h ApplicationServices/ApplicationServices.h mach/mach.h ifaddrs.h IOKit/ps/IOPowerSources.h unistd.h'''.split())
EVERY = '#include <stdlib.h>\n#include <stdio.h>\n#include <string.h>\n#include <time.h>\n#include <unistd.h>\n#include <dlfcn.h>\n#include <sys/mman.h>\n#include <sys/stat.h>\n#include <signal.h>\n#include <fcntl.h>\n#include <poll.h>\n'
# The two that Apple's headers leave out, as its open source has them.
EXTRA = 'extern "C" void *objc_autoreleasePoolPush(void);\nextern "C" void objc_autoreleasePoolPop(void *);\n'
CODE = '''
template <class T> char kind() {
    if constexpr (__is_void(T)) return 'v';
    else if constexpr (__is_floating_point(T)) return sizeof(T) == 8 ? 'd' : 'f';
    else if constexpr (__is_integral(T) || __is_enum(T)) return '0' + sizeof(T);
    else if constexpr (__is_class(T) || __is_union(T)) return 'A' + (sizeof(T) + 7) / 8 - 1;
    else return 'p';
}
static int bad = 0;
static void compare(const char *name, const char *want, const char *got) {
    // A result nobody reads may be declared as nothing.
    if (!strcmp(want + 1, got + 1) && (want[0] == got[0] || want[0] == 'v')) return;
    printf("FAIL  %s is %s in the header, the app has %s\\n", name, got, want); bad++;
}
template <class R, class... A> void check(const char *name, const char *want, R (*)(A...)) { char got[] = {kind<R>(), kind<A>()..., 0}; compare(name, want, got); }
template <class R, class... A> void check(const char *name, const char *want, R (*)(A...) noexcept) { char got[] = {kind<R>(), kind<A>()..., 0}; compare(name, want, got); }
int main() {
'''

def compile_and_run(rows, unix):
    lead = EVERY + ('' if unix else APPLE + EXTRA) + CODE
    first = lead.count('\n') + 1
    with tempfile.TemporaryDirectory() as d:
        name = d + ('/f.cpp' if unix else '/f.mm')
        base = ['clang++', '-std=c++17', '-w', '-ferror-limit=0', '-DOS_OBJECT_USE_OBJC=0']
        def write(rows): open(name, 'w').write(lead + ''.join(f'    check("{s}", "{k}", &{s});\n' for s, k in rows) + '    return bad ? 1 : 0;\n}\n')
        write(rows)
        errors = subprocess.run(base + ['-fsyntax-only', name], capture_output=True, text=True).stderr
        gone = {int(n) - first for n in re.findall(r'f\.(?:mm|cpp):(\d+):\d+: error', errors)}
        left = [r for i, r in enumerate(rows) if i not in gone]
        for i in sorted(gone):
            if 0 <= i < len(rows): print(f'      {rows[i][0]} is not in the headers here, so it was not compared')
            else: print(errors[:2000]); return 1
        write(left)
        made = subprocess.run(base + [name, '-o', d + '/f'] + ([] if not unix else ['-ldl']) + (['-Wl,-undefined,dynamic_lookup'] if not unix else []), capture_output=True, text=True)
        if made.returncode: print(made.stderr[:3000]); return 1
        ran = subprocess.run([d + '/f'], capture_output=True, text=True)
        print(ran.stdout, end='')
        print(f'{len(left)} C functions compared with the headers, {ran.stdout.count("FAIL")} wrong')
        return ran.returncode

def own_shape(params, back):
    """What travels, one word for each value. A list is an address and a length, and an address fits in 8 bytes."""
    out = [KINDS.get(back.strip(), back.strip())]
    for p in split(params):
        how, _, kind = p.rpartition(': ') if re.match(r'(@ptr |mut |move )*\w+: ', p) else ('', '', p)
        words, kind = how.split(), kind.strip()
        changed = 'mut' in words or kind.startswith('mut ')
        kind = kind.removeprefix('mut ')
        if kind.startswith('['): out += ['8'] if '@ptr' in words else ['8', '8']
        elif changed or kind in ('Obj', 'Option<Obj>') or 'Ptr<' in kind: out.append('8')
        else: out.append(KINDS.get(kind, kind))
    return ['v' if out[0] in ('()', '') else '8' if out[0] == 'Obj' else out[0]] + out[1:]

def compare_own(folders):
    """Each function that macOS calls in our code: its declaration as an address against its definition."""
    text = [open(os.path.join(d, f)).read() for d in folders for f in sorted(os.listdir(d)) if f.endswith('.blood')]
    plain = lambda s: s.replace('mac.Obj', 'Obj')
    made, bad, seen = {}, 0, 0
    for t in text:
        for name, params, back in re.findall(r'@c_fn\("(\w+)"\)\npub fn \w+\((.*)\)\s*(?:->\s*(.*?))?\s*\{', t): made[name] = own_shape(plain(params), plain(back))
    for t in text:
        for name, params, back in re.findall(r'@c_symbol\("(aorta_\w+)"\).*CFn<fn\((.*)\) -> (.*)>\s*(?:\n|$)', t):
            shape = own_shape(plain(params), plain(back)); seen += 1
            if made.get(name) != shape: print(f'FAIL  {name} is {" ".join(made.get(name, ["nowhere"]))}, declared as {" ".join(shape)}'); bad += 1
    print(f'{seen} of our own functions that macOS calls compared with their declarations, {bad} wrong')
    return bad or not seen

if sys.argv[1] == 'own': sys.exit(1 if compare_own(sys.argv[2:]) else 0)
if sys.argv[1] == 'list':
    for symbol, shape in sorted(set(declared(sys.argv[2]))): print(symbol, shape)
else:
    unix = sys.argv[3:] == ['unix']
    rows = [tuple(l.split()) for l in open(sys.argv[2])]
    sys.exit(compile_and_run([r for r in rows if not unix or r[0] in UNIX], unix))
