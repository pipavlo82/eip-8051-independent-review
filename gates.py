"""Final predicates for the offline corpus verifier. Input is a finite trace row."""
def check(r):
 a=r['address_set']
 total=r['length']
 limit=5293 if a==65 else 7251
 length_ok=total==limit
 select_ok=r['material_set']==a
 h=bytes.fromhex(r['hint_hex'])
 w=55 if r['material_set']==65 else 75
 counts=h[w:]
 within=all(x<=w for x in counts)
 monotone=all(x<=y for x,y in zip(counts,counts[1:]))
 pairs=[(h[i-1],h[i]) for start,end in zip([0,*counts],counts) for i in range(start+1,min(end,w))]
 unique=all(x!=y for x,y in pairs)
 ordered=all(x<=y for x,y in pairs)
 padding=not any(h[min(counts[-1],w):w])
 hint_ok=within and monotone and unique and ordered and padding
 peak=r['norm']
 norm_ok=peak<r['bound']
 hash_ok=r['equal'] is True
 valid=length_ok and select_ok and hint_ok and norm_ok and hash_ok
 return dict(valid=valid,length=length_ok,selector=select_ok,hint=hint_ok,capacity=within,monotone=monotone,unique=unique,ordered=ordered,padding=padding,norm=norm_ok,hash=hash_ok)
