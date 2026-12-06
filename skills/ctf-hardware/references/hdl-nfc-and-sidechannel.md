# HDL/FPGA Simulation, SPICE Circuits, NFC/RFID & Side-Channels

## Verilog / SystemVerilog / FPGA CTFs (`iverilog`, `yosys`, `gtkwave`)

```bash
# Compile and simulate a Verilog challenge module with a testbench
iverilog -g2012 -o sim.vvp challenge.v tb.v
vvp sim.vvp

# Inspect generated VCD waveforms or synthesize gate netlists
gtkwave dump.vcd &
yosys -p "read_verilog challenge.v; hierarchy -check; proc; opt; write_json netlist.json"
```

- For combinational flag-checker circuits (`.v` or `.json` netlists), convert gate equations into `z3.Bool` / `z3.BitVec` constraints directly in Python to invert the checker deterministically.
- For analog/mixed-signal `.cir`/`.spice` netlists, simulate node voltages with `ngspice -b circuit.cir`.

## NFC / RFID Dumps (`.mfd`, `.eml`, `.nfc`, Flipper / Proxmark3)

- **MIFARE Classic 1K (`.mfd` = 1024 B = 16 sectors × 4 blocks × 16 B):** Block 0 holds UID + manufacturer data; block 3 of each sector holds `Key A (6B) | Access Bits (4B) | Key B (6B)`; ASCII/NDEF payloads live in blocks 1–2 (`0x03 <len> D1 ...` NDEF TLV).
- Inspect dumps offline with `proxmark3` (`hf mf dump` / `hf mf view`), `xxd`, or a short Python sector parser; check NDEF URI/Text records cleanly.

## Power & Timing Side-Channel Analysis (SPA / DPA / CPA)

- **Simple Power Analysis (SPA):** Plot average trace (`matplotlib`) to spot branch-dependent spikes (e.g., RSA square-and-multiply `1` vs. `0` exponent bits or early-exit byte-by-byte password comparisons).
- **Correlation Power Analysis (CPA on AES):** Align traces first (cross-correlation), compute intermediate Hamming weight `HW(SBOX[pt ^ k_guess])` for `k_guess in range(256)` across all `N` traces, and select `argmax_k max_t |pearsonr(HW, trace[:, t])|` (`scipy.stats` or vectorized NumPy).
- Validate recovered keys deterministically against known `(plaintext, ciphertext)` pairs in the trace dataset.

## Extended FPGA, Digital Logic & Smart-Card/RFID Analysis (Atlas §22.4 & §22.6)

- **FPGA & digital circuit suites:** Alongside `iverilog`/`verilator`/`yosys`/`gtkwave`, use `nextpnr` / `LiteX` (open-source FPGA place-and-route/SoC), `Vivado` / `Quartus` (vendor bitstreams), and `Logisim` / `Digital` (`.circ`/`.dig` schematic simulators).
- **Smart cards, EMV, NFC & RFID (owned tags / isolated labs only):** `Proxmark3`, `Flipper Zero`, `ChameleonMini`, `ACR122U`/`PN532` with `libnfc`/`nfcpy`, `mfoc`/`mfcuk` (MIFARE Classic offline dump/key analysis), `GlobalPlatformPro`, `Cardpeek`, `pyemv` (EMV/APDU TLV decoding), and `SIMtrace` / `Osmocom`.
