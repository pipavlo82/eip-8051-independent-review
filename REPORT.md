# EIP-8051 independent technical review
14 December 2026 · Public review · AI-assisted · Independent of the EIP authors

**Verdict — ITERATE.** The candidate is useful for cryptographic regression testing. Keep the 60 full-size negatives and the 16 framing tests in distinct groups. A consensus fixture for bad length needs an observable call result and charge. Select that rule before treating the files as a complete execution oracle.

The first decision is editorial. An adequately funded call with zero bytes currently has two plausible readings. They produce different caller state and different remaining gas. The second decision concerns coverage. Four signatures cleanly isolate a norm violation. None of the four tests equality at the bound. A verifier using an inclusive bound gave exactly the same decisions across the fixed corpus.

## Decision record

| Guarantee | Gate | Evidence and limit |
|---|---|---|
| Candidate identity and full parent diff | VERIFIED_SCOPED | Rebuilt both trees, verified all changed blobs and the full patch. GitHub reports an unsigned head. No authorship attestation inferred. |
| No change to the draft or previous four RSPs | VERIFIED_SCOPED | PR head, squash, upstream base and candidate agree on the EIP blob. The four files match the historical head. |
| Every negative specifies a numeric zero | REFUTED | 60 zero, 16 literal fail. The latter only exclude accepting the input. |
| Fixed positives and variable KAT verification | VERIFIED_SCOPED | 200 + 200 accepted independently by OpenSSL and dilithium-py. A separate algorithm trace agrees. Variable KATs exercise FIPS only. |
| Full-size negatives | VERIFIED_SCOPED | Both libraries rejected all 60. The independent trace and the embedded precompiles agreed. |
| Incorrect lengths | VERIFIED_SCOPED | 16/16 fail framing and produce no acceptance on either opcode in this implementation. The libraries have no precompile ABI. |
| Empty context, set and wire interoperability | VERIFIED_SCOPED | Both directions of the context control and both wrong-address vectors exercised. The precompile takes a 32-byte string with no origin tag. |
| FIPS 204 compliance in general | NOT_ESTABLISHED | Finite Algorithm 3/8 replay supports this profile. No module certification, key generation, fresh signing, entropy test, side-channel assessment or complete ACVP campaign. |
| Consistent hash and canonical hint with only norm failing in rows 13–14 | VERIFIED_SCOPED | Four independent final digest matches and four decisions changed when omitting the norm predicate in the review verifier. Signer provenance remains upstream reported. |
| Corpus determines strict versus inclusive norm | REFUTED | Inclusive mutant survives all 276 fixed-interface decisions. Dedicated predicate checks distinguish it. |
| Complete branch isolation for malformed hints | PARTIALLY_RESOLVED | Order and padding isolated. Duplicate replacement changes the decoded set. Count controls are also masked or uncomputable downstream. |
| Literal binary output of UseHint | REFUTED | Algorithm 40 returns adjusted high bits. Scalar witness below. The hint supplied to it is binary. |
| FIPS byte order and final encoding wording | PARTIALLY_RESOLVED | FIPS reference and vectors determine the bytes. Specify opaque byte strings and explicit w1Encode in the pseudocode. |
| EIP-7932 origin recovery or authorization from the message alone | REFUTED | The normalization function is many-to-one across length classes. Application authorization is independently NOT_ESTABLISHED. |
| One execution-level implementation | VERIFIED_SCOPED | 644 in-memory EVM executions with the actual two Creditcoin draft routines and local runtime bindings. |
| Unique normative wrong-length output, returndata, flag and gas | NOT_ESTABLISHED | The draft lacks the mapping. A successful zero-word control differs from the observed error. |
| Cross-client Ethereum consensus, deployed addresses and full Creditcoin runtime | NOT_ESTABLISHED | No matching independent Ethereum client pair established. No live chain, pallet runtime or Wasm node executed. |
| Nominal operation counts | VERIFIED_SCOPED | Computed on the 200 fixed positives. No universal work bound inferred. |
| Worst-case gas adequacy, common client pricing and mathematical security | NOT_ESTABLISHED | Pricing is provisional. The exercise cannot prove a hardness assumption or validate a reference timing study. |
| Exact author generator/checker provenance | NOT_ESTABLISHED | The candidate changes only documentation and two data files. No matching generator, modified signer or checker source is supplied there. |

