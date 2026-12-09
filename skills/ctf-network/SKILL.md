---
name: ctf-network
description: Investigates PCAP/PCAPNG captures, network protocols, covert tunnels, TLS/Wi-Fi decryption, USB/Bluetooth captures, and ICS/SCADA traffic (Modbus, S7, BACnet, DNP3, SNMP) using capinfos, Wireshark, tshark, Zeek, Scapy, dpkt, NetworkMiner, and aircrack-ng.
license: MIT
compatibility: python3 >= 3.10, tshark, dumpcap, capinfos, editcap, mergecap, reordercap, text2pcap, scapy; optional wireshark, termshark, zeek, suricata, tcpflow, ngrep, dpkt, pyshark, NetworkMiner, Arkime, aircrack-ng, pymodbus, snmpwalk.
metadata:
  category: network
  version: "1.5.1"
  upstream: "Cristallin2006/DSH-CTF-Mode, ljagiello/ctf-skills & CTF Tooling Atlas (MIT)"
---

# CTF Network, PCAP, Protocol & ICS/SCADA Forensics

Perform reproducible, frame-cited packet analysis across IP/TCP/UDP, HTTP/2, SMB/FTP/NFS, VoIP/SIP, DNS/ICMP covert channels, wireless handshakes, USB/Bluetooth captures, and industrial control protocols.

## Step 1 — Fast Capture Statistics & Inventory

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

Run the bundled zero-dependency parser first, then inspect Wireshark summary statistics:

```bash
python3 scripts/pcap_triage.py capture.pcapng
capinfos -c -u -a -e capture.pcapng
tshark -r capture.pcapng -q -z io,phs
tshark -r capture.pcapng -q -z endpoints,ip
tshark -r capture.pcapng -q -z conv,tcp
```

Record capture format (`PCAP` vs. `PCAPNG`), link-layer type (Ethernet, 802.11 RadioTap, USBPcap, Linux cooked SLL, Bluetooth HCI), total packet count, and time span. Normalize out-of-order or split captures with `reordercap`, `mergecap`, `editcap`, or `text2pcap`.

## Step 2 — Route by Competition Scenario

| Scenario Signal | Tool Stack | Reference Guide |
| :--- | :--- | :--- |
| HTTP/SMB/FTP/TFTP/IMF transfers, VoIP/SIP/RTP, IDS logs | `tshark --export-objects`, `tcpflow`, `Zeek`, `Suricata`/`Snort`, `NetworkMiner`/`Xplico`/`Arkime`/`BruteShark`, `SIPp` | [references/streams-and-objects.md](references/streams-and-objects.md) |
| DNS/ICMP/HTTP covert channels or custom binary TCP/UDP | `tshark -T fields`, `Scapy`, `dpkt`, `pyshark`, `ngrep`, `Python struct` | [references/streams-and-objects.md](references/streams-and-objects.md) |
| TLS keylogs, WPA/WPA2 802.11, NTLMv2, USB HID, Bluetooth BLE | `tshark -o tls.keylog_file`, `aircrack-ng`, `hashcat`, `usbhid-dump`, `Ubertooth`/`btlejack`, `PCAPdroid` | [references/tls-wifi-and-usb.md](references/tls-wifi-and-usb.md) |
| ICS / SCADA industrial traffic (Modbus, S7, BACnet, DNP3, IEC 61850, SNMP) | `tshark` dissectors, `nmap NSE` (`modbus-discover`/`s7-info`/`bacnet-info`), `pymodbus`/`mbtget`, `BAC0`, `snmpwalk`, `opendnp3`, `libiec61850`, `cpppo` | [references/ics-scada-and-industrial.md](references/ics-scada-and-industrial.md) |

## Step 3 — Extraction, Safety & Handoff Hygiene

- Always cite exact `frame.number`, `tcp.stream` index, and SHA-256 hashes of exported objects.
- **ICS safety rule:** Never write coils, holding registers, or control commands to a real PLC or operational network—analyze offline PCAPs or strictly isolated CTF simulators only.
- Hand off extracted media to `ctf-stego`, executables to `ctf-reverse`/`ctf-malware`, and encrypted payloads to `ctf-crypto`.

## References & Helpers

- [references/streams-and-objects.md](references/streams-and-objects.md) — `tshark`, `Zeek`, `Suricata`, `NetworkMiner`, `Scapy`/`dpkt`, VoIP/RTP, object carving, and covert-channel decoding.
- [references/tls-wifi-and-usb.md](references/tls-wifi-and-usb.md) — TLS keylogs, 802.11 WPA handshakes, NTLMv2, USB HID keymaps, and BLE/Ubertooth inspection.
- [references/ics-scada-and-industrial.md](references/ics-scada-and-industrial.md) — Modbus/TCP, Siemens S7, BACnet, DNP3, IEC 61850, EtherNet/IP, and SNMP dissection and isolated-lab analysis.
- [scripts/pcap_triage.py](scripts/pcap_triage.py) — Zero-dependency Python 3 PCAP/PCAPNG header, link-type, and packet-count inspector.
