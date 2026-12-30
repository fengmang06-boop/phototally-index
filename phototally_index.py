"""Build a filename-free PhotoTally index or compare two indexes. Python 3.10+."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sys

MEDIA = re.compile(r'\.(jpe?g|jfif|png|webp|gif|tiff?|bmp|avif|heic|heif|dng|cr[23]|nef|arw|rw2|orf|raf|pef|srw|mp4|m4v|3gp|mov|avi|mkv|webm|mpg|mpeg|mts|m2ts|wmv|vob|mpe|m4p|mpo)$',re.I)
FORMAT='PhotoTally/1'
LIMIT=64*1024*1024

def fail(error):
    raise error

def collect(root: Path):
    if not root.is_dir() or root.is_symlink():
        raise ValueError('Use a local folder of extracted media')
    found={}
    count=0
    for directory, folders, names in os.walk(root, onerror=fail,followlinks=False):
        base=Path(directory)
        folders[:]=[n for n in folders if not (base/n).is_symlink() and not getattr(base/n,'is_junction',lambda:False)()]
        for name in names:
            if not MEDIA.search(name):
                continue
            path=base/name
            if path.is_symlink() or not path.is_file():
                continue
            before=path.stat()
            if not before.st_size:
                raise ValueError('Zero-byte media detected. Check the source before scanning again.')
            h=hashlib.sha256()
            with path.open('rb') as file:
                for block in iter(lambda:file.read(1024*1024),b''):
                    h.update(block)
            after=path.stat()
            if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
                raise ValueError('A file changed. Retry with a stable source.')
            found[h.hexdigest()]=before.st_size
            count+=1
    if not found:
        raise ValueError('No supported media found')
    return found,count

def write_index(found,output):
    now=dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
    obj=dict(format=FORMAT,created=now,entries=sorted(found.items()))
    data=json.dumps(obj,separators=(',',':')).encode()
    if len(data)>LIMIT:
        raise ValueError('Index too large. Split the source into smaller folders.')
    with output.open('xb') as f:
        f.write(data)

def load(path):
    if path.stat().st_size>LIMIT:
        raise ValueError('Index exceeds 64 MiB')
    obj=json.loads(path.read_text(encoding='utf8'))
    if not isinstance(obj,dict) or obj.get('format')!=FORMAT or not isinstance(obj.get('entries'),list) or not obj['entries']:
        raise ValueError('Invalid index')
    hashes={}
    for row in obj['entries']:
        if not isinstance(row,list) or len(row)!=2:
            raise ValueError('Invalid record')
        h,n=row
        if not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h) or type(n)!=int or not 0<n<2**53 or h in hashes:
            raise ValueError('Invalid hash or size')
        hashes[h]=n
    return hashes

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    cmd=ap.add_subparsers(dest='action',required=True)
    scan=cmd.add_parser('scan')
    scan.add_argument('folder',type=Path)
    scan.add_argument('output',type=Path)
    diff=cmd.add_parser('compare')
    diff.add_argument('source',type=Path)
    diff.add_argument('backup',type=Path)
    a=ap.parse_args()
    if a.action=='scan':
        found,n=collect(a.folder)
        write_index(found,a.output)
        print(f'{n} media entries, {len(found)} distinct files.')
    else:
        source,backup=load(a.source),load(a.backup)
        missing=[n for h,n in source.items() if backup.get(h)!=n]
        print(f'{len(source)-len(missing)} matched, {len(missing)} unmatched, {sum(missing)} unmatched bytes.')

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError) as e:
        sys.exit(str(e))
