"""Compare two observable projections for identical empty calldata. Use -I -B."""
from pathlib import Path
import base64, hashlib, importlib.util, json, os, re, subprocess, sys

here = Path(__file__).resolve().parent
vendor = here / 'vendor'

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')

def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, vendor / relative)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def pinned():
    pins = json.loads((here/'pins.json').read_bytes())
    actual = {f.relative_to(vendor).as_posix() for f in vendor.rglob('*') if f.is_file()}
    require(actual == set(pins), 'vendor set')
    for path, (sha, url) in pins.items():
        require(re.fullmatch(r'https://raw\.githubusercontent\.com/[^/]+/[^/]+/[0-9a-f]{40}/.+',url), path)
        require(digest((vendor/path).read_bytes()) == sha, path)

def projection(row, mode, scope):
    raw = bytes.fromhex(row['raw'])
    require(len(raw) == 192, 'six output words')
    flag, size, slot, before, after, accepted = [int.from_bytes(raw[i:i+32],'big') for i in range(0,192,32)]
    require([flag,size,slot,before-after,accepted] ==
            [row['success'],row['returndatasize'],row['slot'],row['delta'],int(row['accepted'])], 'raw words')
    require(size in (0,32) and accepted == int(flag == 1 and size == 32 and slot == 1), 'strict caller')
    value = {'accepted':bool(accepted)}
    if mode == 'call':
        value.update(success=flag,returndatasize=size,return_hex='' if size==0 else slot.to_bytes(32,'big').hex(),
                     slot=slot,caller_gas_delta=before-after)
    return dict(value=value,scope=scope,label='empty',authority='NONE')

def edges(view):
    scope = view['scope']
    return dict(complete_scopes=[scope],relations=[
        dict(scope=scope,source=scope,relation_type=k,target=encode(v).decode('ascii'))
        for k,v in view['value'].items()])

def observe(raw):
    pinned()
    prf = module('relation','prf/tools/relation_discrimination.py')
    rv = module('receipt','rv/conformance/rvr-v0/adapter.py')
    profile = rv.load_json(rv.PROFILE_PATH)
    path = rv.PROFILE_MANIFEST_SCHEMA_PATH
    pd, _, deps = rv.audit_profile(profile,rv.load_json(path),path.read_bytes())
    schema = rv.parse_json_bytes(deps['rvr-schema'],'rvr-schema')
    require(pd == digest(encode(profile)), 'profile digest')
    data = json.loads(raw)
    require(len(data)==644,'call count')
    rows = {}
    for alg in (65,87):
        for op in ('CALL','STATICCALL'):
            def select(suffix):
                item, = [x for x in data if x['id']==str(alg)+'.'+suffix and x['op']==op]
                require(item['forward']==40000 and item['size']==0 and item['input_sha256']==digest(b''),suffix)
                return item
            left = select('neg.15')
            alt = select('synthetic.zero')
            require((left['address'],alt['address'])==(('0x25','0x27') if alg==65 else ('0x26','0x28')), 'routes')
            require([left['success'],left['returndatasize'],left['slot']]==[0,0,42] and
                    [alt['success'],alt['returndatasize'],alt['slot']]==[1,32,0], 'two policies')
            for variant, right in [('identity',left),('alternative',alt)]:
                scope = f'{alg}/{op}/empty/40000'
                policy = dict(kind='edge-relation',identity_policy='anchored',identity_aliases={},
                    relation_type_policy='typed-exact',relation_type_aliases={},multiplicity_policy='multiset-exact',
                    direction_policy='directed-exact',scope_policy='local-bounded',scope_anchor=scope)
                for mode in ('decision','call'):
                    key = f'{alg}/{op}/{variant}/{mode}'
                    a,b = (projection(row,mode,scope) for row in (left,right))
                    relation = prf.evaluate_relation(policy,edges(a),edges(b))['outcome']
                    required = variant=='identity' or mode=='decision'
                    require((a==b)==required and relation==('PRESERVED' if required else 'VIOLATED'),key)
                    source,target = encode(a),encode(b)
                    case = dict(claim=dict(schema='rvr.claim.sha256-equals.v0',operation='SHA256_EQUALS',
                            evidenceMember='subject',expectedDigest=digest(source)),
                        evidenceSet=dict(schema='rvr.evidence-set.v0',members=[dict(id='subject',status='PRESENT',
                            mediaType='application/octet-stream',byteLength=str(len(target)),digest=digest(target))]),
                        payloadsBase64=dict(subject=base64.b64encode(target).decode('ascii')))
                    bundle = rv.make_bundle(case,profile,pd,schema)
                    receipt = bundle['receipt']
                    rerun = rv.recompute(bundle,case,pd,schema)
                    require(receipt['outcome']==('VERIFIED' if required else 'REFUTED') and
                        rerun['evaluationPerformed'] is True and rerun['recomputationStatus']=='REPRODUCED' and
                        rerun['verificationOutcome']==receipt['outcome'] and
                        rerun['canonicalResultDigest']==receipt['resultDigest'],key+' RVR')
                    rows[key] = dict(mode=mode,left=a,right=b,relation=relation,receipt=receipt,replay=rerun,
                                     source_ids=[left['id'],right['id']],routes=[left['address'],right['address']])
    env = dict(os.environ,BUN_CONFIG_NO_INSTALL='1',DO_NOT_TRACK='1')
    results = json.loads(subprocess.check_output(['bun','run','bridge.mjs'],input=encode(rows),cwd=here,env=env,timeout=60))
    require(set(results)==set(rows) and len(rows)==16,'semantic cases')
    for key,v in results.items():
        decision = key.endswith('/decision')
        call = key.endswith('/identity/call')
        require(v['tsei']==('stable' if decision or call else 'violation'),key+' TSEI')
        require(v['manifest'] and v['exact'] and not (v['consensus'] or v['other'] or v['later']),key+' scope')
        require(v['decision']==decision and v['call']==call,key+' ABI')
        rows[key]['bridge'] = v
    return dict(evm_sha256=digest(raw),verification_profile=pd,rows=rows)

if __name__=='__main__':
    require(len(sys.argv)==3,'run.py EVM_JSON NEW_OUTPUT')
    target = Path(sys.argv[2]).resolve()
    require(not target.is_relative_to(here.parent) and not target.exists(),'use a fresh file outside checkout')
    obj = observe(Path(sys.argv[1]).read_bytes())
    expected = json.loads((here/'observed.json').read_bytes())
    require(obj==expected,'semantic observations changed')
    with target.open('x',encoding='utf8',newline='\n') as f:
        f.write(json.dumps(obj,indent=2,sort_keys=True)+'\n')
    print('MATCH. 16 comparisons. 16 reproduced RVR receipts. 4 differing call observations. No consensus offer.')
