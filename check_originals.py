"""Optional online provenance check. Public KAT files are handled only in memory."""
import urllib.request as net
from corpus import *
pins=json.loads((S.parent/'pins.json').read_bytes())
for path,v in pins['files'].items():
 if not path.endswith('.rsp'):continue
 url='https://raw.githubusercontent.com/siriusthemaster/EIPs/'+pins['head']+'/'+path
 data=net.urlopen(url,timeout=45).read()
 req(hashb(data)==v['sha256'],path)
 name=Path(path).name
 if 'invalid' not in name:
  data=b''.join(l for l in data.splitlines(keepends=True) if not l.startswith((b'seed =',b'sk =')))
  name=name.replace('.rsp','.public.rsp')
 req(data==(S/name).read_bytes())
 print('Verified',path,v['sha256'])
