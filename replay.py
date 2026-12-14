"""Offline verification, mutation testing and an in-memory EVM run. Run with -B."""
from corpus import *
from pathlib import Path
import os,sys,subprocess,tempfile,platform
import backends,calls,trace,mutate,supplement
from concurrent.futures import ThreadPoolExecutor
root=S.parent
def main():
 ref=root/'results'
 if len(sys.argv)!=2:raise SystemExit('usage: python -B replay.py NEW_OUTPUT_DIRECTORY')
 out=Path(sys.argv[1]).resolve()
 req(out!=ref and not out.is_relative_to(root),'use a new sibling directory')
 out.mkdir(parents=True,exist_ok=False)
 with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
  a=pool.submit(backends.run,out)
  b=pool.submit(trace.run,out)
  rust=['cargo','build','-j','4','--locked','--offline','--target-dir',tmp,'--manifest-path','evm/Cargo.toml']
  build=subprocess.run(rust,cwd=root,capture_output=True)
  logs=(build.stdout+build.stderr).decode('utf8','replace').replace(str(root),'<KIT>').replace(str(tmp),'<BUILD>').replace('\r\n','\n')
  (out/'build.log').write_text(logs,encoding='utf8',newline='\n')
  req(build.returncode==0,logs[-800:])
  binary=Path(tmp)/'debug'/('eip8051-local.exe' if os.name=='nt' else 'eip8051-local')
  put(out/'build.json',dict(binary_sha256=hashb(binary.read_bytes()),rustc=subprocess.check_output(['rustc','-Vv']).decode().splitlines(),cargo=subprocess.check_output(['cargo','--version']).decode().strip(),lock_sha256=hashb((root/'evm/Cargo.lock').read_bytes())))
  c=pool.submit(calls.run,out,str(binary))
  a.result();b.result();c.result()
 mutate.run(out)
 supplement.run(out)
 required={'objects.json','normalization.json','backend.json','traces.json','coverage.json','additional.json','units.json','mutations.json','evm.json','witnesses.json','work.json'}
 req(all((out/name).is_file() for name in required))
 if ref.exists():
  for name in sorted(required):
   l=json.loads((ref/name).read_bytes());r=json.loads((out/name).read_bytes())
   if name=='backend.json':
    for data in (l,r):
     for entry in data.values():
      if isinstance(entry['openssl'],dict):
       entry['openssl'].pop('stderr')
   req(l==r,('evidence changed',name))
  print('MATCH for',len(required),'technical products. Raw diagnostic stderr and build provenance retained separately.')
 print('PASS_SCOPED')
if __name__=='__main__':main()
