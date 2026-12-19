#!/usr/bin/env python3
"""pe_look.py — static look at a PE file. Reads bytes only; never executes.

V: file bytes. G: header parse, section entropy, import/resource/cert
directories, string extraction (ASCII + UTF-16LE), marker scan.
TH: claims tiered — header facts FORCED-on-cut (this file, this hash);
intent/safety OPEN (static reading cannot decide behaviour).
"""
import hashlib, math, re, struct, sys
from collections import Counter

path = sys.argv[1]
data = open(path, "rb").read()
print(f"file: {path}")
print(f"size: {len(data)} bytes")
print(f"sha256: {hashlib.sha256(data).hexdigest()}")
print(f"md5: {hashlib.md5(data).hexdigest()}")
assert data[:2] == b"MZ", "not MZ"
pe_off = struct.unpack_from("<I", data, 0x3C)[0]
assert data[pe_off:pe_off+4] == b"PE\0\0", "no PE signature"
coff = pe_off + 4
machine, nsec, tstamp, symtab, nsym, optsz, chars = struct.unpack_from("<HHIIIHH", data, coff)
print(f"machine: {machine:#06x} (0x14c=x86)  sections: {nsec}  characteristics: {chars:#06x}")
import datetime
try:
    print(f"linker timestamp: {tstamp} = {datetime.datetime.fromtimestamp(tstamp, datetime.timezone.utc).isoformat()}")
except Exception:
    print(f"linker timestamp: {tstamp} (unconvertible)")
opt = coff + 20
magic = struct.unpack_from("<H", data, opt)[0]
print(f"optional header magic: {magic:#06x} ({'PE32' if magic==0x10b else 'PE32+' if magic==0x20b else '?'})")
entry = struct.unpack_from("<I", data, opt + 16)[0]
imagebase = struct.unpack_from("<I", data, opt + 28)[0] if magic == 0x10b else struct.unpack_from("<Q", data, opt + 24)[0]
subsys = struct.unpack_from("<H", data, opt + 68)[0]
print(f"entry RVA: {entry:#x}  image base: {imagebase:#x}  subsystem: {subsys} (2=GUI,3=console)")
dd_base = opt + (96 if magic == 0x10b else 112)
names = ["export","import","resource","exception","certificate","reloc","debug","arch","globalptr","tls","loadcfg","boundimp","iat","delayimp","clr","reserved"]
dirs = {}
for i, nm in enumerate(names):
    va, sz = struct.unpack_from("<II", data, dd_base + 8*i)
    dirs[nm] = (va, sz)
    if sz:
        print(f"  dir {nm}: VA/fileoff={va:#x} size={sz}")

def entropy(b):
    if not b: return 0.0
    c = Counter(b); n = len(b)
    return -sum((v/n)*math.log2(v/n) for v in c.values())

sec_off = opt + optsz
sections = []
print("sections:")
for i in range(nsec):
    off = sec_off + 40*i
    name = data[off:off+8].rstrip(b"\0").decode("latin1")
    vsize, vaddr, rawsz, rawptr = struct.unpack_from("<IIII", data, off+8)
    schars = struct.unpack_from("<I", data, off+36)[0]
    raw = data[rawptr:rawptr+rawsz]
    sections.append((name, vaddr, vsize, rawptr, rawsz))
    print(f"  {name:10s} VA={vaddr:#08x} vsize={vsize:8d} rawptr={rawptr:#08x} rawsz={rawsz:8d} entropy={entropy(raw):.2f} chars={schars:#010x}")

def rva2off(rva):
    for name, vaddr, vsize, rawptr, rawsz in sections:
        if vaddr <= rva < vaddr + max(vsize, rawsz):
            return rawptr + (rva - vaddr)
    return None

# imports
iva, isz = dirs["import"]
if iva:
    off = rva2off(iva)
    print("imports:")
    idx = 0
    while True:
        ilt, ts, fwd, name_rva, iat = struct.unpack_from("<IIIII", data, off + 20*idx)
        if name_rva == 0: break
        noff = rva2off(name_rva)
        dll = data[noff:data.index(b"\0", noff)].decode("latin1")
        funcs = []
        toff = rva2off(ilt or iat)
        j = 0
        while True:
            val = struct.unpack_from("<I", data, toff + 4*j)[0]
            if val == 0: break
            if val & 0x80000000:
                funcs.append(f"ord{val & 0xffff}")
            else:
                foff = rva2off(val)
                funcs.append(data[foff+2:data.index(b"\0", foff+2)].decode("latin1"))
            j += 1
            if j > 400: break
        print(f"  {dll}: {len(funcs)} funcs: {', '.join(funcs[:25])}{' ...' if len(funcs)>25 else ''}")
        idx += 1
        if idx > 60: break

# certificate / signature
cva, csz = dirs["certificate"]
print(f"certificate table: {'PRESENT size '+str(csz) if csz else 'ABSENT (unsigned)'}")

# overlay
last_end = max(rawptr + rawsz for _, _, _, rawptr, rawsz in sections)
overlay = len(data) - last_end
print(f"overlay beyond last section: {overlay} bytes")

# installer / packer markers
markers = {b"Nullsoft": "NSIS", b"NSIS": "NSIS", b"Inno Setup": "Inno Setup",
           b"inno": "inno?", b"UPX": "UPX", b"PK\x03\x04": "ZIP local header",
           b"7z\xbc\xaf\x27\x1c": "7z archive", b"MSCF": "CAB archive",
           b"Rar!": "RAR", b"PyInstaller": "PyInstaller", b"pyi-": "PyInstaller?",
           b"Electron": "Electron", b"node": "node?", b"Tauri": "Tauri",
           b".NET": ".NET?", b"mscoree": ".NET runtime import"}
print("markers:")
for m, label in markers.items():
    n = data.count(m)
    if n:
        print(f"  {label} ({m!r}): {n} occurrence(s), first at {data.index(m):#x}")

# strings
def strings(b, minlen=5, utf16=False):
    if utf16:
        pat = re.compile(rb"(?:[\x20-\x7e]\x00){%d,}" % minlen)
        return [m.group().decode("utf-16le") for m in pat.finditer(b)]
    pat = re.compile(rb"[\x20-\x7e]{%d,}" % minlen)
    return [m.group().decode("latin1") for m in pat.finditer(b)]

asc = strings(data)
uni = strings(data, utf16=True)
print(f"strings: {len(asc)} ASCII, {len(uni)} UTF-16")
all_s = asc + uni
urls = sorted(set(s for s in all_s if re.search(r"https?://|www\.|\.com\b|\.net\b|\.io\b|\.org\b", s)))
print(f"URL-ish strings ({len(urls)}):")
for u in urls[:40]:
    print(f"  {u[:160]}")
interesting = [s for s in all_s if re.search(r"Muse|Muse|port|setup|install|token|password|api[_-]?key|secret|credential|AppData|registry|HKEY|\\.exe|\\.dll|\\.json|\\.toml|\\.yaml|\\.md\b", s, re.I)]
print(f"interesting strings ({len(interesting)}):")
for s in interesting[:60]:
    print(f"  {s[:160]}")
ver = [s for s in uni if re.search(r"FileVersion|ProductName|CompanyName|FileDescription|LegalCopyright|OriginalFilename|ProductVersion", s)]
print(f"version-info keys found: {ver[:10]}")
# print strings near version keys
for k in ["FileVersion","ProductName","CompanyName","FileDescription","OriginalFilename"]:
    for i, s in enumerate(uni):
        if s == k and i + 1 < len(uni):
            print(f"  {k}: {uni[i+1]}")
            break
