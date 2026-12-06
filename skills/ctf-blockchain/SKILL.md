---
name: ctf-blockchain
description: Audits EVM and Solidity smart contract CTF challenges using Foundry (cast, forge, anvil), Slither, and Halmos to inspect storage slots, ABI invariants, access controls, and accounting bugs. Use for Web3 or smart contract CTF tasks.
license: MIT
compatibility: foundry (forge, cast, anvil), python3 >= 3.10; optional slither and halmos.
metadata:
  category: blockchain
  version: "1.1.0"
  upstream: "clean-room (2026 CTF benchmark)"
---

# CTF Blockchain & Smart Contract Analysis

Audit EVM smart contracts, local Anvil/Foundry forks, ABI interfaces, and on-chain storage state cleanly and deterministically.

## Step 1 — Contract & Chain Intake

1. Inspect Solidity compiler version (`pragma solidity`), imported libraries, deployment script (`Setup.sol`), and win predicate (`isSolved()`).
2. Read live state cleanly on the authorized challenge RPC with Foundry `cast`:
   ```bash
   cast chain-id --rpc-url "$RPC_URL"
   cast call <setup-addr> "isSolved()(bool)" --rpc-url "$RPC_URL"
   cast storage <contract-addr> 0 --rpc-url "$RPC_URL"
   forge inspect <ContractName> storageLayout
   ```

## Step 2 — Static & Invariant Audit

Load [references/evm-audit-and-storage.md](references/evm-audit-and-storage.md) and run static analysis before simulating transactions:

```bash
slither . --exclude-dependencies
forge test -vvv
```

Audit the highest-yield smart contract flaw classes:
- **Access Control & Initialization:** Missing `onlyOwner` / role checks, uninitialized proxy `initialize()`, `tx.origin` authentication confusion, or unchecked `delegatecall` context.
- **State Ordering & Reentrancy:** External calls before state updates (violating Checks-Effects-Interactions), cross-function or read-only reentrancy.
- **Accounting, Precision & Oracles:** Rounding truncation (division before multiplication), ERC-4626 share inflation / first-depositor edge cases, spot-price AMM oracle reliance, unchecked ERC-20 return values or fee-on-transfer tokens.
- **Storage & Cryptography:** Proxy storage-slot collisions, `abi.encodePacked` hash collisions, missing nonce/chainId replay protection (EIP-712), and weak on-chain randomness (`block.timestamp`/`blockhash`).

## Step 3 — Local Fork Verification & Mitigation

- Always reproduce and verify state transitions on a local `anvil --fork-url "$RPC_URL"` instance before sending any transaction to the challenge endpoint.
- Summarize the broken invariant alongside the canonical Solidity fix (`ReentrancyGuard`, CEI ordering, OpenZeppelin `Ownable`/`SafeERC20`, TWAP oracle, EIP-712 domain separator).

## References

- [references/evm-audit-and-storage.md](references/evm-audit-and-storage.md) — EVM storage-slot calculations, `cast`/`forge` inspection commands, and invariant checklists.
