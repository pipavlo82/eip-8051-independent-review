# Obligation coverage and counterexamples

All IDs are zero based and apply to both sets unless specified. The machine-readable [coverage table](results/coverage.json) joins the 276 fixed-interface rows to the SHA-256 of each input. [Backend records](results/backend.json) also include 200 variable KATs and ten controls. [Traces](results/traces.json) preserve decoded extrema, hint bytes, challenge comparison and the first ten offending coefficients with total count. The [mutation ledger](results/mutations.json) lists every changed decision and diff.

| Obligation | Witnesses per set | Independent interpretation |
|---|---|---|
| Exact parsing | 32.0–99, nist.0–99 | Ordered records, even hexadecimal, field shapes, mlen, smlen, suffix and lengths. FIPS-only messages are 33(i+1) bytes. 32-byte file uses their prefixes with fresh signatures. |
| Count ≤ ω | neg.0 | Last count 56/76. Parsing fails. No final hash is defined. |
| Nondecreasing counts | 1–2 | Counts regress and the overlong early list also encounters unordered indices. A rejection cannot identify a unique internal check. |
| Strict indices | 3–4 | Duplicate replaces a previous distinct value, changing the set. The swap preserves the set. Under a diagnostic set projection only 4 still matches the digest. |
| Unused padding | 5–6 | Nonzero first and last unused positions preserve the mathematical hint. Hash matches in the diagnostic projection. Interior control in additional.json. |
| Correct hint value | 7–8 | Canonical changed last index or zero hint. Norm passes and digest differs. The label forgery describes a negative case. |
| Strict response norm | 9–12 | First +B, first −B, last +B and first +γ1. Hash also differs in all eight. |
| Norm in isolation | 13–14 | New signatures under the source keys. Canonical hint and exact digest. Four decisions change under omission. |
| Framing | 15–22 | Empty, message only, missing key, missing message, last byte removed, one zero appended, 31-byte message, opposite set. Byte equality with each predicted construction checked. |
| Binding | 23–29 | One bit changed in first/last challenge, middle response, first/last message, rho and final t1 byte. Exact offsets and XORs recorded. All fail equality. |
| Substitution | 30–32 | Key, signature and message from fixed row 5 substituted into row 0, respectively. Hash mismatch. |
| Extremes | 33–36 | Zero signature, FF signature, zero key and zero wire. 33 and 36 violate norm and equality, 34 also has unusable hint, 35 is a key-binding failure. |
| Context | 37 plus 32.0.ctx61 | Byte 61 hex versus empty context in both directions. No hash-mode variant assumed. |
| Set and serialization | 22, order8355, wrong_order, field_shift, raw33 | Different set can be valid for its own address. Layout permutations have correct total size yet fail. Variable valid KAT is a framing error here. |
| Gas and return | results/evm.json | Each fixed row through two opcodes plus 92 controls. See EVM.md. |
| Application domain | results/normalization.json | Six lengths per set and derived addresses. Wrapper source inspected. End-to-end 7932 execution NOT_RUN. |

## Physical mutation experiment

The target is the reviewer's own offline verifier decision module gates.py. It evaluates length, parameter routing, the actual encoded hint, the computed peak norm and the independent digest results. Each change starts with one verified original string, writes a separate .py file in a disposable directory, reads it back and executes it against the same fixed observations. The baseline agrees with all 276 outcomes. Polynomial work is shared across variants. These results measure decision coverage in that verifier. Native library, client binary and production source mutation are NOT_RUN. The upstream functions and historical files remain untouched.

The trace always rejects unusable counts. Where counts permit reconstruction, an additional set-based diagnostic is computed even for noncanonical order or padding. In the trace, equal=null means no digest computed. In coverage.json the hash decision is false whenever equality was not established. Do not read it as a measured mismatch in that case. For length 20 only the complete underlying positive prefix is reused for the permissive-length diagnostic. For 22 only the verified opposite payload supplies a cryptographic outcome. Other incomplete frames have no positive cryptographic result. The selector-only mutant is redundant under fixed lengths in this experiment. This does not establish universal equivalence.

