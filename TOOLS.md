# Can a caller distinguish two ways to reject the same input?

Yes. The same consumer decision can hide different call outcomes. This is an **additional experiment** on the [execution records](results/evm.json) from the original cryptographic review. It uses four published components, each with a distinct question. The signature backends remain OpenSSL and dilithium-py, with a separate Python arithmetic trace and libcrux in the Rust fixture.

## One pair, two claims

Read [65/CALL/alternative/call](checks/observed.json) first. The same empty input, opcode, parameter set and forwarded budget are sent to a draft implementation and a separately registered successful-zero control. The fixture routes are recorded. They deliberately differ. Both runs reject authentication. The failing call returns no bytes and preserves 42 in the caller's memory. The successful call writes a zero word. For this pair the caller measures 40,131 and 17,131 gas across its observation window. The difference is 23,000. The window also includes caller work. The [execution analysis](EVM.md) separates this from child gas.

The comparison fixes the operation, level, empty input and 40,000 forwarded gas. It reads the six raw words from each selected EVM record and cross-checks them against the decoded fields. The **decision** contains only `accepted`. The **call** view also records the success flag, return-data size, return bytes, output slot and caller gas delta. For these calls the returned bytes fit in the 32-byte slot. Neither view claims to describe all EVM state.

## Which tools actually ran?

| Tool and pinned source | Input and operation | Observed boundary |
|---|---|---|
| [TSEI · Transformation-Stable Evidence Interoperability](https://github.com/pipavlo82/crystal-receipt/tree/45b46bf7df3a60b32583291f577a36bf19d22f00/src/receiptos/challenge) | `evaluateTransformationStabilityWithCoverageV0` compares two recomputed same-type views. The value is normative, scope stability-sensitive, label allowed to vary and authority fixed at NONE. | All four alternative decision comparisons were stable. The four alternative call comparisons were violations. |
| [RVR · Recomputable Verification Receipts](https://github.com/pipavlo82/recomputable-verification-receipts/tree/d050d263918303c080b48f60f876bb599278d864/conformance/rvr-v0) | `audit_profile`, `make_bundle` and `recompute` evaluate SHA256_EQUALS. The expected digest comes from the left view, the supplied evidence is the right view. | All 16 outcomes reproduced, including 4 REFUTED. Receipt reproduction establishes the result of the declared byte comparison. |
| [PRF · Protected Relation Fixtures](https://github.com/pipavlo82/protected-relation-fixtures/blob/fac26d2e8346aeab08194343b78c345d235c6935/tools/relation_discrimination.py) | `evaluate_relation` compares typed edges from a fixed scope to each encoded value. The field name is the edge type. Policy uses anchored identities, exact direction, exact multiplicity and local completeness. | Decision relations were preserved. Changing the length policy violated each of the four richer relations. |
| [Semantic ABI · Trustless AI](https://github.com/trustless-ai/semantic-abi/tree/d15c666dfccff17f7350fe97d2fc7b71cb2cbaee/runner/src) | `validateManifest` and `linkEdge` check whether each scoped offer satisfies a consumer. The review bridge creates the declarations. | A decision-only declaration satisfied no call-equality request. No consensus-policy, other-scope or later-time request linked. |

The [Python driver](checks/run.py) and [Bun bridge](checks/bridge.mjs) define these projections, policies and local claim names. They belong to this experiment. The four components share the same extracted observations. Their agreement cannot establish source authenticity, independent consensus, a preferred gas policy, or authorization to execute.

## Results

There are four combinations of ML-DSA-65/87 and CALL/STATICCALL. In each combination we compare negative row 15 to itself and to the synthetic zero control, using both views. Eight selected EVM records produce 16 comparisons. Identity rows are positive controls.

| Comparison | Cases | TSEI | RVR outcome | PRF | Semantic ABI offer |
|---|---:|---|---|---|---|
| Identity, decision | 4 | stable | VERIFIED | PRESERVED | DECISION_EQUAL |
| Identity, call | 4 | stable | VERIFIED | PRESERVED | CALL_OBSERVATIONS_EQUAL |
| Alternative, decision | 4 | stable | VERIFIED | PRESERVED | DECISION_EQUAL |
| Alternative, call | 4 | violation | REFUTED | VIOLATED | COMPARISON_RECORDED |

The RVR profile is `rvr-generic-sha256-equals-v0`. Its digest is `51f79442e96339ca45e9e6cc0c8232833efbee20e7480df00987dbc97da72948`. The fixture uses compact sorted JSON for this ASCII subset. A Semantic ABI equality offer requires stable TSEI, preserved PRF and a reproduced, positive RVR result with matching digest. An exact self-link must succeed for each offer, including the observation-only offer.

## Recompute

With Python 3.12 and Bun 1.3.14, from the repository root, use a fresh output path.

~~~sh
python -B verify.py
python -I -B checks/run.py results/evm.json ../semantic.json
~~~

[21 file pins](checks/pins.json) cover source, schemas, conformance inputs and license files. The script checks these before loading the evaluators. It compares the full result, including the EVM file digest, against [observed.json](checks/observed.json). To regenerate the execution records too, follow [the full procedure](REPRODUCE.md).
