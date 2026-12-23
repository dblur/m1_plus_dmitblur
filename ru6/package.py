"""Offline builder for one specific Shanling M1 Plus V2.3 package. No device access."""
import hashlib
import io
import subprocess
import tarfile
import zipfile

STOCK = "eddbec78d1994e64973461fe46ebcfad5022a448bde529fd0cbadbf6e183aef4"
INFO = "firmware_v20.info"
KERNEL = "recovery-update/xImage"
ROOT = "recovery-update/rootfs.squashfs"
SEP = b"\n#\n# START OF DATA - DO NOT MODIFY\n#\n"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def md5(data):
    return hashlib.md5(data, usedforsecurity=False).hexdigest().encode()


def read_stock(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            entries = [i for i in z.infolist() if i.filename.split('/')[-1] == 'update.bin']
            check(len(entries) == 1 and entries[0].file_size == 61317120, "Unexpected ZIP")
            b = z.read(entries[0])
    else:
        b = path.read_bytes()
    check(sha(b) == STOCK, 'Only the original M1 Plus V2.3 image is supported')
    return b


RAW = 'release/assets/default/raw/'
def inspect(blob, tag=b'V2.3'):
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:") as t:
        check(t.getnames() == [INFO, 'recovery-update', KERNEL, ROOT], 'Unexpected members')
        data = {k: t.extractfile(k).read() for k in (INFO, KERNEL, ROOT)}
        expected = b'Shanling M1 Plus\n'+tag+b'\n'
        for k in (KERNEL, ROOT):
            expected += md5(data[k]) + b'  ' + k.encode() + b'\n'
        check(data[INFO] == expected, 'Invalid model/version/checksums')
        return data, {k: t.getmember(k).offset_data for k in data}


def modify(pseudo, replacements):
    head, data = pseudo.split(SEP, 1)
    lines = head.splitlines()
    pos = 0
    saved = {}
    out = bytearray()
    for i, line in enumerate(lines):
        f = line.split()
        if f[1] != b'R':
            continue
        check(len(f)==9 and int(f[7])==pos,'Unexpected pseudo-file layout')
        name = f[0].decode()
        f[7]=str(len(out)).encode()
        end=pos+int(f[6])
        chunk=data[pos:end]
        if name in replacements:
            saved[name]=chunk
            chunk=replacements[name]
            f[6]=str(len(chunk)).encode()
        out.extend(chunk)
        pos=end
        lines[i]=b' '.join(f)
    check(pos==len(data) and saved.keys()==replacements.keys(),'Incomplete filesystem')
    return b'\n'.join(lines)+SEP+out,saved


def write_package(stock, src, offs, root, tag):
    # Preserve original TAR boundaries. The new info entry fits in the same 512-byte block.
    info=src[INFO].replace(md5(src[ROOT]),md5(root)).replace(b'\nV2.3\n',b'\n'+tag+b'\n')
    check(len(info)<512 and offs[INFO]==512,'TAR layout')
    blob=bytearray(stock)
    blob[offs[ROOT]:offs[ROOT]+len(root)]=root
    blob[512:1024]=info.ljust(512,b'\0')
    blob[124:136]=('%011o'%len(info)).encode()+b'\0'
    blob[148:156]=b' '*8
    blob[148:156]=('%06o'%sum(blob[:512])).encode()+b'\0 '
    return blob


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
