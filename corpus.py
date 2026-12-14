"""Strict RSP reader and fixed-format transport. No signing keys required."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import re,json
S=Path(__file__).resolve().parent/'source'
P={65:(3309,1952,48,5,6,55,524092,49),87:(4627,2592,64,7,8,75,524168,60)}
def req(x,detail='invariant'):
 if not x:raise ValueError(detail)
def hashb(b):return sha256(b).hexdigest()
def put(path,obj):path.write_text(json.dumps(obj,indent=1,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
def hx(s):
 req(re.fullmatch('[0-9A-F]*',s) and len(s)%2==0)
 return bytes.fromhex(s)
def parse(name,fields,N):
 rows=[]
 current={}
 for line in (S/name).read_text('ascii').splitlines()+['']:
  if line.startswith('#'):continue
  if line:
   k,sep,v=line.partition(' = ')
   req(sep and k not in current,(name,k))
   current[k]=v
  elif current:
   req(list(current)==fields.split() and str(len(rows))==current['count'],(name,list(current)))
   rows.append(current)
   current={}
 req(len(rows)==N)
 return rows
def source():
 fixed={};cases=[]
 for a,(s,p,*_) in P.items():
  fixed[a]=[]
  for tag in ('32','nist'):
   for i,r in enumerate(parse(f'mldsa{a}_{tag}.public.rsp','count mlen msg pk smlen sm',100)):
    m,pk,sm=map(hx,(r['msg'],r['pk'],r['sm']))
    n=32 if tag=='32' else 33*(i+1)
    req(len(m)==int(r['mlen'])==n and len(pk)==p and len(sm)==int(r['smlen'])==s+n and sm[s:]==m)
    wire=m+sm[:s]+pk
    if n==32:fixed[a].append(wire)
    else:req(m[:32]==fixed[a][i][:32] and pk==fixed[a][i][-p:])
    cases.append((f'{a}.{tag}.{i}',a,wire,n,True,tag,{}))
 for a,(s,p,*_) in P.items():
  rows=parse(f'mldsa{a}_32_invalid.rsp','count source class case description expected inputlen input',38)
  req(Counter(v['class'] for v in rows)==dict(hint=7,forgery=2,norm=6,length=8,content=15))
  for i,r in enumerate(rows):
   b=hx(r.pop('input'))
   req(len(b)==int(r['inputlen']) and (len(b)!=32+s+p)==(r['class']=='length')==(r['expected']=='fail'))
   req(r['expected'] in ('0','fail'))
   src=fixed[a][int(r['source'])]
   u=fixed[a][5]
   if 15<=i<=22:
    req(b==[b'',src[:32],src[:-p],src[32:],src[:-1],src+b'\0',src[:31]+src[32:],fixed[152-a][0]][i-15],r['case'])
   elif 23<=i<=29:
    changes=[j for j,(x,y) in enumerate(zip(src,b)) if x!=y]
    req(len(changes)==1 and (src[changes[0]]^b[changes[0]]).bit_count()==1)
    r['wire_offset']=changes[0]
    r['xor']=src[changes[0]]^b[changes[0]]
   elif 30<=i<=36:
    req(b==[src[:-p]+u[-p:],src[:32]+u[32:-p]+src[-p:],u[:32]+src[32:],src[:32]+bytes(s)+src[-p:],src[:32]+b'\xff'*s+src[-p:],src[:-p]+bytes(p),bytes(len(src))][i-30])
   else:
    req(b[:32]==src[:32] and b[-p:]==src[-p:])
   if len(b)==len(src):
    r['different_bytes']=sum(x!=y for x,y in zip(b,src))
    if r['different_bytes']<=10:r['delta']=[[j,x,y] for j,(x,y) in enumerate(zip(src,b)) if x!=y]
   cases.append((f'{a}.neg.{i}',a,b,32,False,r['class'],r))
 return cases,fixed
if __name__=='__main__':
 c,f=source()
 print(len(c),Counter(v[5] for v in c))
 for name,a,b,n,expected,kind,d in c:
  if 'delta' in d:print(name,d['delta'])
