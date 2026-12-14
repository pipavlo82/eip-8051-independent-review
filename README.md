# EIP-8051 · Independent ML-DSA verification review

**ITERATE** · 14 December 2026 · [Reviewed commit 1e8acb5d](https://github.com/siriusthemaster/EIPs/commit/1e8acb5d38ba359f61a5bb3e3a7d56242ddf3b20) · [Draft specification at the review base](https://github.com/ethereum/EIPs/blob/b65a019600003b4dd7e8a4b39bc7961f7edecd95/EIPS/eip-8051.md)

The proposed corpus gives clients 60 full-size rejection cases and 16 framing cases. Two questions remain before clients can treat it as a complete set of execution expectations.

1. **What should a funded call return on the wrong input length?** The label `fail` leaves the success flag, return data and gas treatment open. A consumer can reject both outcomes and still observe different EVM state.
2. **Can the tests distinguish strict and inclusive response bounds?** Four signatures isolate the norm check. All four exceed the limit. At exact equality the supplied signatures also fail the challenge comparison. The inclusive comparator passed all 276 fixed-interface cases in the review verifier.

[Read the technical report](REPORT.md) · [Reproduce the tests](REPRODUCE.md) · [Inspect the semantic comparison](TOOLS.md)

## What ran

| Evidence | Observation | Scope |
|---|---|---|
| [Independent verification](results/backend.json) | OpenSSL 3.5.6 and dilithium-py 1.5.1 each accepted 400 positives and rejected 60 full-size negatives | 200 fixed messages and 200 variable FIPS cases. The 16 bad lengths stop at framing. |
| [Arithmetic trace](results/traces.json) | 460 recomputations. Both sets' negative rows 13 and 14 have canonical hints and matching challenges | Pure ML-DSA, empty context. See the [norm table](REPORT.md#the-four-decisive-signatures) for all five offending coefficients. |
| [Coverage and source mutations](COVERAGE.md) | 12 semantic kills, 5 survivors and 1 equivalent in the final 18 variants. 30 extra predicate controls | Local decision code over recomputed traces. The original harness errors are retained. |
| [Execution](EVM.md) | 644 CALL and STATICCALL runs, including 552 corpus calls and 92 controls | Two Creditcoin draft routines in one in-memory Rust EVM with local runtime bindings |
| [Semantic comparison](TOOLS.md) | TSEI, RVR, PRF and Semantic ABI evaluated 16 comparisons derived from eight of those calls | Additional experiment on recorded observations. No additional signature counts. |

## Why the distinction matters

The caller prefills its output slot with 42. For empty input and 40,000 child gas, the two policies below lead to the same authentication decision. The caller can still tell them apart.

| Policy | Success | Return data | Slot after call | Child gas used | Accepted |
|---|---:|---|---:|---:|---|
| [Creditcoin draft](https://github.com/gluwa/creditcoin3/pull/1745) in this fixture | 0 | empty | 42 | 40,000 | false |
| Synthetic successful-zero control | 1 | 32 zero bytes | 0 | 17,000 or 27,000 | false |

Publish a tuple for each length case after choosing a policy. Include the forwarded budget, success flag, exact returned bytes and gas consumed. For the norm tests, add equality cases with a matching challenge or declare the exact predicate separately.

## Evidence map

- [Guarantee-by-guarantee decisions](REPORT.md#decision-record), [chronology and author responses](DISCUSSION.md) and [discussion on Ethereum Magicians](https://ethereum-magicians.org/t/25857/18).
- [Candidate and parent identities](pins.json), [complete patch](source/branch.patch), [vector-to-obligation mapping](results/coverage.json), [EVM observations](results/evm.json) and [semantic receipts](checks/observed.json).
- [Source terms and attribution](LICENSE.md), [reproduction commands](REPRODUCE.md) and [file digests](SHA256SUMS). Positive test files retain verification fields. The online provenance check compares the original files in memory.

**Limits.** Cross-client Ethereum agreement, production runtime behavior, worst-case gas pricing, mathematical security and exact upstream signer regeneration remain unestablished. The review fixes the historical inputs at the cited commits. It makes no claim about later revisions.

Independent, AI-assisted research by [pipavlo82](https://github.com/pipavlo82). Neither the EIP authors nor the cited implementations are represented by this review.
