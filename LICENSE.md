# Source terms and attribution

This repository collects independent research and separately licensed source material. No new blanket license is assigned to the collection. The original review text and reviewer-written code remain with their rights holders.

| Material | Source and terms |
|---|---|
| EIP text, Git patch and test inputs under source/ | [ethereum/EIPs](https://github.com/ethereum/EIPs/tree/b65a019600003b4dd7e8a4b39bc7961f7edecd95) and [Sirius's proposed additions](https://github.com/siriusthemaster/EIPs/commit/1e8acb5d38ba359f61a5bb3e3a7d56242ddf3b20). [CC0 text](source/LICENSE.md). The positive projections omit seed and secret key lines. Snapshot links in the original documents reflect their upstream paths. |
| evm/credit.rs and evm/manifest.toml | [Creditcoin](https://github.com/gluwa/creditcoin3/tree/0d8a7a87a928319b3b980c7fb0e5fdd28165396d/precompiles/pq-signatures), [Unlicense](evm/credit.LICENSE). The linked upstream Solidity example carries its own MIT identifier. |
| evm/engine | [rust-ethereum/evm](https://github.com/rust-ethereum/evm/tree/16b84c10b080cc9efa2e855c5b959cef5bd4ec0a). [Apache 2.0](evm/engine/LICENSE). Selected source tree, unrelated workspace examples omitted. |
| checks/vendor/cr | Crystal Receipt TSEI implementation. [Apache 2.0](checks/vendor/cr/LICENSE). |
| checks/vendor/rv | Recomputable Verification Receipts. [Apache 2.0](checks/vendor/rv/LICENSE). |
| checks/vendor/prf | Protected Relation Fixtures. [MIT](checks/vendor/prf/LICENSE). |
| checks/vendor/abi | Trustless AI Semantic ABI. [Apache 2.0](checks/vendor/abi/LICENSE). |

See [exact tool sources](checks/pins.json), [EVM sources](evm/upstream.json) and [Cargo package checksums](evm/Cargo.lock). Public forum and GitHub references identify their original authors. Their inclusion carries no endorsement.
