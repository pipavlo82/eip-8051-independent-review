"""Read-only manifest check for the extracted folder. No technical replay."""
from pathlib import Path,PureWindowsPath
from hashlib import sha256
import re,sys
def check(x):
 if not x:raise SystemExit('integrity failure')
def safe(n):
 p=PureWindowsPath(n)
 return (n.isascii() and not p.drive and not p.root and not p.is_reserved() and '\\' not in n and ':' not in n
 and all(v not in ('','.','..') and v.rstrip('. ')==v and not PureWindowsPath(v).is_reserved() for v in n.split('/')))
def verify(root):
 lines=(root/'SHA256SUMS').read_text('ascii').splitlines()
 manifest={}
 for line in lines:
  digest,name=line.split('  ',1)
  check(safe(name) and re.fullmatch('[a-f0-9]{64}',digest) and name not in manifest)
  manifest[name]=digest
 actual={}
 for file in root.rglob('*'):
  if file.relative_to(root).parts[0]=='.git':continue
  check(not file.is_symlink())
  if file.is_file() and file!=root/'SHA256SUMS':
   actual[file.relative_to(root).as_posix()]=sha256(file.read_bytes()).hexdigest()
 check(manifest==actual and len(actual)==len(set(k.casefold() for k in actual)))
 return len(actual)
if __name__=='__main__':print('Integrity only. Verified payloads',verify(Path(__file__).resolve().parent))
