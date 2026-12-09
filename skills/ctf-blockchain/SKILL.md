---
name: ctf-blockchain
description: Audits EVM/Solidity/Vyper, Solana, Move, CosmWasm, NEAR, Substrate, TON, Cairo, and Bitcoin CTF challenges using Foundry, Hardhat, Slither, Aderyn, Halmos, Echidna, hevm, Heimdall-rs, solana-cli, Anchor, Bankrun, bitcoin-cli, and Dedaub/Tenderly/mempool.space.
license: MIT
compatibility: foundry (forge, cast, anvil, chisel), python3 >= 3.10; optional hardhat, solc, vyper, slither, aderyn, mythril, halmos, echidna, medusa, hevm, heimdall, web3.py, solana-cli, anchor, sui, aptos, starkli, bitcoin-cli, bitcoinlib.
metadata:
  category: blockchain
  version: "1.4.0"
  upstream: "clean-room (awesome-ctf, 2026 Web3 CTF benchmark & CTF Tooling Atlas)"
---

# CTF Blockchain & Smart Contract Analysis

Audit EVM smart contracts, unverified bytecode, local Anvil/Hardhat forks, and multi-chain targets (Solana, Move, CosmWasm, NEAR, Substrate, TON, Cairo, Bitcoin) deterministically in authorized CTF environments.

## Step 1 — Contract, Bytecode & Chain Intake

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
cast chain-id --rpc-url "$RPC_URL"
cast call <setup-addr> "isSolved()(bool)" --rpc-url "$RPC_URL"
cast storage <contract-addr> 0 --rpc-url "$RPC_URL"
forge inspect <ContractName> storageLayout
```

- **Unverified bytecode:** Fetch runtime code with `cast code <addr> --rpc-url "$RPC_URL"` and decompile locally via **`heimdall decompile`** (`heimdall-rs`) or inspect via **Dedaub** and **OpenChain / 4byte**.
- **Compiler & fork parity:** Pin exact `solc`/`vyper` versions, optimizer runs, and EVM hardfork before tracing reverts.

## Step 2 — Route by Web3 Competition Scenario

| Scenario | Local & Online Tools | Reference Guide |
| :--- | :--- | :--- |
| EVM storage layout, ABI decoding, local forks, static/symbolic/property auditing | `Foundry` (`forge`/`cast`/`anvil`/`chisel`), `Hardhat`/`Truffle`/`Ganache`/`Brownie`/`Ape`, `solc`/`vyper`, `Slither`, `Aderyn`, `4naly3er`, `Halmos`, `hevm`, `Echidna`, `Medusa`, `Mythril`, `Oyente`/`Securify`, **Remix IDE** | [references/evm-audit-and-storage.md](references/evm-audit-and-storage.md) |
| Unverified bytecode, tx traces, DeFi/AMM/ERC-4626/proxy/EIP-712/bridge/ZK audits | `heimdall-rs`, `cast run --trace`, **Dedaub**, **Tenderly**, **Phalcon**, **OpenChain**, `web3.py`/`ethers.js`/`viem`, **SWC Registry**, **Solodit** | [references/defi-bytecode-and-multichain.md](references/defi-bytecode-and-multichain.md) |
| Non-EVM & Bitcoin: Solana, Move, CosmWasm, NEAR, Substrate, TON, Cairo, zkSync, BTC | `solana-cli`/`Anchor`/`Bankrun`, `aptos`/`sui`/`Move Prover`, `cosmwasm`, `near-cli`, `substrate`, `toncli`, `scarb`/`starkli`, `zksync-cli`, `bitcoin-cli`/`Electrum`/`bitcoinlib`, **mempool.space**/**OXT** | [references/defi-bytecode-and-multichain.md](references/defi-bytecode-and-multichain.md) |

## Step 3 — Fork-First Verification & Mitigation

- Validate every state transition on a local `anvil --fork-url "$RPC_URL"` fork via `forge test -vvv` before interacting with the live challenge RPC.
- Document the exact broken invariant and canonical fix (`ReentrancyGuard`, CEI ordering, `SafeERC20`, TWAP oracles, EIP-712 domain separation, OpenZeppelin UUPS storage gaps, Solana signer/owner/PDA checks).

## References

- [references/evm-audit-and-storage.md](references/evm-audit-and-storage.md) — EVM storage math, Foundry/Hardhat commands, and `Slither`/`Halmos`/`hevm`/`Echidna` invariant checks.
- [references/defi-bytecode-and-multichain.md](references/defi-bytecode-and-multichain.md) — `heimdall-rs`/Dedaub bytecode reversing, DeFi bug taxonomy, and Solana/Move/CosmWasm/Cairo/Bitcoin audit checklists.
