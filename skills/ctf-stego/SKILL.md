---
name: ctf-stego
description: Uncovers hidden data in images, audio, video, text/Unicode, and container polyglots using ExifTool, ImageMagick, pngcheck, zsteg, StegSolve, StegOnline, AperiSolve, steghide, stegseek, Audacity, Spek, sox, FFmpeg, mkvtoolnix, snow, zwsp-steg, multimon-ng, and barcode/OCR tools.
license: MIT
compatibility: python3 >= 3.10, exiftool, magick (ImageMagick), pngcheck, zsteg, steghide, stegseek, sox, ffprobe, ffmpeg; optional aperisolve, stegsolve, outguess, jphide, openstego, mkvtoolnix, mp4box, multimon-ng, fldigi, qsstv, minimodem, snow, tesseract, zbarimg, pyzbar.
metadata:
  category: stego
  version: "1.4.0"
  upstream: "ljagiello/ctf-skills, Ehekatl CTF Tools & CTF Tooling Atlas (MIT)"
---

# CTF Steganography & Media Forensics

Inspect image, audio, video, text, and polyglot carriers systematically on copies—moving from lowest-cost structural checks to bit-plane, spectral, and signal-level extraction.

## Step 1 — Container, Metadata & Dimension Triage

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

Always inspect raw headers, metadata, and stream tables before running brute-force extractors:

```bash
sha256sum carrier.* && file -b carrier.*
exiftool -a -G1 -s carrier.*
magick identify -verbose carrier.png | head -n 45
ffprobe -v error -show_streams -show_format carrier.wav
```

Check immediately:
- **Trailing data / polyglots / ADS:** `binwalk`, `unblob`, `ctf-forensics/scripts/artifact_triage.py` (bytes past `IEND`, `0xFFD9`, ZIP comments/extra fields, NTFS Alternate Data Streams, or slack space).
- **Corrupted dimensions or CRCs:** `pngcheck -v carrier.png` (cropped height/width in PNG `IHDR` is recoverable against the 4-byte `IHDR` CRC32).

## Step 2 — Route by Carrier Type

| Carrier | Competition Scenarios | Primary Tools | Reference |
| :--- | :--- | :--- | :--- |
| **PNG / BMP / GIF / APNG** | Bit planes, LSB/MSB, palette/alpha abuse, `tEXt`/`zTXt`, frame delays, XOR diff | `zsteg`, `StegSolve`, `StegOnline`, `AperiSolve`, `Ghiro`/`Sherloq`, `pngcheck`, `PCRT`, `ImageMagick`, `apngdis` | [references/image-stego.md](references/image-stego.md) |
| **JPEG / WebP** | EXIF/XMP/COM, DCT coefficient stego, passphrase embedding, ELA/clone checks | `exiftool`, `steghide`, `stegseek`, `outguess`, `jphide`, `openstego`, `F5`, `Stegdetect`/`StegExpose`, `Forensically` | [references/image-stego.md](references/image-stego.md) |
| **WAV / FLAC / MP3 / OGG** | Spectrogram text, audio LSB, phase/echo hiding, DTMF, Morse, SSTV, FSK/RTTY | `Audacity`, `Sonic Visualiser`, `Spek`/`Baudline`/`Coagula`, `sox`, `ffmpeg`, `wavsteg`/`mp3stego`/`silenteye`/`deepsound`, `multimon-ng`, `fldigi`/`QSSTV`/`RX-SSTV`, `minimodem` | [references/audio-video-and-text.md](references/audio-video-and-text.md) |
| **Video / Text / Visual Codes** | Hidden tracks/chapters/attachments, frame LSB, whitespace, zero-width, homoglyphs, QR/PDF417/OCR | `ffprobe`/`ffmpeg`, `mkvtoolnix`/`mkvextract`, `mp4box`/`AtomicParsley`, `snow`, `zwsp-steg`/`StegCloak`, `confusable_homoglyphs`, `zbarimg`/`pyzbar`/`ZXing`/`QRazyBox`/`PDF417`, `tesseract` | [references/audio-video-and-text.md](references/audio-video-and-text.md) |

## Step 3 — Anti-Rabbit-Hole Rules

- Preserve the original file; work strictly on copies and record every transformation.
- Do not run wordlists against `steghide`/`stegseek` before verifying metadata, prompt clues, and image dimensions.
- When two visually identical images are provided, immediately compute pixel-wise `XOR` and absolute difference (`magick compare` or NumPy `a ^ b`).

## References

- [references/image-stego.md](references/image-stego.md) — PNG/JPEG/GIF/BMP bit-plane, chunk-repair, palette, DCT, ELA (`Sherloq`/`Forensically`), and passphrase extraction workflows.
- [references/audio-video-and-text.md](references/audio-video-and-text.md) — Spectrograms (`Audacity`/`Spek`/`Baudline`), DTMF/SSTV/FSK, `mkvtoolnix`/`mp4box`, whitespace/zero-width/homoglyph text, polyglots, and QR/barcode/OCR checks.
