# Firmware Extraction, Logic Bus Decoding & RF Demodulation

## Firmware Extraction Commands

```bash
binwalk firmware.bin
binwalk -e --directory=./extracted firmware.bin
unsquashfs -d squashfs_root rootfs.squashfs
```

- Check architecture of extracted binaries (`file squashfs_root/bin/busybox`); use `qemu-mipsel-static` / `qemu-arm-static` inside an isolated sandbox when user-mode inspection is required.

## Logic Analyzer Decoding (`sigrok-cli`)

```bash
# UART decoding (adjust samplerate, rx channel, and baudrate)
sigrok-cli -i capture.sr -P uart:rx=D0:baudrate=115200 -A uart=rx-data

# SPI decoding
sigrok-cli -i capture.sr -P spi:clk=D0:mosi=D1:miso=D2:cs=D3:cpol=0:cpha=0 -A spi=mosi-data

# I2C decoding
sigrok-cli -i capture.sr -P i2c:scl=D0:sda=D1 -A i2c=data-write
```

- If baud rate is unknown in a `.vcd`/`.csv` capture, measure the shortest single-bit pulse width `T_min` (seconds) and test `round(1 / T_min)` against standard rates (`9600`, `19200`, `38400`, `57600`, `115200`).

## RF / SDR IQ Inspection Basics

- **Filename conventions:** `cf32` / `fc32` = interleaved float32 I/Q (`np.fromfile(..., dtype=np.complex64)`), `cu8` = unsigned 8-bit (`(raw - 127.5) / 127.5`), `cs16` = signed 16-bit.
- **OOK/ASK:** Compute `amp = np.abs(iq)`, low-pass filter, threshold midpoint, and group symbol durations.
- **2-FSK:** Compute instantaneous frequency `inst_f = np.angle(iq[1:] * np.conj(iq[:-1]))` and threshold around zero.

## UEFI/BIOS, Automotive CAN/UDS, Debug Probes & Satellite Telemetry (Atlas §11 & §22)

- **UEFI & BIOS firmware:** `UEFITool` / `UEFIExtract` (enumerate firmware volumes, DXE drivers, GUIDs, and EFI binaries), `chipsec` (platform config assessment), `ifdtool` / `ME_Cleaner`, `EDK2` / `coreboot`, and Ghidra EFI loaders.
- **Automated firmware analysis & emulation:** `EMBA`, `FACT`, `FirmAE`, `firmware-mod-kit`, plus physical bus probes (`Bus Pirate`, `GreatFET`, `Black Magic Probe`, `J-Link`, `ST-Link`, `CH341A` + `flashrom`).
- **Automotive CAN / UDS (isolated labs / offline logs only):** `can-utils` (`candump`, `cansniffer`), `SocketCAN`, `python-can`, `cantools` (`.dbc` decoding), `udsoncan` / `ISO-TP`, `SavvyCAN`, `Caring Caribou`, `Scapy` automotive layers (`ELM327`/`OBD-II`, `J1939`, `DoIP`). Never inject frames onto a real vehicle bus.
- **Satellites & GNSS telemetry:** `SatDump` (NOAA/Meteor/amateur satellite IQ decoding), `gpredict`, `gnss-sdr`, `Skyfield` / `SGP4` (Two-Line Element `TLE` orbit propagation), `direwolf` (`APRS`), and `dump1090` (`ADS-B`).
