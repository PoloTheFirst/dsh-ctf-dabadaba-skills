# EVM Storage Layout, Foundry Inspection & Invariants

## Essential `cast` & `forge` Commands

```bash
# Inspect ABI, selectors, and storage slots locally
forge inspect TargetContract storageLayout
forge inspect TargetContract methods

# Decode calldata or query contract state on authorized challenge RPC
cast 4byte-decode <calldata>
cast storage <addr> <slot> --rpc-url "$RPC_URL"
cast index address <key-addr> <mapping-slot>   # compute mapping(address => T) slot

# Spin up an isolated local fork for deterministic testing
anvil --fork-url "$RPC_URL" --port 8545
```

## Storage Slot Mechanics

- **Value types (`<= 32` bytes):** Tightly packed right-to-left inside 32-byte slots.
- **Dynamic arrays at slot `p`:** Length lives at `p`; element `i` lives at `keccak256(abi.encode(p)) + i`.
- **Mappings at slot `p`:** Value for key `k` lives at `keccak256(abi.encode(k, p))`.
- **Private visibility note:** Solidity `private` only restricts contract-level reads; all storage slots remain publicly readable via `eth_getStorageAt` (`cast storage`).

## Symbolic & Fuzz Invariant Testing

- Use `forge test --fuzz-runs 1000` for property-based invariant checks (`invariant_*`) and `halmos` for symbolic verification of arithmetic and access-control bounds.

## Extended EVM Toolchains & Audit Benchmarks (Atlas §14.1)

- **Alternative EVM stacks:** `Hardhat`, `Truffle`/`Ganache`, `Brownie`, `Ape`, `vyper` (Pythonic EVM compiler — check non-reentrancy lock slots and older compiler bounds bugs).
- **Additional static/formal analyzers:** `4naly3er`, `Oyente`, `Securify`, and `hevm` (symbolic EVM execution & equivalence checking alongside `Halmos`, `Slither`, `Aderyn`, `Echidna`, `Medusa`).
- **Benchmark references:** **SWC Registry**, **Solodit**, **Ethernaut**, and **Damn Vulnerable DeFi** for canonical invariant patterns.
