from corpus import *
import subprocess,sys,os,tempfile,shutil,importlib.metadata as md,platform
from dilithium_py.ml_dsa import ML_DSA_65,ML_DSA_87
from Crypto.Hash import keccak
from concurrent.futures import ThreadPoolExecutor
ossl=Path(os.environ.get('OPENSSL_BIN') or shutil.which('openssl') or 'C:/Program Files/Git/usr/bin/openssl.exe').resolve()
def fingerprint():
 versions={}
 for pkg in ['dilithium-py','pycryptodome']:
  d=md.distribution(pkg)
  versions[pkg]=dict(version=d.version,files={str(f).replace('\\','/'):hashb(d.locate_file(f).read_bytes()) for f in d.files if str(f).endswith(('.py','.pyd','.so')) and (pkg=='dilithium-py' or 'keccak' in str(f))})
 return dict(packages=versions,python=platform.python_version(),architecture=platform.machine(),openssl=subprocess.check_output([ossl,'version']).decode().strip(),binaries={x.name:hashb(x.read_bytes()) for x in [Path(sys.executable),ossl,*ossl.parent.glob('msys-crypto-*.dll')]})
def der(tag,x):return bytes([tag,130])+len(x).to_bytes(2,'big')+x
def openssl(args):
 a,m,sig,pk,ctx=args
 spki=der(48,bytes.fromhex('300b06096086480165030403')+bytes([18 if a==65 else 19])+der(3,b'\0'+pk))
 with tempfile.TemporaryDirectory() as d:
  for file,b in [('pub.der',spki),('msg',m),('sig',sig)]: (Path(d)/file).write_bytes(b)
  command=['pkeyutl','-verify','-pubin','-keyform','DER','-inkey','pub.der','-rawin','-in','msg','-sigfile','sig']
  if ctx:command+=['-pkeyopt','context-string:'+ctx.decode()]
  r=subprocess.run([ossl,*command],cwd=d,capture_output=True,timeout=20)
  out=r.stdout.decode().strip()
  err=r.stderr.decode().strip()
  req((r.returncode,out) in [(0,'Signature Verified Successfully'),(1,'Signature Verification Failure')],(r.returncode,out,err))
  return dict(rc=r.returncode,stdout=out,stderr=err,valid=r.returncode==0)
def k(x):return keccak.new(digest_bits=256,data=x).digest()
def run(out):
 cases,f=source()
 put(out/'dependencies.json',fingerprint())
 results={}; todo=[]; norm={}
 for id,a,b,n,ok,kind,d in cases:
  s,p,*_=P[a]
  row=results[id]=dict(wire_sha256=hashb(b),wire_bytes=len(b),kind=kind,expected=d.get('expected','1'),**{'metadata':d})
  if kind=='length':
   row.update(transport='INVALID_LENGTH',openssl='NOT_RUN',dilithium='NOT_RUN')
   continue
  m,sig,pk=b[:n],b[n:n+s],b[n+s:]
  req(len(pk)==p and len(sig)==s and (n==32)==(kind!='nist'))
  row.update(message=n,signature=len(sig),pk=len(pk),transport='FIXED' if n==32 else 'FIPS_ONLY')
  todo.append((id,ok,(a,m,sig,pk,b'')))
  if id.endswith('.neg.37'):
   results[id+'.ctx61']={'kind':'context_control','expected':'1'}
   todo.append((id+'.ctx61',True,(a,m,sig,pk,b'a')))
  if kind=='nist' and n==33:
   results[id+'.prefix32']={'kind':'prefix_control','expected':'0'}
   todo.append((id+'.prefix32',False,(a,m[:32],sig,pk,b'')))
  if id.endswith('.32.0'):
   results[id+'.ctx61']={'kind':'context_control','expected':'0'}
   todo.append((id+'.ctx61',False,(a,m,sig,pk,b'a')))
   for suffix,alt in [('sig_short',sig[:-1]),('sig_long',sig+b'\0')]:
    results[id+'.'+suffix]={'kind':'size_control','expected':'0'}
    todo.append((id+'.'+suffix,False,(a,m,alt,pk,b'')))
   alg=bytes([18 if a==65 else 19])
   for size in (0,1,31,32,33,64):
    raw=bytes(range(size))
    N=lambda x:x if len(x)==32 else k(x)
    norm[f'{a}.{size}']=dict(n=N(raw).hex(),again=N(N(raw)).hex(),gas=(14000 if a==65 else 24000)+(0 if size==32 else 30+6*((size+31)//32)),address=k(alg+pk)[12:].hex(),container_bytes=len(alg+sig+pk))
    req(N(raw)==N(N(raw)))
 with ThreadPoolExecutor(4) as tasks:
  jobs=[tasks.submit(openssl,params) for _,_,params in todo]
  for (id,ok,(a,m,sig,pk,ctx)),job in zip(todo,jobs):
   py=(ML_DSA_65 if a==65 else ML_DSA_87).verify(pk,m,sig,ctx)
   r=job.result()
   results[id].update(openssl=r,dilithium=py,ctx=ctx.hex(),message_sha256=hashb(m),sig_sha256=hashb(sig),pk_sha256=hashb(pk))
   req(py==r['valid']==ok,(id,py,r))
 put(out/'normalization.json',norm)
 put(out/'backend.json',results)
 print('Dual verify checks',len(todo),'length-only',sum(v[5]=='length' for v in cases),'all matched')
if __name__=='__main__':
 d=Path(sys.argv[1]);d.mkdir(exist_ok=True)
 run(d)
