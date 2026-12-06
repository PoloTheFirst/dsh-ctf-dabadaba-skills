# TLS Decryption, Wireless 802.11, USB HID & Bluetooth

## TLS / SSL & Encrypted Application Traffic

- **SSLKEYLOGFILE (TLS 1.2 & TLS 1.3):**
  ```bash
  tshark -r cap.pcapng -o tls.keylog_file:sslkeys.log -Y "http || http2 || websocket" -V
  ```
- **Legacy RSA static key (TLS <= 1.2 without PFS):**
  ```bash
  tshark -r cap.pcapng -o "tls.keys_list:127.0.0.1,443,http,server.key" -Y http
  ```
- **Inspect server certificates:** `tshark -r cap.pcapng -Y tls.handshake.certificate -T fields -e x509sat.uTF8String`

## Wireless 802.11 (WPA/WPA2) & Auth Captures

- Verify EAPOL 4-way handshake frames: `tshark -r wifi.pcap -Y eapol`
- Recover authorized lab PSK with `aircrack-ng -w wordlist.txt wifi.pcap` or convert with `hcxpcapngtool -o hash.22000 wifi.pcapng` for `hashcat -m 22000`.
- Decrypt 802.11 frames once PSK is known:
  ```bash
  tshark -r wifi.pcap -o wlan.enable_decryption:TRUE -o 'uat:80211_keys:"wpa-pwd","passphrase:SSID"'
  ```
- **NTLMv2 / Kerberos hashes:** Extract with `tshark -Y ntlmssp` or `pcap2john` and inspect challenge/response tuples cleanly.

## USB HID (Keyboard / Mouse) & Bluetooth (BLE)

- **USB Keyboard (8-byte HID reports):**
  ```bash
  tshark -r usb.pcapng -Y "usbhid.data || usb.capdata" -T fields -e usbhid.data -e usb.capdata
  ```
  Byte `0` is modifier mask (`0x02`/`0x20` = Shift); byte `2` is USB HID Usage ID (`0x04`–`0x1d` = `a`–`z`, `0x1e`–`0x27` = `1`–`0`, `0x28` = Enter, `0x2a` = Backspace).
- **USB Mouse / Tablet:** Parse signed `(dx, dy)` deltas and button state (`left-click` pen down), accumulate `(x, y)` coordinates, and plot with `matplotlib` to reveal drawn letters/flags.
- **Bluetooth Low Energy (GATT):** Filter `btatt.opcode == 0x12 || btatt.opcode == 0x52 || btatt.opcode == 0x1b` (`Write Request`, `Write Command`, `Handle Value Notification`) and extract `-e btatt.handle -e btatt.value`.

## Extended Mobile, Bluetooth & Wireless Capture Tooling (Atlas)

- **Bluetooth / BLE:** `Ubertooth` and `btlejack` for BLE capture/analysis alongside Wireshark `btatt`/`btl2cap` dissectors.
- **Mobile capture:** `PCAPdroid` (Android non-root local VPN PCAP export) and `mitmproxy` for analyzing authorized challenge app traffic.
- **TLS / DNS diagnostics:** Verify certificate chains via `openssl s_client`, `sslyze`, or `testssl.sh`; correlate passive DNS queries in captures with `tshark -Y 'dns.qry.name'`.
