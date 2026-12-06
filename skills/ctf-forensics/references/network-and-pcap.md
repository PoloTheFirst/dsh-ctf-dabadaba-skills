# Network & PCAP Analysis (`tshark`)

## Initial Triage Pipeline

```bash
tshark -r capture.pcapng -q -z io,phs
tshark -r capture.pcapng -q -z conv,tcp
tshark -r capture.pcapng -Y "http.request || dns.qry.name || ftp || smb2" \
  -T fields -e frame.number -e ip.src -e ip.dst -e _ws.col.Info
```

## Object Export & Stream Reassembly

- **HTTP / SMB / TFTP / IMF objects:** `tshark -r capture.pcapng --export-objects http,./exported_http`
- **Follow TCP stream:** `tshark -r capture.pcapng -q -z follow,tcp,ascii,0` (use `raw` for binary payloads).
- **TLS decryption with keylog:** `tshark -r capture.pcapng -o tls.keylog_file:sslkeys.log -Y http2`

## Covert Channels & USB Captures

- **DNS exfiltration:** Inspect subdomain entropy/hex prefixes via `tshark -r cap.pcapng -Y "dns.flags.response == 0" -T fields -e dns.qry.name`.
- **ICMP payload extraction:** `tshark -r cap.pcapng -Y icmp -T fields -e data.data`
- **USB HID keyboard/mouse:** Filter `usb.capdata` or `usbhid.data` (`tshark -r cap.pcapng -Y "usbhid.data" -T fields -e usbhid.data`) and decode 8-byte HID reports (modifier byte + keycode byte `[2]`) using standard USB HID Usage Tables.
