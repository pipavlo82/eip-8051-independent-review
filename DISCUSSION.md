# Chronology and closure matrix

Read the [public Discourse thread](https://ethereum-magicians.org/t/eip-8051-ml-dsa-verification/25857) through post 18, dated 2026-12-14 19:07:52 UTC. The web index ended at 17. The live JSON stream contained 18 IDs matching all 18 returned posts, in order. [forum.json](forum.json) records UTC timestamps, replies, IDs, stable links and hashes of the observed rendered bodies. Only public content visible at collection is covered. Each row below is a review summary.

## All thread posts

| Date UTC / post | Origin and question | Reply or change | Independent evidence and disposition |
|---|---|---|---|
| 2025-10-17 [1](https://ethereum-magicians.org/t/25857/1) simonmasson | Two variants, 4500 estimate, 7932 and KAT alignment | 12 replaces both legacy interfaces | Original draft and current blob differ. Historical only. |
| Oct 22 [2](https://ethereum-magicians.org/t/25857/2) SirSpudlington | Return the key, move algorithm definition, distinguish tag from signature fields. Quoted example references Falcon. | 3 and November edit | 017fbe76 changes return and placement. Current wrapper verified by inspection. |
| Nov 1 [3](https://ethereum-magicians.org/t/25857/3) simonmasson | Reports implementing those changes | 017fbe76 | Both old branches return pubkey in the revised source. VERIFIED_SCOPED. |
| Dec 29 [4](https://ethereum-magicians.org/t/25857/4) SirSpudlington | Undefined lookup and separate 8052 name issue | 6 acknowledges name problem. 12 carries the key. | Lookup absent from current 8051. Separate 8052 issue outside scope. |
| 2026-01-04 [5](https://ethereum-magicians.org/t/25857/5) **pipavlo82** | Which surface does 4500 cover and what is the canonical benchmark ABI? | 6 calls it approximate. 12 specifies wire and revised relative costs. | Layout checked. Hardware calibration open. PARTIALLY_RESOLVED. |
| Jan 30 [6](https://ethereum-magicians.org/t/25857/6) simonmasson | Acknowledges estimation and welcomes an interface update | Later #12883 | Historical 4500 no longer applicable. |
| May 22 [7](https://ethereum-magicians.org/t/25857/7) ruhil6789 | Offers PQ-JWT integration and library tests | 9–12 | Upstream tooling claims only. NOT_ESTABLISHED for JWT interoperability. |
| May 22 [8](https://ethereum-magicians.org/t/25857/8) ruhil6789 | Pings both authors | 12 later comments on pure signing | No separate normative obligation. |
| May 25 [9](https://ethereum-magicians.org/t/25857/9) **pipavlo82** | Separates off-chain tooling and on-chain verification costs | 10 invites feedback | Separate evidence surfaces retained. |
| May 25 [10](https://ethereum-magicians.org/t/25857/10) ruhil6789 | Asks how to align the signer | 11 | No protocol amendment in this post. |
| May 25 [11](https://ethereum-magicians.org/t/25857/11) **pipavlo82** | Requests explicit sets, IDs, hashing, domain binding and wire mapping | 12 addresses Pavlo directly and points to fixed KATs | IDs, wire and mode verified. Application domain remains external. PARTIALLY_RESOLVED. |
| Dec 10 [12](https://ethereum-magicians.org/t/25857/12) rdubois-crypto | New profile, provisional addresses, fixed input, rationale and 8355 convergence | PR #12883 merged shortly after | 400 positives checked. Signer regeneration and security rationale have separate limits. |
| Dec 10 [13](https://ethereum-magicians.org/t/25857/13) rdubois-crypto | Solidity costs, Kohaku, hardware UX and formal methods | No proof artifact or matching client benchmark attached here | NOT_ESTABLISHED for proof, deployed path or AA cost. |
| Dec 10 [14](https://ethereum-magicians.org/t/25857/14) SirSpudlington | Integration favorable, raises hashing on PR | Inline r4879319075 | Hashing remains. No edit adopting raw variable input. |
| Dec 10 [15](https://ethereum-magicians.org/t/25857/15) **pipavlo82** | Review of a14856ad, 200 fixed, four variable, six controls, normalization equivalence and three convergence questions | 16–18 extend negative coverage. No author resolution of origins or failure observed | Historical archive rehashed. New 400-row replay and EVM fixture extend scope. PARTIALLY_RESOLVED. |
| Dec 11 [16](https://ethereum-magicians.org/t/25857/16) siriusthemaster | Reports Noble 0.5.4, 400 verifications and flips, requests negatives | 17 agrees. 18 supplies branch. | Positive verification matches. The reported 400-flip campaign was not reproduced. |
| Dec 11 [17](https://ethereum-magicians.org/t/25857/17) **pipavlo82** | Supports malformed hints, norm and length conformance rows | 18 replies directly | The candidate covers those classes. Strict boundary and EVM oracle remain open. PARTIALLY_RESOLVED. |
| Dec 14 [18](https://ethereum-magicians.org/t/25857/18) siriusthemaster | Proposes two files, describes signer change and asks authors about fail and opening a PR | No later visible reply at capture | Labels are 60 plus 16. IDs 13–14 isolate norm. ID 34 fills the signature with FF, not the entire wire. Whole-wire FF is tested separately. |

The five Pavlo posts are 5, 9, 11, 15 and 17. Post 15 is the numerical independent review. Earlier related project links are background. No pipavlo82 review, general comment or inline comment was found among the eleven GitHub PRs inspected. An additional ethereum/EIPs search for 8051 involving pipavlo82 returned zero. No conclusion about unpublished correspondence.

## Git and normative changes

[prs.json](prs.json) lists all returned PR commits, general comments, inline discussions, reviews, authors, links and body digests. Count checks used the PR metadata. [early.json](early.json) includes the decisive pre-merge lines. [history.json](history.json) maps all eight upstream path revisions and all three #12883 commits to source snapshots under source/. SHA prefixes below resolve there or in the two companion files. [GitHub PR index](https://github.com/ethereum/EIPs/pulls?q=is%3Apr+8051+in%3Atitle).

| Event | Finding, response and exact change | Present significance |
|---|---|---|
| 2025-10-15 88073e38, [#10557](https://github.com/ethereum/EIPs/pull/10557) | Initial eip-dilithium.md already has zero on algorithm failure and separately lists length and insufficient gas twice. Oct 20 ad2f185f changes bullet markers. | The ambiguity predates the new data. |
| Oct–Dec #10557 | abcoathup assigns number and discussion. g11tech, SamWilsn and rdubois-crypto discuss reducing code and vectors. 017fbe76 moves 7932 and returns keys. simonmasson removes Python, later 0be57375 removes Solidity. Editors request asset links and requires. | 66 PR commits and twelve inline records. At 31e6ab01 and merge 108c8f7f the failure split persists. |
| Dec 18 [#10950](https://github.com/ethereum/EIPs/pull/10950) | Author approval. 45e0aedd changes legacy MAX_SIZE 2420 and checks 699 to 2441. | Superseded by typed containers. |
| 2026-01-07 [#11023](https://github.com/ethereum/EIPs/pull/11023), [#11037](https://github.com/ethereum/EIPs/pull/11037) | 240f7f52 edits language. 9221fa15 replaces undefined m with message in two formulas. | Lookup and length policy unchanged then. |
| Feb 6 [#11257](https://github.com/ethereum/EIPs/pull/11257), [#11258](https://github.com/ethereum/EIPs/pull/11258) | simonmasson prefers the other naming direction. #11257 closed unmerged. 27647e64 aligns the table. | No ABI failure mapping. |
| Feb 6 [#11049](https://github.com/ethereum/EIPs/pull/11049), [#11040](https://github.com/ethereum/EIPs/pull/11040) | c88d38fa links 7932. 1ccf659d defines legacy β = 78. | Legacy figure inapplicable to 65/87. |
| Open [#11034](https://github.com/ethereum/EIPs/pull/11034) and Dec 7 [#12856](https://github.com/ethereum/EIPs/pull/12856) | First concerns grammar across three proposals. akrusz identifies the old 32-byte tr and proposes a 20544-byte expanded key. | Current text already says follow. The new profile recomputes 64-byte tr from the encoded pk. Neither open PR supplies a current length rule. |
| Dec 9 [#12883](https://github.com/ethereum/EIPs/pull/12883) | 765ebd4e deletes legacy vectors while text remains at 1ccf659d's blob. 3eee3cca introduces both new sets, four files, updated gas, shared errors and removes the old raw field-element error. a14856ad adjusts rationale and moves derivation out of scope. | Recomputed blobs and diffs distinguish three similarly titled commits. The two legacy RSPs concern removed profiles and are outside this profile replay. |
| Dec 10 review and merge | [Sirius](https://github.com/ethereum/EIPs/pull/12883#issuecomment-7583783108) reports Noble 0.8.0 keygen, sign, verify and tamper results. [Author](https://github.com/ethereum/EIPs/pull/12883#issuecomment-7590649967) explains deletions and requests script. [SirSpudlington](https://github.com/ethereum/EIPs/pull/12883#discussion_r4879319075) suggests dropping hashing. Bot approves and squashes bdec619a at 21:16 UTC. | The hash branch remains. No script in observed replies. Noble version on the later forum differs. Bot approval supplies no independent cryptographic assurance. |
| Dec 11–14 | [Creditcoin #1745](https://github.com/gluwa/creditcoin3/pull/1745) draft implements exceptional length. Candidate 1e8acb5d adds data and README only. | No linked upstream candidate PR or commit comments found. 90057c79, despite a misleading index label, changes 8425 paths only. |

## Continuity with the December review

The [earlier review](https://ethereum-magicians.org/t/25857/15) covered 200 fixed messages, four variable messages and six negative controls. This review extends the variable set to 200, isolates four norm violations and adds a local EVM fixture. It keeps the application domain and cost questions open. Prior private archives remain separate.
