# Streams, Object Export & Covert Channels (`tshark`, `zeek`, `scapy`)

## Protocol & Object Carving Commands

```bash
# Protocol hierarchy & top conversations
tshark -r cap.pcapng -q -z io,phs
tshark -r cap.pcapng -q -z conv,tcp -z conv,udp

# Export transferred files across common protocols
for proto in http smb ftp-data tftp imf dicom; do
  tshark -r cap.pcapng --export-objects "$proto,./export_$proto" 2>/dev/null || true
done

# Follow TCP/UDP stream (ascii or raw hex)
tshark -r cap.pcapng -q -z follow,tcp,ascii,0
tshark -r cap.pcapng -q -z follow,tcp,raw,0

# Extract structured logs across large captures with Zeek or tcpflow
zeek -C -r cap.pcapng
tcpflow -r cap.pcapng -o ./flows
```

## Covert Channel & Custom Protocol Recipes

- **DNS exfiltration (subdomain hex/base32/base64):**
  ```bash
  tshark -r cap.pcapng -Y "dns.flags.response == 0" -T fields -e frame.number -e dns.qry.name
  ```
- **ICMP data or TTL/ID covert channels:**
  ```bash
  tshark -r cap.pcapng -Y "icmp.type == 8" -T fields -e frame.number -e ip.ttl -e data.data
  ```
- **HTTP headers, cookies, or timing differentials:**
  ```bash
  tshark -r cap.pcapng -Y http.request -T fields -e frame.time_relative -e http.request.method -e http.request.uri -e http.cookie
  ```
- **Custom binary protocols (`scapy`):** Read payloads cleanly with `rdpcap()`, sort by TCP sequence number to handle retransmissions/out-of-order segments, and unpack fixed headers using `struct.unpack`.
- **Interactive terminal inspection:** Use `termshark -r cap.pcapng` over SSH when Wireshark GUI is unavailable.

## Extended Capture Utilities, IDS & VoIP Inspection (Atlas)

- **Capture slicing & repair:** `dumpcap` (lightweight ring-buffer capture), `reordercap` (fix out-of-order timestamps), `mergecap` (join split PCAPs), `text2pcap` (convert hex dumps into analyzable PCAPs).
- **Automated extraction & IDS:** `NetworkMiner`, `Xplico`, `Arkime`, `BruteShark` (extract sessions/files/hosts), `Suricata` / `Snort` (run offline PCAPs against community signatures), `ntopng`, and `dpkt` (high-throughput Python packet parsing faster than Scapy for multi-GB captures).
- **VoIP / SIP / RTP:** Inspect SIP signaling (`tshark -Y sip`) and extract/replay RTP audio streams (`Wireshark -> Telephony -> RTP -> Stream Analysis -> Save Audio`, or `SIPp` for SIP protocol inspection)—audio flags are frequently carried inside RTP G.711/ulaw payloads.
