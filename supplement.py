from corpus import *
from trace import use_hint,A,pack,inspect
from backends import k
import json,hashlib,sys,collections
def git(t,b):return hashlib.sha1(t.encode()+b' '+str(len(b)).encode()+b'\0'+b).hexdigest()
def subtree(entries):
 levels={}
 for mode,path,sha in entries:
  d=levels
  *parts,name=path.split('/')
  for part in parts:d=d.setdefault(part,{})
  req(name not in d)
  d[name]=(mode,sha)
 def tree(d):
  buf=b''
  for name,x in sorted(d.items(),key=lambda item:(item[0]+('/' if isinstance(item[1],dict) else '')).encode()):
   mode,dig=('40000',tree(x)) if isinstance(x,dict) else x
   buf+=mode.encode()+b' '+name.encode()+b'\0'+bytes.fromhex(dig)
  return git('tree',buf)
 return tree(levels)
def provenance(out):
 def load(n):return json.loads((S.parent/n).read_bytes())
 pins=load('pins.json')
 body=(S/'head.commit').read_bytes()
 req(git('commit',body)==pins['head'] and body.startswith(('tree '+pins['head_meta']['tree']+'\nparent '+pins['base']+'\n').encode()))
 nodes=load('git-leaves.json')
 t={name:subtree(group) for name,group in nodes.items()}
 for name,v in t.items():req(v==pins[name+'_meta']['tree'])
 base,tip=[{p:[m,s] for m,p,s in nodes[name]} for name in ['base','head']]
 req({p:[base.get(p),tip.get(p)] for p in set(base)|set(tip) if base.get(p)!=tip.get(p)}==pins['delta'])
 for path,r in pins['files'].items():
  req(tip[path][1]==r['blob'])
  if (S/Path(path).name).is_file():
   b=(S/Path(path).name).read_bytes()
   req(hashb(b)==r['sha256'] and git('blob',b)==r['blob'])
 for v in load('history.json'):
  req(git('blob',(S/(v['commit'][:8]+'.md')).read_bytes())==v['blob'])
 patch=(S/'branch.patch').read_bytes()
 req(hashb(patch)==pins['patch']['sha256'])
 for block in patch.split(b'diff --git ')[1:]:
  name=block.split(b' b/')[0][2:].decode()
  adds=b''.join(l[1:] for l in block.split(b'@@\n')[-1].splitlines(keepends=True) if l.startswith(b'+') and not l.startswith(b'+++ b/'))
  old=(S/'base-README.md').read_bytes() if name in base else b''
  if old:req(git('blob',old)==base[name][1])
  req(old+adds==(S/Path(name).name).read_bytes())
 client=S.parent/'evm'
 src=(client/'credit.rs').read_bytes()
 req(hashb(src)==load('evm/upstream.json')['credit.rs']['sha256'])
 cut=src[src.index(b'/// Provisional EIP-8051 address'):src.index(b'/// EIP-8052 ')]
 put(out/'objects.json',dict(trees=t,changed=sorted(pins['delta']),embedded_creditcoin_fragment=hashb(cut),embedded_bytes=len(cut)))
def run(out):
 provenance(out)
 trace=json.loads((out/'traces.json').read_bytes())
 evm=json.loads((out/'evm.json').read_bytes())
 cases,f=source()
 cross=[];gas={};witness={}
 for a,(s,p,c,l,k0,w,bound,tau) in P.items():
  prefix=str(a)+'.'
  group=[v for id,v in trace.items() if id.startswith(prefix+'32.')]
  counts={k:[min(d[k] for d in group),max(d[k] for d in group)] for k in ['ball_bytes','norm','a_rejects','a_permutations','max_poly_rejects','other_permutations']}
  gas[a]=dict(measured_work_ranges=counts,NTT=l+1+k0,inverse=k0,products=k0*(l+1),nominal_A=5*k0*l,nominal_other=p//136+1+1+1+(64+128*k0)//136+1)
  b=f[a][0];m,sig,pk=b[:32],b[32:-p],b[-p:]
  alg=18 if a==65 else 19
  wrong=bytes([37-alg])+sig+pk
  req(len(wrong)==1+s+p and wrong[0]!=alg)
  witness[a]=dict(tag=alg,wrong_tag=wrong[0],container=hashb(wrong),size=len(wrong),raw32=hashb(b),normalization_1byte=k(b'\x00').hex(),alias_sizes=[1,32],raw33_id=prefix+'nist.0',prefix32_verified=False)
  for op in ('CALL','STATICCALL'):
   subset=[v for v in evm if v['op']==op and v['id'].startswith(prefix)]
   for name,level,wire,n,ok,kind,meta in cases:
    if level!=a or kind=='nist':continue
    v,=[v for v in subset if v['id']==name]
    req(v['input_sha256']==hashb(wire) and v['accepted']==ok)
    if kind!='length':req(v['result']==('ONE' if trace[name]['accepted'] else 'ZERO'))
   for label in ['neg.15','synthetic.zero','32.0','neg.7','missing']:
    v,=[v for v in subset if v['id']==prefix+label]
    cross.append({k:v[k] for k in ['id','op','address','forward','success','returndatasize','slot','delta','total_gas','result','accepted']})
   gap={x['id']:x['delta'] for x in subset}
   req(gap[prefix+'neg.15']-gap[prefix+'synthetic.zero']==40000-(17000 if a==65 else 27000))
 req(use_hint(2*A,False)==2 and use_hint(A+1,True)==2 and pack([2,0],4)==b'\x02')
 put(out/'witnesses.json',dict(algorithm40=dict(r=A+1,h=1,output=use_hint(A+1,True),packed_pair_2_0=pack([2,0],4).hex()),wrapper=witness,evm=cross))
 put(out/'work.json',gas)
 print('Git trees, patch, FIPS UseHint, EVM tuples, cross-layer equality matched')
if __name__=='__main__':run(Path(sys.argv[1]))
