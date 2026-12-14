"""Execute physical source variants only on finite, public KAT observations and predicate controls."""
from corpus import *
import tempfile,sys,difflib
import gates
from trace import inspect
def run(out):
 rows=json.loads((out/'traces.json').read_bytes())
 cases,f=source()
 fixtures={}; unit={}; matrix={}; extras={}
 for id,a,b,n,ok,kind,meta in cases:
  if kind=='nist':continue
  row=rows.get(id,{})
  if kind=='length':
   # If a complete alternate payload exists, bind the diagnostic to its actual verification.
   if id.endswith('.22'):row=rows[f'{152-a}.32.0']
   elif id.endswith('.20'):row=rows[f'{a}.32.0']
   else:row=dict(norm=0,bound=P[a][6],hint_hex=bytes(sum(P[a][4:6])).hex(),equal=None,ctx61=False,no_prefix=False)
  alt=kind=='length' and id.endswith('.22')
  x=dict(row,address_set=a,material_set=152-a if alt else a,length=len(b))
  x.setdefault('ctx61',None)
  x.setdefault('no_prefix',None)
  observed=gates.check(x)
  req(observed['valid']==ok,id)
  fixtures[id]=x
  matrix[id]=dict(expected=meta.get('expected','1'),kind=kind,case=meta.get('case','positive'),outcome=observed if kind!='length' else dict(length=False),sha256=hashb(b))
 for a,(s,p,c,l,k,w,bound,tau) in P.items():
  pos=fixtures[f'{a}.32.0']
  for sign in (-1,1):
   for step in (-1,0,1):
    z=sign*(bound+step)
    unit[f'{a}.z.{z}']=(dict(pos,norm=abs(z)),'norm',step<0)
  for tag,indices,counts,ok in [('empty',[],[0]*k,True),('max',list(range(w)),[w]*k,True),('reset',[255,0],[1]+[2]*(k-1),True),('duplicate',[0,0],[2]*k,False),('descending',[1,0],[2]*k,False),('badcount',[],[1]+[0]*(k-1),False),('capacity',list(range(w)),[w+1]*k,False),('middlepad',[0]*(w//2)+[1],[0]*k,False)]:
   h=bytes(indices).ljust(w,b'\0')+bytes(counts)
   unit[f'{a}.h.{tag}']=(dict(pos,hint_hex=h.hex()),'hint',ok)
  unit[f'{a}.set']=(dict(pos,address_set=152-a),'selector',False)
  b=f[a][0]
  mid=32+s-k-w+w-2
  for tag,wire in [('pad_mid',b[:mid]+b'\1'+b[mid+1:]),('compound',bytes([b[0]^1])+b[1:mid]+b'\1'+b[mid+1:]),('all_ff',b'\xff'*len(b))]:
   d=inspect(a,wire,32)
   req(not d['accepted'])
   extras[f'{a}.{tag}']=dict(d,sha256=hashb(wire),offset=mid if tag!='all_ff' else None)
 put(out/'coverage.json',matrix)
 put(out/'additional.json',extras)
 put(out/'units.json',{i:dict(field=k,expected=check,got=gates.check(x)[k],value=x['hint_hex'] if k=='hint' else x['norm'] if k=='norm' else x['address_set']) for i,(x,k,check) in unit.items()})
 req(all(gates.check(x)[k]==check for x,k,check in unit.values()))
 original=Path(gates.__file__).read_text('utf8')
 changes={
 'capacity':('within=all(x<=w for x in counts)','within=True'),
 'decrease':('monotone=all(x<=y for x,y in zip(counts,counts[1:]))','monotone=True'),
 'duplicate':('unique=all(x!=y for x,y in pairs)','unique=True'),
 'order':('ordered=all(x<=y for x,y in pairs)','ordered=True'),
 'padding':('padding=not any(h[min(counts[-1],w):w])','padding=True'),
 'only_first_padding':('min(counts[-1],w):w','min(counts[-1],w):min(counts[-1]+1,w)'),
 'hint_combined':('hint_ok=within and monotone and unique and ordered and padding','hint_ok=True'),
 'norm':('peak<r[\'bound\']','True'),
 'norm_equal':("peak<r['bound']","peak<=r['bound']"),
 'norm_tight':("peak<r['bound']","peak<r['bound']-1"),
 'norm_equivalent':("peak<r['bound']","peak<=r['bound']-1"),
 'final_equality':("r['equal'] is True","True"),
 'context61':("r['equal'] is True","r['ctx61'] is True"),
 'no_prefix':("r['equal'] is True","r['no_prefix'] is True"),
 'length_min':('total==limit','total>=limit'),
 'selector':("select_ok=r['material_set']==a","select_ok=True"),
 'infer_set':("a=r['address_set']","a=r['material_set']"),
 'wrong_set':("a=r['address_set']","a=152-r['address_set']")}
 log={}
 with tempfile.TemporaryDirectory() as tmp:
  for name,(old,new) in changes.items():
   req(original.count(old)==1,name)
   file=Path(tmp)/(name+'.py')
   file.write_text(original.replace(old,new),encoding='utf8',newline='\n')
   payload=file.read_bytes()
   record=log[name]=dict(sha256=hashb(payload),original_sha256=hashb(original.encode()),diff=''.join(difflib.unified_diff(original.splitlines(True),payload.decode().splitlines(True),'gates.py',file.name)))
   try:
    namespace={}
    exec(compile(payload,file.name,'exec'),namespace)
    check=namespace['check']
    deltas=[i for i,x in fixtures.items() if check(x)['valid']!=gates.check(x)['valid']]
    local=[i for i,x in fixtures.items() if '.neg.' in i and not 15<=int(i.split('.')[-1])<=22 and check(x)!=gates.check(x)]
    touched=[i for i,(x,k,y) in unit.items() if check(x)[k]!=y]
    record.update(corpus_changes=deltas,intermediate_changes=local,unit_changes=touched,status='SEMANTIC_KILL' if deltas else ('EQUIVALENT' if name=='norm_equivalent' else 'SURVIVOR'),unit_status='SEMANTIC_KILL' if touched else 'NO_DELTA')
   except SyntaxError:record.update(status='STATIC_KILL')
   except Exception as e:record.update(status='CRASH',reason=type(e).__name__)
 put(out/'mutations.json',log)
 print('mutations',Counter(x['status'] for x in log.values()))
 for n,d in log.items():print(n,d['status'],len(d.get('corpus_changes',[])),d.get('unit_changes',[])[:3])
if __name__=='__main__':run(Path(sys.argv[1]))
