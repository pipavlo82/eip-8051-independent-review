// Read only the local EIP-8051 comparison. No chain or external resolver.
import assert from 'node:assert/strict'
import {validateManifest} from './vendor/abi/runner/src/manifest.mjs'
import {linkEdge} from './vendor/abi/runner/src/linker.mjs'
import {defineTransformationProfileV0} from './vendor/cr/src/receiptos/challenge/transformation-stability.ts'
import {defineCoverageProfileV0, evaluateTransformationStabilityWithCoverageV0}
  from './vendor/cr/src/receiptos/challenge/transformation-stability-coverage.ts'

const rows = JSON.parse(await Bun.stdin.text())
const coverage = defineCoverageProfileV0({
  same_type: true, history_sensitive_policy: 'classify',
  declarations: ['value','scope','label','authority'].map((selector,i) => ({selector,targetClass:'NSAF'[i]}))
})
const answers = {}
for (const [id, row] of Object.entries(rows)) {
  const {left, right, mode, receipt, replay, relation} = row
  const profile = defineTransformationProfileV0({
    transformation_profile_id:'eip8051-'+mode+'-v1', transformation_family:'presentation',
    source_object_kind:mode, target_object_kind:mode,
    recompute_procedure_id:'observe-'+mode, comparison_rule_id:'exact-'+mode,
    history_sensitive_policy:'classify', precondition:()=>({ok:true}),
    transform:()=>right,
    recompute_source:x=>({state:'evaluated',value:x}),
    recompute_target:x=>({state:'evaluated',value:x}),
    normative_projection:x=>x.value, stability_projection:x=>x.scope,
    allowed_variant_projection:x=>x.label, forbidden_variant_projection:x=>x.authority
  })
  const tsei = await evaluateTransformationStabilityWithCoverageV0(coverage.profile,profile,left)
  const checked = replay.evaluationPerformed === true && replay.recomputationStatus === 'REPRODUCED'
      && replay.canonicalResultDigest === receipt.resultDigest && replay.verificationOutcome === receipt.outcome
  const equal = checked && receipt.outcome === 'VERIFIED' && relation === 'PRESERVED'
      && tsei.classification === 'stable'
  const type = equal ? (mode === 'decision' ? 'DECISION_EQUAL' : 'CALL_OBSERVATIONS_EQUAL') : 'COMPARISON_RECORDED'
  const scope = [id,receipt.claimDigest,receipt.evidenceSetDigest,receipt.verificationProfileDigest,receipt.resultDigest].join('/')
  const offer = {claim_type:type,authority_class:'INDEPENDENT_RECOMPUTATION',scope,verification_time:'snapshot'}
  const requirements = ['DECISION_EQUAL','CALL_OBSERVATIONS_EQUAL','CONSENSUS_POLICY'].map(
    claim_type=>({...offer,claim_type,authority_class:claim_type === 'CONSENSUS_POLICY'?'INDEPENDENT_JUDGMENT':offer.authority_class}))
  const supplier = {endpoint:'Comparison',consumes:[],establishes:[offer],
    does_not_establish:requirements.filter(r=>r.claim_type!==type).map(({verification_time,...r})=>r)}
  const needs = [...requirements,offer,{...offer,scope:scope+'/other'},{...offer,verification_time:'later'}]
  const manifest = validateManifest({component:'EIP8051',declarations:[supplier,
    {endpoint:'Reader',consumes:needs,establishes:[{...offer,claim_type:'READ'}],does_not_establish:[]}]})
  assert.equal(manifest.valid,true,JSON.stringify(manifest.errors))
  const [decision,call,consensus,exact,other,later] = needs.map(n=>linkEdge(supplier,n).valid)
  answers[id] = {tsei:tsei.classification,manifest:manifest.valid,offer,decision,call,consensus,exact,other,later}
}
console.log(JSON.stringify(answers))
