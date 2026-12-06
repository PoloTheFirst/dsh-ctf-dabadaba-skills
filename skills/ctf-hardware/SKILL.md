---
name: ctf-hardware
description: Analyzes embedded firmware blobs, logic-analyzer bus captures (UART, SPI, I2C, CAN, VCD/Saleae), and RF/SDR IQ waveforms using binwalk, sigrok-cli, inspectrum, and Python DSP tools. Use for hardware, IoT, or signal CTF challenges.
license: MIT
compatibility: python3 >= 3.10 with numpy/scipy, binwalk, unsquashfs, sigrok-cli; optional inspectrum, urh, sox, qemu-user.
metadata:
  category: hardware
  version: "1.1.0"
  upstream: "clean-room (split from ctf-misc/ctf-forensics + 2026 CTF benchmark)"
---

# CTF Hardware, Firmware & RF/SDR Analysis

Decode physical-layer captures, bus protocol traces, and embedded firmware dumps reproducibly with modern CLI tools.

## Step 1 — Classify the Hardware Artifact

| File / Format | Domain | First Diagnostic Command |
| :--- | :--- | :--- |
| `.bin`, `.img`, `.rom`, `.fw` | Embedded firmware | `binwalk <file>` and `file -b <file>` |
| `.vcd`, `.sr`, `.sal`, `.csv` | Logic-analyzer bus trace | `sigrok-cli -i <file> --show` or header inspection |
| `.iq`, `.cu8`, `.cs8`, `.cf32`, `.raw` | RF / SDR IQ capture | Check sample rate, complex dtype (`uint8`/`int8`/`float32`), spectrogram |
| `.npy`, `.trs`, `.h5` | Power / EM side-channel trace | Inspect shape (`N_traces x N_samples`) and plaintext/ciphertext arrays |

## Step 2 — Run Protocol or Firmware Track

Load [references/firmware-bus-and-rf.md](references/firmware-bus-and-rf.md):

1. **Firmware Extraction:** Scan partitions with `binwalk`, extract SquashFS (`unsquashfs`), UBIFS (`ubireader_extract_files`), JFFS2 (`jefferson`), or CPIO archives into an isolated folder, then inspect `/etc/shadow`, init scripts, and custom binaries (hand off ELF/MIPS/ARM binaries to `ctf-reverse`).
2. **Digital Bus Decoding (`sigrok-cli`):** Decode UART (baud rate, 8N1, bit order), SPI (CPOL/CPHA, CS polarity, MOSI/MISO), I2C (SDA/SCL, 7-bit addresses), and CAN frames deterministically via `sigrok-cli -P`.
3. **RF / SDR Demodulation:** Verify modulation scheme visually (`inspectrum` / `urh` or Python FFT/waterfall): OOK/ASK (envelope magnitude `np.abs(iq)`), FSK (instantaneous phase difference `np.angle(iq[1:] * np.conj(iq[:-1]))`), or BPSK/QPSK.
4. **Side-Channel Analysis:** For SPA/CPA/DPA traces, verify trace alignment first, inspect peak correlation against Hamming-weight leakage models (`scipy.stats.pearsonr`), and validate recovered keys against known plaintext/ciphertext pairs.

## Step 3 — Verification Rules

- Record exact sample rates, baud rates, clock polarities, and byte endianness so decoding scripts are 100% repeatable.

## References

- [references/firmware-bus-and-rf.md](references/firmware-bus-and-rf.md) — `binwalk`, `sigrok-cli` decoders, and Python IQ demodulation reference.
