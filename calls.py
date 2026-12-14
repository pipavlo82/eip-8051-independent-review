from corpus import *
import sys,subprocess
def caller(op,addr,forward):
 # Six words: success, size, slot (sentinel 42), pre-gas, post-gas, strict consumer decision.
 return '36600060a037602a6040525a606052602060403660a0'+('6000' if op=='CALL' else '')+'60%02x61%04x'%(addr,forward)+('f1' if op=='CALL' else 'fa')+'5a6080526000523d602052600051602051602014166040516001141660a05260c06000f3'
def run(out,binary):
 cases,f=source()
 work=[]
 for op in ['CALL','STATICCALL']:
  def add(id,a,b,expect,gas=40000,addr=None):
   if addr is None:addr={65:37,87:38}[a]
   work.append((dict(op=op,id=id,alg=a,address=hex(addr),forward=gas,expected=expect,size=len(b),input_sha256=hashb(b),code=caller(op,addr,gas)),b))
  for id,a,b,n,ok,kind,meta in cases:
   if kind=='nist':continue
   add(id,a,b,'ERROR' if kind=='length' else ('ONE' if ok else 'ZERO'))
  for a in P:
   b=f[a][0];cost={65:17000,87:27000}[a]
   s,p,*_=P[a]
   for name,x in [('valid',b),('invalid',bytes(len(b))),('length',b'')]:
    for g in [cost-1,cost,cost+1]:
     add(f'{a}.{name}.{g}',a,x,'ERROR' if g<cost or name=='length' else ('ONE' if name=='valid' else 'ZERO'),g)
   add(f'{a}.missing',a,b,'EMPTY',addr=42)
   add(f'{a}.order8355',a,b[-p:]+b[32:-p]+b[:32],'ZERO')
   add(f'{a}.compound',a,bytes(len(b)+1),'ERROR')
   add(f'{a}.raw33',a,next(v[2] for v in cases if v[0]==f'{a}.nist.0'),'ERROR')
   add(f'{a}.two_changes',a,bytes([b[0]^1])+b[1:-1]+bytes([b[-1]^1]),'ZERO')
   add(f'{a}.synthetic.zero',a,b'','ZERO',addr=39 if a==65 else 40)
   add(f'{a}.all_ff',a,b'\xff'*len(b),'ZERO')
   idx=32+s-P[a][4]-2
   pad=b[:idx]+b'\1'+b[idx+1:]
   add(f'{a}.pad_mid',a,pad,'ZERO')
   add(f'{a}.pad_plus_message',a,bytes([pad[0]^1])+pad[1:],'ZERO')
   add(f'{a}.message33',a,b[:32]+b'\0'+b[32:],'ERROR')
   add(f'{a}.extra_nonzero',a,b+b'\1','ERROR')
   add(f'{a}.wrong_order',a,b[:32]+b[-p:]+b[32:-p],'ZERO')
   add(f'{a}.middle_short',a,b[:32]+b[33:],'ERROR')
   add(f'{a}.field_shift',a,b[:32]+b'\0'+b[32:-1],'ZERO')
 data=''.join(d['code']+','+b.hex()+'\n' for d,b in work)
 r=subprocess.run([binary],input=data.encode(),capture_output=True,timeout=180)
 req(not r.returncode and not r.stderr,r.stderr[:600])
 lines=r.stdout.decode().splitlines()
 req(len(lines)==len(work))
 allrows=[]
 for (d,b),line in zip(work,lines):
  gas,raw=line.split(',')
  req(len(raw)==384)
  success,size,slot,before,after,strict=[int(raw[i:i+64],16) for i in range(0,384,64)]
  req(strict==int(success==1 and size==32 and slot==1))
  result={(1,32,1):'ONE',(1,32,0):'ZERO',(0,0,42):'ERROR',(1,0,42):'EMPTY'}.get((success,size,slot))
  d.update(total_gas=int(gas),raw=raw,success=success,returndatasize=size,slot=slot,before=before,after=after,delta=before-after,result=result,accepted=bool(success and size==32 and slot==1))
  if d['expected']!=result:print('unexpected',d['id'],result,d['expected'])
  allrows.append(d)
 put(out/'evm.json',allrows)
 print(len(work),Counter(x['result'] for x in allrows),Counter((x['op'],x['delta']) for x in allrows))
 req(all(x['expected']==x['result'] for x in allrows),'EVM outcome')
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2])
