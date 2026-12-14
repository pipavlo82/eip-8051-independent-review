# Reproduce the review

Use a clean checkout or an extracted release. Keep outputs in a new sibling directory. On Windows use a short path, for example C:/work/8051. Run the commands at the repository root. No chain, signer, wallet or RPC service is needed.

## Environment

Tested on Windows x86-64 with CPython 3.12.10, dilithium-py 1.5.1, PyCryptodome 4.7.0 (Keccak for 7932), OpenSSL 3.5.6 packaged with Git for Windows, Rust/Cargo 1.97.1 MSVC and the native linker. The additional semantic run uses Bun 1.3.14 and Python. Its 21 pinned files, including license texts, are under checks/vendor. No JavaScript package installation is required. See results/dependencies.json for local executable, libcrypto and Python file hashes, results/build.json for compiler and binary provenance, evm/Cargo.lock for the exact fixture resolution and registry checksums, evm/upstream.json for external source pins. Source and reviewer scripts are also individually hashed in SHA256SUMS. The cached Cargo registry and installed tools are prerequisites. No toolchain or binary is distributed. Recompiled executable hashes and compiler timing can vary.

Run in the extracted root. To prepare an otherwise empty environment, install the pinned tools and prefetch locked dependencies with network access. A preconfigured machine can skip this block.

~~~powershell
python -m venv ../review-env
& ../review-env/Scripts/python.exe -B -m pip install dilithium-py==1.5.1 pycryptodome==4.7.0
cargo fetch --locked --manifest-path evm/Cargo.toml
~~~

Use the intended Python interpreter for both steps below. The original run used an existing environment with those versions. The Windows fallback for OpenSSL is C:/Program Files/Git/usr/bin/openssl.exe. Set OPENSSL_BIN to the intended binary if another installation is on PATH.

~~~powershell
$env:OPENSSL_BIN = 'C:/Program Files/Git/usr/bin/openssl.exe'
python -B -X utf8 verify.py
python -B -X utf8 replay.py ../replayed
python -I -B checks/run.py ../replayed/evm.json ../replayed/semantic.json
python -B -X utf8 verify.py
~~~

Or replace python with & ../review-env/Scripts/python.exe for the new environment. Use a fresh sibling output name each time. verify.py performs integrity checks only. replay.py launches both independent verifiers, recomputes the FIPS traces, builds the Rust fixture using cargo build -j 4 --locked --offline with a fresh temporary target, executes the EVM matrix, runs 18 physical source mutations and 30 predicate controls and checks the trees, patch and witnesses. The Rust executable reads bytecode and calldata from standard input in memory. calls.py creates every input and checks all six output words. Results go outside the evidence directory. The compare step matches eleven JSON products and ignores only provider stderr in backend.json because thread-dependent error prefixes may vary. It retains raw stderr, compile log and separate build/dependency fingerprints for inspection. No Python assert is required for the technical gates.

For the four-tool comparison alone, run `python -I -B checks/run.py results/evm.json ../semantic.json`. It uses the recorded EVM observations. The full sequence above instead reads fresh execution results. Both paths check against checks/observed.json. The manifest includes all repository files except itself and Git administrative metadata.

For diagnosis with a new sibling output directory and standalone Rust target, the individual commands are as follows.

~~~powershell
python -B -X utf8 backends.py ../diagnostic
python -B -X utf8 trace.py ../diagnostic
python -B -X utf8 mutate.py ../diagnostic
cargo build --locked --offline --manifest-path evm/Cargo.toml --target-dir ../rust-target -j 4
python -B -X utf8 calls.py ../diagnostic ../rust-target/debug/eip8051-local.exe
python -B -X utf8 supplement.py ../diagnostic
~~~

## Source acquisition and privacy

The optional online check was run independently on all six original files. It uses the exact candidate SHA only, verifies original SHA-256 values, removes seed and sk lines in memory for the four positive files and matches each packaged verification copy. The original positive digests apply to upstream RSPs. Manifest digests apply to the public projections. Negative files and branch.patch are byte-exact. The Git format-patch and commit headers retain the contributor’s public GitHub no-reply address. Source snapshots keep upstream attribution. No private signing keys, local profiles or authentication data are required.

~~~powershell
python -B -X utf8 check_originals.py
gh api repos/siriusthemaster/EIPs/git/commits/1e8acb5d38ba359f61a5bb3e3a7d56242ddf3b20 --jq '[.tree.sha,.parents[].sha]'
gh api repos/siriusthemaster/EIPs/compare/b65a019600003b4dd7e8a4b39bc7961f7edecd95...1e8acb5d38ba359f61a5bb3e3a7d56242ddf3b20 --jq '.files[]|[.filename,.sha,.additions,.deletions]'
gh api 'repos/ethereum/EIPs/commits?path=EIPS/eip-8051.md&sha=b65a019600003b4dd7e8a4b39bc7961f7edecd95&per_page=100' --jq '.[].sha'
~~~

git-leaves.json contains the two Git tree inventories reduced to mode, name and object ID. The technical replay rebuilds all tree levels and reconstructs each changed blob from the patch. It also hashes the reconstructed unsigned candidate commit body and checks its tree and parent lines. Run git hash-object -t commit source/head.commit for a separate check of the candidate ID. The parent commit's tree association comes from GitHub metadata. No independent cryptographic attestation of the author is claimed.

For the public discussion the source was https://ethereum-magicians.org/t/25857.json and its post_stream.stream array. For every number in prs.json the GitHub API reads were pulls/{number}, pulls/{number}/commits, issues/{number}/comments, pulls/{number}/comments and pulls/{number}/reviews in ethereum/EIPs, per_page=100 on lists. Those public records are mutable. URLs and body fingerprints refer to the snapshot, with summaries in DISCUSSION.md. They are not fetched in the offline run. Additional searches were repo:ethereum/EIPs 8051 in:title, repo:ethereum/EIPs involves:pipavlo82 "8051", issue search "EIP-8051" "precompile" in:title,body, repository search "EIP-8051" in:name,description,readme and code search "VERIFY_MLDSA65". Exact narrower queries are in focused-search.json.

KAT generation by PQCgenKAT_sign, modified Noble signing, Noble 0.5.4 and OpenSSL 3.5.10 checks are attributed to the upstream material. The separate PR comment names Noble 0.8.0. Their exact generator and checker sources, dependencies and digests were unavailable. No claim is made that the runs can be reconstructed from those version strings.

Initial harness errors and their corrected classifications are documented in COVERAGE.md. The source chronology and search counts are observations at the review cutoff. Replay checks the frozen data without re-querying mutable discussions.