| Mutation | Corpus classification | Changed final decisions |
|---|---|---|
| Remove count cap, remove count monotonicity, allow duplicate, inclusive norm, remove selector check individually | SURVIVOR, five variants | 0 each. Each is distinguished at its corresponding intermediate or unit predicate. |
| Permit descending indices | SEMANTIC_KILL | 2, row 4 |
| Ignore padding / check only first unused | SEMANTIC_KILL each | 4 / 2 |
| Ignore combined hint predicate | SEMANTIC_KILL | 6, rows 4–6 |
| Remove norm | SEMANTIC_KILL | 4, rows 13–14 only |
| Require norm < B−1 | SEMANTIC_KILL | 1, positive 65.32.61 |
| Norm ≤ B−1 | EQUIVALENT | 0. For an integer norm this is exactly norm < B. |
| Ignore equality | SEMANTIC_KILL | 28 |
| Context 61 hex / omit domain prefix | SEMANTIC_KILL each | 202 / 200 |
| Minimum length instead of exact | SEMANTIC_KILL | 2, row 20 |
| Infer parameter set from material / swap sets | SEMANTIC_KILL each | 2 / 202 |

There are 12 semantic kills, five survivors, one equivalent, zero static kills and zero crashes in the corrected run. A compile-time refusal would be STATIC_KILL. An exception is CRASH and cannot count as a kill. [Initial log](history/mutations.json) retains 10 semantic kills, five survivors, one equivalent and two KeyError crashes for context61 and no_prefix. Their missing fields are now explicitly unavailable when count parsing failed. [Initial harness](history/mutate.py) is archival only. The [30 predicate controls](results/units.json) are additional observations and do not retroactively change the corpus classifications.

## Minimal reproductions

1. Take neg.15, the empty byte string. Compare it with the charged zero control in witnesses.json at the same gas. Both fail authentication. Only the latter produces a word and successful status. This disproves equivalence of those policies.
2. Take neg.9 with one coefficient equal to B. Change only the comparator under test to inclusive. The local norm answer changes, final rejection remains because equality is false. Compare neg.13 for which both comparators reject a larger value. The full mutation log establishes indistinguishability over the supplied fixed inputs. A scalar equal to ±B is the smallest absolute unit witness. No exact-bound equal-hash signature is claimed.
3. For a duplicate-only predicate test, use two zero indices, zero padding and every cumulative count equal to 2. For count regression use all-zero index bytes and counts [1,0,…,0]. For a capacity control use indices 0 through ω−1 and counts ω+1. All three are decoder-level counterexamples to treating final rejection as proof of individual checks. A positive reset case uses indices [255,0] and counts [1,2,…,2]. These controls are not standalone signatures.
4. A one-byte edit in positive 0 at zero-based wire position 3333 or 4649 sets an interior padding byte to 01. Full-size rejection follows, with mathematical hint and projected challenge unchanged. Also toggle message byte 0 by XOR 1. The compound case has a second reason to reject. A verifier may report the same word for both. The source does not specify diagnostic precedence. Additional length plus all-zero content tests framing first in the observed client.
5. Use the scalar and two-nibble example in REPORT.md to disprove a binary UseHint output interpretation. Use the one-byte message and direct digest pair there to disprove origin recovery. The tag substitution is a counterexample only to treating merge as validation.
6. Given fixed 0, prepend no metadata and append one zero byte. The strict input fails framing even though the original prefix verifies. The permissive-length experiment distinguishes the rule with exactly one additional byte. Conversely, shifting a single byte between components at constant total length is invisible to length alone. A packed wire has no self-describing message boundary. The caller must preserve the intended field widths.

These are counterexamples to specific interpretations and coverage claims. No successful signature forgery, deployed failure, or cross-client consensus split is inferred.