## What was reviewed

The [candidate commit](https://github.com/siriusthemaster/EIPs/commit/1e8acb5d38ba359f61a5bb3e3a7d56242ddf3b20) is one commit over [ethereum/EIPs](https://github.com/ethereum/EIPs/tree/b65a019600003b4dd7e8a4b39bc7961f7edecd95). At acquisition the candidate's only parent matched the observed upstream master tip. The comparison uses that parent. The [canonical page](https://eips.ethereum.org/EIPS/eip-8051) is a Draft, independent of the proposed additions. The source of record here is the [pinned Markdown](https://github.com/ethereum/EIPs/blob/b65a019600003b4dd7e8a4b39bc7961f7edecd95/EIPS/eip-8051.md). A PR search, commit associations and discussion establish a branch proposal at the snapshot. No author approval of the new fixtures or of either length policy was observed.

| Object | Identifier |
|---|---|
| Head | 1e8acb5d38ba359f61a5bb3e3a7d56242ddf3b20 |
| Head tree | 2b65201e1c9a7c255a313e14892f3104a97ab1a5 |
| Sole parent / merge base | b65a019600003b4dd7e8a4b39bc7961f7edecd95 |
| Parent tree | 2ee118f4a18f9c0b8d20579ea9ace336c7f57f05 |
| PR #12883 head | a14856ad5022f7845f103e413bf4f2681bbcfa54 |
| Squash | bdec619add117cc7d79d21a0d6551216016b4104 |
| EIP blob | 356efb5aa47a153440e4c3044ee3f0c4e53740ba |
| Patch SHA-256 | 0780f76045b89ff6b8da5430799bd6b8fcf4694e8cce4bcc2a5f6c3a91905779 |

Git comparisons agree on +710/−0, of which 16 lines extend README and 347 lines belong to each new file. The initial branch-named download is only acquisition material. Its ZIP comment equals the commit, all relevant blob IDs were recomputed and both recursive tree listings were rebuilt with Git mode and ordering rules. The full mail patch is preserved. No branch checkout or new repository is needed. See [pins](pins.json), [history](history.json), [chronology](DISCUSSION.md) and [reproduction](REPRODUCE.md).

## Independent replay

OpenSSL 3.5.6, through its native pkeyutl verifier, loaded each public key as DER SubjectPublicKeyInfo using the correct NIST OID. dilithium-py 1.5.1 supplied a separately implemented ML-DSA algorithm. Sharing SHAKE primitives would not make these the same signature implementation. The Python trace independently constructs the transforms and polynomials without importing either ML-DSA implementation. It uses hashlib for SHAKE. The Rust precompile uses libcrux-ml-dsa 0.0.10 portable. The independent counts do not multiply a shared input parser into independent parsers.

There were 470 verification invocations per external backend. Beyond 460 corpus checks, ten controls cover context in each direction, truncated and extended signatures and the first variable signature over only its 32-byte prefix for both sets. OpenSSL must return a recognized verification success or verification failure diagnostic. Harness exceptions are separate. All four paired KAT files have 100 ordered entries each. The seed, secret and public key and 32-byte prefix paired correctly at all 200 indices in the original inputs. No secret fields are needed for verification. This checks byte relationships and signatures without reproducing the reported DRBG or signer.

Wire layout for 65 is message [0,32), signature [32,3341), key [3341,5293). For 87 the latter ranges are [32,4659) and [4659,7251). Signature internals have 48/64 challenge bytes, 3200/4480 packed response bytes and 61/83 hint bytes. Keys have 32 bytes of rho followed by 1920/2560 packed bytes. Preserve the FIPS packing within each field. KAT sm is signature then message. No ABI offsets, selector or length prefix belong in the raw input.

Verification uses pure ML-DSA with M′ = 00 00 || M, tr = SHAKE256(pk,64) and μ = SHAKE256(tr || M′,64). A 32-byte digest supplied as M remains a pure-mode message. HashML-DSA uses a different representative with prehash identification. No HashML-DSA positive signature was supplied or generated. Omitting the pure prefix changed every fixed positive. Negative 37 verifies under context byte 61 hex and fails under empty context for each set. Parameter selection is by address. Row 22 is byte-for-byte a valid opposite-set input.

The independent computation decodes 20-bit response values and 10-bit key values, repacks them, checks cumulative counts, strict per-polynomial ordering and zero padding, expands A with SHAKE128, samples the challenge, performs NTT arithmetic modulo 8380417, applies UseHint and hashes μ concatenated with packed w1. For ill-formed hints the FIPS result is rejection. Any diagnostic recomputation using a set projection is flagged separately. See [test coverage](COVERAGE.md).

## The four decisive signatures

Zero-based positions are (polynomial, coefficient). Absolute values must be strictly smaller than B = 524288 − β.

| Set / negative ID | Source | B | All offending coefficients | Maximum excess | Canonical h / recomputed challenge |
|---|---:|---:|---|---:|---|
| 65 / 13 | 1 | 524092 | (3,48) −524168 | 76 | yes / equal |
| 65 / 14 | 2 | 524092 | (0,94) −524143 and (2,57) −524179 | 87 | yes / equal |
| 87 / 13 | 1 | 524168 | (2,149) +524219 | 51 | yes / equal |
| 87 / 14 | 2 | 524168 | (0,193) +524177 | 9 | yes / equal |

These rows match their source message and public key. The checked mathematical predicate has exactly one failed obligation in each row. Row 65/14 has two failures within that obligation. A fixed-length field cannot establish the process that generated it. This finding does not authenticate the modified signer. The direct edits in 9–12 have an additional digest mismatch, including both equality signs in 9–10. A verifier returning the expected answer there can still use the wrong comparator.

## Normative findings and next decisions

1. Specify a funded wrong-length call as an exact tuple. My proposed wording and a second possible policy are in [EVM analysis](EVM.md). After a decision, separate fields should encode status, return bytes, forwarded budget and charge. Keep the present fail rows as interim non-acceptance cases.
2. Clarify that Algorithm 40 receives a bit and returns a high component in 0…15 for these parameter sets. With h=1 and r=523777, the high part is 1 and the low part is 1, so UseHint returns 2. This refutes a literal binary-output reading of the hints paragraph. Distinguish the binary hint vector from w′. Algorithm 8 hashes w1Encode(w′). For the leading pair [2,0] that means byte 02, while one octet per coefficient would start 02 00. State explicitly that big-endian describes the 32-byte result word. Keep message, signature and key as opaque FIPS byte strings. No disagreement was observed among the tested implementations.
3. Add predicate tests for ±B and ±(B−1) on both sets. Separate unit expectations from end-to-end signatures. A positive or negative fixture with a matching final digest at the exact disputed boundary would strengthen the latter. Reset the order comparison at each new polynomial. Include positive empty lists, full capacity and a nonzero interior padding control.
4. Specify the consensus treatment of optional sampler limits. Choose a shared deterministic rule or require identical output independent of implementation strategy. The finite results do not decide this question.
5. Keep the EIP-7932 tag and validation phase explicit. For a one-byte payload 00, Keccak-256 gives bc36789e7a1e281436464229828f817d6612f7b477d66591ff96a9e064bcc98a. Supplying those 32 bytes directly yields the same effective message. This is ordinary normalization. For the hashable and direct paths the incremental gas differs by 36. A consuming application that distinguishes the origins must bind purpose, representation and domain before signing. A zero-length mathematical example falls outside the pinned sigrecover wrapper, which requires a nonempty suffix. Replacing the first byte of a detached 65 container with 13 hex preserves its length. Merge concatenation alone succeeds by construction, while 65 validation rejects its tag and 87 validation rejects its size. The pinned wrapper invokes validation before verification. No deployed authorization finding follows.

## Boundaries

Read the [execution and pricing analysis](EVM.md) separately from the [discussion and changes](DISCUSSION.md). This review recommends iteration on the specification and fixtures. The evidence supports retaining the cryptographic cases. There is no recommendation to activate a precompile, select final gas or claim deployed consensus. The [additional semantic experiment](TOOLS.md) checks how a caller observes the two length policies.
