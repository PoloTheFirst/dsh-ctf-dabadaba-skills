# DeFi Protocols, Unverified Bytecode & Multi-Chain Audits

## Unverified EVM Bytecode & Trace Inspection

```bash
# Decompile & reconstruct ABI/CFG locally with heimdall-rs
heimdall decompile <addr-or-hex> -r "$RPC_URL" -o ./decompiled
heimdall cfg <addr-or-hex> -r "$RPC_URL"

# Replay and trace a transaction opcode-by-opcode with Foundry
cast run <tx-hash> --rpc-url "$RPC_URL" --trace
cast 4byte <0x-selector>
```

- **Online Web3 analysis portals:** **Dedaub Contract Library** (bytecode decompiler), **Tenderly** & **Phalcon Explorer** (call traces, state diffs, gas/balance changes), **OpenChain (`openchain.xyz`)** (4-byte function/event signature lookup), and **Etherscan/Blockscout**.

## High-Yield DeFi & Protocol Audit Patterns

- **ERC-4626 / Vaults:** First-depositor share inflation (`totalSupply == 0` rounding), donation-based exchange-rate skew.
- **Oracles & AMMs:** Spot-price reads from single-block reserves vs. TWAP/Chainlink staleness (`updatedAt`/`roundId` checks).
- **Proxies & Upgrades:** Uninitialized implementation contracts, storage slot clashes (`EIP-1967`), `delegatecall` context confusion.
- **Signatures & Meta-Tx:** Missing `nonce`/`chainId`/`verifyingContract` (EIP-712), `ecrecover` returning `address(0)` on malformed signatures, signature malleability (`s` upper half).

## Non-EVM Smart Contract CTFs

- **Solana (Rust / Anchor / sBPF):** Check missing `Signer` verification, missing `Owner` program checks on passed accounts, PDA seed/bump canonicalization, and integer overflow/account closing revival bugs.
- **Move (Sui / Aptos):** Audit shared-object access controls, hot-potato receipt invariants, capability object leaks, and `public(friend)` visibility.
- **Cairo (Starknet):** Check felt252 modular wrap-around vs. `u256` comparisons, L1-to-L2 message handler caller checks, and storage slot collisions.

## Extended Multi-Chain & Bitcoin Audit Tooling (Atlas §14.2)

- **Solana:** `solana-cli`, `Anchor`, `solana-test-validator`, `Bankrun` (fast local Solana runtime testing), `Solana Playground` — always verify signer checks, account ownership, PDA bump/seed canonicalization, and CPI privilege propagation.
- **Move (Aptos / Sui):** `aptos`, `sui`, `Move Prover` (formal verification of resource invariants and capability leaks).
- **Additional L1/L2 ecosystems:** `CosmWasm` (`cargo-contract`/`wasmd`), `NEAR` (`near-cli`/`near-sdk`), `Substrate`/`Polkadot` (`polkadot-js`/`subxt`), `TON` (`toncli`/`func`/`fift`), `zkSync`/`zkEVM` (`foundry-zksync`/`hardhat-zksync`).
- **Bitcoin & UTXO inspection:** `bitcoin-cli`, `Electrum`, `bitcoinlib`, `rust-bitcoin`, `bitcoinjs-lib`, and explorers (**mempool.space**, **Blockstream Explorer**, **OXT**) — inspect ScriptPubKey/ScriptSig/Witness opcodes, `SIGHASH` flags, timelocks (`CLTV`/`CSV`), and ECDSA nonce reuse.
