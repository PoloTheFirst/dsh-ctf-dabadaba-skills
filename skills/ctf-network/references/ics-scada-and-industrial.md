# ICS, SCADA & Industrial Protocol Forensics Reference

> **Safety Boundary:** Never transmit active scans, register writes, or control frames to real industrial hardware or operational technology (OT) networks. Restrict all active reads/writes strictly to isolated CTF lab simulators or offline PCAP analysis.

## 1. Common Industrial Protocols in CTFs

| Protocol | Default Port | Wireshark Filter | Analysis / Lab Tools |
| :--- | :--- | :--- | :--- |
| **Modbus/TCP** | `502/tcp` | `modbus` / `mbtcp` | `tshark`, `pymodbus`, `mbtget`, `modbus-cli`, `nmap --script modbus-discover` |
| **Siemens S7comm** | `102/tcp` | `s7comm` / `cotp` | `tshark`, `plcscan`, `s7scan`, `nmap --script s7-info` |
| **BACnet/IP** | `47808/udp` | `bacnet` / `bacapp` | `tshark`, `BAC0`, `nmap --script bacnet-info` |
| **DNP3** | `20000/tcp` | `dnp3` | `tshark`, `opendnp3`, `pydnp3` |
| **IEC 61850 (MMS/GOOSE)** | `102/tcp` / L2 | `mms` / `goose` | `tshark`, `libiec61850` |
| **EtherNet/IP (CIP)** | `44818/tcp` | `enip` / `cip` | `tshark`, `cpppo` |
| **MQTT** | `1883`/`8883` | `mqtt` | `tshark`, `mosquitto_sub`, `paho-mqtt` |
| **SNMP** | `161/udp` | `snmp` | `tshark`, `snmpwalk`, `snmp-check`, `onesixtyone` |

## 2. Offline PCAP Inspection Commands

```bash
# List all Modbus function codes, register addresses, and written values
tshark -r ics.pcap -Y 'modbus' \
  -T fields -e frame.number -e ip.src -e ip.dst -e modbus.func_code -e modbus.reference_num -e modbus.regval_uint16

# Inspect Siemens S7 read/write variable requests and PLC metadata
tshark -r ics.pcap -Y 's7comm' \
  -T fields -e frame.number -e s7comm.header.rosctr -e s7comm.param.func -e s7comm.data.item

# Extract MQTT topics and UTF-8/hex payloads
tshark -r iot.pcap -Y 'mqtt.msg' \
  -T fields -e frame.number -e mqtt.topic -e mqtt.msg

# Inspect SNMP community strings, OIDs, and returned octet strings
tshark -r snmp.pcap -Y 'snmp' \
  -T fields -e frame.number -e snmp.community -e snmp.name -e snmp.value.octets
```

## 3. Common CTF ICS Patterns

- **ASCII encoded in Holding Registers:** Modbus holding/input registers are 16-bit big-endian words (`uint16`). Decode sequences of written/read register values as 2 ASCII bytes per register (`struct.pack('>H', val)`), or check coil bitstreams (`func_code 1/5/15`) assembled into bytes.
- **Process-state reconstruction:** Plot sensor/actuator time series (e.g., valve states, temperature setpoints, pump RPMs) over `frame.time_relative` to spot anomalous unauthorized writes or covert timing channels.
- **S7comm / Ladder logic dumps:** Reassemble downloaded OB/FC/DB blocks from S7comm upload/download streams before inspecting logic or ASCII strings inside Data Blocks (DBs).
- **Authorized lab interaction (`pymodbus` read-only example):**
  ```python
  from pymodbus.client import ModbusTcpClient
  with ModbusTcpClient("127.0.0.1", port=5020) as client:
      rr = client.read_holding_registers(address=0, count=32, slave=1)
      if not rr.isError():
          print(b"".join(r.to_bytes(2, "big") for r in rr.registers))
  ```
- **Reference taxonomy:** Cross-check observed protocol anomalies against **MITRE ATT&CK for ICS** (parent tactics such as Collection, Inhibit Response Function, Impair Process Control) when answering DFIR/blue-team questions.
