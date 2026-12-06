# Audio, Video, Text & Visual Code Steganography

## Audio Carriers (`sox`, `FFmpeg`, `Audacity`, `multimon-ng`)

```bash
# Inspect all streams, codecs, sample rate, and metadata tags
ffprobe -v error -show_streams -show_format audio.wav

# Generate spectrogram PNG offline (check linear & log frequency views in Audacity / Sonic Visualiser)
sox audio.wav -n spectrogram -x 1920 -y 600 -o spec.png

# Extract channel difference (L - R) to expose mono-cancelled hidden audio
sox audio.wav diff.wav remix 1,2i

# Decode DTMF tones, AFSK, Morse, or FSK audio bursts
sox audio.wav -t raw -esigned-integer -b16 -r 22050 - | multimon-ng -t raw -a DTMF -a MORSE_CW -
minimodem --rx -f audio.wav 1200
```

- **SSTV (Slow-Scan TV):** Decode Robot/Martin/Scottie audio transmissions into images using `qsstv` or `pysstv` decoders.
- **Audio LSB / DeepSound:** Inspect 16-bit PCM WAV sample LSBs via Python `wave` module; check for `DeepSound` headers (`DSC`) on Windows-authored challenges.

## Video Streams (`FFmpeg`)

```bash
# List hidden audio/subtitle/attachment tracks
ffprobe -v error -show_streams clip.mkv
ffmpeg -i clip.mkv -map 0:s:0 subs.srt          # extract subtitle track
ffmpeg -i clip.mkv -vf "fps=5" frames/f_%04d.png # extract frames for single-frame flashes
```

## Text, Whitespace & Visual Codes

- **Trailing spaces/tabs:** Inspect line endings with `cat -A notes.txt` or decode `SNOW` whitespace stego (`snow -C notes.txt`).
- **Zero-width Unicode:** Scan for `U+200B`, `U+200C`, `U+200D`, `U+2060`, `U+FEFF` via Python `repr()` and map distinct invisible codepoints to binary bits.
- **OCR & Barcodes:** Read printed text with `tesseract image.png stdout` (verify `0`/`O` and `1`/`l` manually), QR/EAN with `zbarimg --raw image.png`, and DataMatrix with `dmtxread`.

## Extended Audio, Video Container, Text, Barcode & Polyglot Checks (Atlas)

- **Spectrogram & audio stego:** `Spek`, `Baudline`, `Coagula` (image-to-audio spectrogram synthesis), `wavsteg`, `mp3stego`, `silenteye`, `deepsound`, `fldigi`, `RX-SSTV`.
- **Video containers:** `mkvtoolnix` (`mkvinfo`, `mkvextract` for hidden tracks, chapters, fonts, or file attachments), `mp4box`, `AtomicParsley` (MP4/M4A metadata atoms), and `ffmpeg` frame-by-frame diffing.
- **Text & Unicode covert channels:** `zwsp-steg`, `StegCloak` (zero-width space/joiner encoding), `confusable_homoglyphs` (mixed-script lookalikes), Unicode bidi overrides (`U+202E`), and acrostic/nth-word patterns.
- **2D Barcodes & QR recovery:** `pyzbar`, `ZXing`, `QRazyBox` (damaged QR Reed-Solomon reconstruction), `dmtx-utils` (Data Matrix), and `PDF417` decoders.
- **Polyglots & filesystem stego:** Check dual-format polyglots (e.g., PNG+ZIP, GIF+JS, PDF+ZIP), ZIP comments/extra fields, NTFS Alternate Data Streams (ADS), and unused slack space.
