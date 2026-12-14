"""Finite FIPS 204 verification trace, independent of the external verifier libraries."""
from corpus import *
from hashlib import shake_128,shake_256
from functools import lru_cache
import sys
Q=8380417
G=1<<19
A=(Q-1)//16
zetas=[pow(1753,int(f'{j:08b}'[::-1],2),Q) for j in range(256)]
def transform(poly,inverse=False):
 v=list(poly)
 i=256 if inverse else 0
 for bit in (range(8) if inverse else range(7,-1,-1)):
  h=1<<bit
  for start in range(0,256,h*2):
   i+=-1 if inverse else 1
   w=zetas[i]
   for j in range(start,start+h):
    x,y=v[j],v[j+h]
    if inverse:v[j],v[j+h]=(x+y)%Q,((y-x)*w)%Q
    else:v[j],v[j+h]=(x+y*w)%Q,(x-y*w)%Q
 return [x*pow256%Q for x in v] if inverse else v
pow256=pow(256,-1,Q)
def unpack(blob,width):
 x=int.from_bytes(blob,'little')
 return [(x>>i)&((1<<width)-1) for i in range(0,8*len(blob),width)]
def pack(v,width):
 return sum(x<<(width*i) for i,x in enumerate(v)).to_bytes(len(v)*width//8,'little')
def blocks(seq):return [seq[i:i+256] for i in range(0,len(seq),256)]
@lru_cache(150)
def sample(seed):
 sh=shake_128(seed)
 x=sh.digest(840)
 vals=[];i=0
 while len(vals)<256:
  if i+3>len(x):x=sh.digest(len(x)+168)
  t=int.from_bytes(x[i:i+3],'little')&0x7fffff
  if t<Q:vals.append(t)
  i+=3
 return vals,i//3-256,(i+167)//168
def challenge(seed,tau):
 sh=shake_256(seed)
 s=sh.digest(136)
 bits=int.from_bytes(s[:8],'little')
 c=[0]*256
 k=8
 for i in range(256-tau,256):
  while True:
   if k==len(s):s=sh.digest(k+136)
   j=s[k];k+=1
   if j<=i:break
  c[i]=c[j];c[j]=1-2*(bits&1);bits>>=1
 return transform(c),k
def hint(bits,w):
 counts=bits[w:];indices=bits[:w]
 errors=[];sets=[];prev=0
 for i,end in enumerate(counts):
  if end>w:errors.append('capacity')
  if end<prev:errors.append('decrease')
  if errors and set(errors)&{'capacity','decrease'}:prev=end;continue
  part=indices[prev:end]
  if any(a==b for a,b in zip(part,part[1:])):errors.append('duplicate')
  if any(a>b for a,b in zip(part,part[1:])):errors.append('order')
  sets.append(set(part))
  prev=end
 if any(indices[prev:]):errors.append('padding')
 if not errors:
  req(b''.join(bytes(sorted(x)) for x in sets).ljust(w,b'\0')+counts==bits)
 return errors,sets if len(sets)==len(counts) else None
def use_hint(r,h):
 low=r%A
 if low>A//2:low-=A
 if r-low==Q-1:high=0;low-=1
 else:high=(r-low)//A
 return (high+(1 if low>0 else -1))%16 if h else high
def H(data,n=64):return shake_256(data).digest(n)
def inspect(a,b,n):
 sl,pl,c,l,k,w,bound,tau=P[a]
 msg,sig,pk=b[:n],b[n:n+sl],b[n+sl:]
 req(len(pk)==pl and len(sig)==sl)
 ct=sig[:c];zbits=sig[c:-k-w];h=sig[-k-w:]
 z=[G-x for x in unpack(zbits,20)]
 t=unpack(pk[32:],10)
 req(len(z)==256*l and len(t)==256*k and pack(t,10)==pk[32:] and pack([G-x for x in z],20)==zbits)
 failures,sets=hint(h,w)
 mx=max(map(abs,z))
 d=dict(norm=mx,bound=bound,norm_ok=mx<bound,first=z[0],last=z[-1],minimum=min(z),maximum=max(z),
  violations=[[i//256,i%256,x] for i,x in enumerate(z) if abs(x)>=bound][:10],violation_count=sum(abs(x)>=bound for x in z),
  hint_errors=failures,hint_counts=list(h[w:]),hint_hex=h.hex(),ct=ct.hex(),equal=None,accepted=False)
 if sets is None:return d
 # Invalid index order or nonzero padding: set projection is diagnostic only.
 ch,draws=challenge(ct,tau)
 zhat=list(map(transform,blocks(z)))
 expanded=[];cost=0;rejected=[];ws=[]
 for i,row in enumerate(blocks(t)):
  accum=[-u*v for u,v in zip(ch,transform([x<<13 for x in row]))]
  for j,v in enumerate(zhat):
   poly,skip,nperm=sample(pk[:32]+bytes([j,i]))
   cost+=nperm;rejected.append(skip)
   accum=[u+x*y for u,x,y in zip(accum,poly,v)]
  ws.extend(use_hint(r,j in sets[i]) for j,r in enumerate(transform(accum,True)))
 w1=pack(ws,4)
 tr=H(pk)
 mu=H(tr+b'\0\0'+msg)
 chash=H(mu+w1,c)
 d.update(tr=tr.hex(),mu=mu.hex(),w1_sha256=hashb(w1),recomputed=chash.hex(),equal=ct==chash,projection=bool(failures),ctx61=ct==H(H(tr+b'\0\1a'+msg)+w1,c),no_prefix=ct==H(H(tr+msg)+w1,c),
  a_permutations=cost,a_rejects=sum(rejected),max_poly_rejects=max(rejected),ball_bytes=draws,
  other_permutations=pl//136+1+(66+n)//136+1+(draws+135)//136+(64+len(w1))//136+1,accepted=not failures and mx<bound and ct==chash)
 return d
def run(out):
 req(transform(transform(list(range(256))),True)==list(range(256)))
 cases,f=source();rows={}
 for id,a,b,n,ok,kind,meta in cases:
  if kind=='length':continue
  d=rows[id]=inspect(a,b,n)
  req(d['accepted']==ok,(id,d))
  if kind=='norm':
   req(not d['norm_ok'] and d['equal']==('only' in meta['case']) and not d['hint_errors'])
   if int(meta['count']) in range(9,13):
    v=[d['bound'],-d['bound'],d['bound'],G][int(meta['count'])-9]
    req(d['violation_count']==1 and d['violations'][0][2]==v)
  if kind=='hint':req(d['hint_errors'])
  if kind=='forgery':req(not d['hint_errors'] and d['norm_ok'] and not d['equal'])
  if id.endswith('.neg.37'):req(d['ctx61'])
  if id.endswith(('.neg.13','.neg.14')):print(id,d['violations'],d['equal'])
 put(out/'traces.json',rows)
 print('independent trace',len(rows))
if __name__=='__main__':run(Path(sys.argv[1]))
