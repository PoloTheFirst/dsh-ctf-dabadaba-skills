---
name: ctf-hardware
description: Analyzes embedded/UEFI firmware, logic buses (UART/SPI/I2C/JTAG), automotive CAN/UDS, RF/SDR IQ waveforms, satellite telemetry, NFC/RFID/smart-card dumps, Verilog/FPGA circuits, and side-channel traces using unblob, binwalk, UEFITool, chipsec, sigrok-cli, URH, GnuRadio, SavvyCAN, Proxmark3, SatDump, iverilog, and ChipWhisperer.
license: MIT
compatibility: python3 >= 3.10 (numpy, scipy), binwalk, unblob, unsquashfs, sigrok-cli; optional UEFITool, chipsec, pulseview, ubi_reader, jefferson, EMBA, inspectrum, urh, gnuradio, rtl_433, SatDump, gpredict, can-utils, SavvyCAN, iverilog, verilator, gtkwave, yosys, nextpnr, proxmark3, libnfc, openocd, esptool, flashrom, qemu-user.
metadata:
  category: hardware
  version: "1.5.1"
  upstream: "clean-room (awesome-ctf, Kali Everything & CTF Tooling Atlas)"
---

# CTF Hardware, Firmware, UEFI, RF/SDR, Automotive, RFID & FPGA Analysis

Decode embedded/UEFI firmware, digital logic bus captures, automotive CAN logs, RF/SDR IQ & satellite telemetry, NFC/smart-card dumps, Verilog/FPGA circuits, and side-channel traces reproducibly. Never transmit RF, RFID, or live CAN frames outside a shielded/isolated lab.

## Step 1 — Classify the Hardware / Signal Artifact

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

| File / Format | Domain | First Diagnostic Command |
| :--- | :--- | :--- |
| `.bin`, `.img`, `.rom`, `.fw`, `.fd`/`.cap` | Embedded & UEFI/BIOS firmware | `unblob -e ./out <file>`, `binwalk <file>`, or `UEFITool` / `UEFIExtract` |
| `.vcd`, `.sr`, `.sal`, `.csv`, `.log` | Logic analyzer / CAN bus | `sigrok-cli -i <file> --show` or `candump` / `SavvyCAN` |
| `.iq`, `.cu8`, `.cs8`, `.cf32`, `.tle` | RF / SDR IQ & satellite passes | Inspect dtype/sample rate (`inspectrum`/`URH`/`SatDump`/`Skyfield`) |
| `.v`, `.sv`, `.vhd`, `.circ`, `.spice` | Verilog / FPGA / digital circuit | `iverilog`, `verilator`, `gtkwave`, `yosys`, `Logisim`/`Digital`, `ngspice` |
| `.eml`, `.mfd`, `.nfc`, `.npy`, `.trs` | NFC/RFID/smart card or power trace | `proxmark3` / `libnfc` / `Cardpeek` or Python `numpy`/`scipy` CPA/SPA |

## Step 2 — Route by Hardware Competition Scenario

| Scenario | Tool Stack | Reference Guide |
| :--- | :--- | :--- |
| Embedded & UEFI/BIOS firmware, flash dumps, JTAG/SWD/UART & emulation | `unblob`, `binwalk`, `firmware-mod-kit`, `unsquashfs`/`jefferson`/`ubi_reader`, `UEFITool`/`UEFIExtract`/`chipsec`/`ME_Cleaner`/`ifdtool`/`EDK2`/`coreboot`, `EMBA`/`FACT`/`FirmAE`, `QEMU`, `OpenOCD`/`J-Link`/`ST-Link`/`Black Magic Probe`/`Bus Pirate`/`GreatFET`, `flashrom`/`esptool`/`avrdude` | [references/firmware-bus-and-rf.md](references/firmware-bus-and-rf.md) |
| Logic buses, automotive CAN/UDS, RF/SDR & satellite telemetry | `sigrok-cli`/`PulseView`/`Saleae`, `can-utils`/`SocketCAN`/`python-can`/`udsoncan`/`SavvyCAN`/`Caring Caribou`, `inspectrum`/`URH`/`GnuRadio`/`GQRX`/`SDR++`/`rtl_433`, `SatDump`/`gpredict`/`gnss-sdr`/`Skyfield`/`SGP4` | [references/firmware-bus-and-rf.md](references/firmware-bus-and-rf.md) |
| Verilog/VHDL/FPGA, digital logic, NFC/RFID/EMV smart cards & side-channel CPA/SPA | `iverilog`/`verilator`/`gtkwave`/`yosys`/`nextpnr`/`LiteX`/`Vivado`/`Quartus`, `Logisim`/`Digital`, `ngspice`, `Proxmark3`/`Flipper Zero`/`ChameleonMini`/`ACR122U`/`libnfc`/`nfcpy`/`mfoc`/`GlobalPlatformPro`/`Cardpeek`/`pyemv`/`SIMtrace`, `ChipWhisperer` | [references/hdl-nfc-and-sidechannel.md](references/hdl-nfc-and-sidechannel.md) |

## Step 3 — Verification & Physical Safety Rules

- Record exact sample rate, IQ dtype, baud rate, SPI `CPOL`/`CPHA`, bit order, and flash layout; keep original flash dumps read-only before patching.
- Check voltage levels before probing hardware and never radiate RF or inject CAN frames on live equipment. Hand off extracted MIPS/ARM/RISC-V ELFs to `ctf-reverse`.

## References

- [references/firmware-bus-and-rf.md](references/firmware-bus-and-rf.md) — Embedded & UEFI firmware, JTAG/UART/SPI/I2C, automotive CAN/UDS, RF/SDR IQ, and satellite telemetry workflows.
- [references/hdl-nfc-and-sidechannel.md](references/hdl-nfc-and-sidechannel.md) — Verilog/FPGA (`iverilog`/`yosys`/`nextpnr`/`LiteX`), `Logisim`/`Digital`, NFC/RFID/EMV smart cards, and SPA/CPA power-trace math.
