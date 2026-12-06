# Steganography & Media Forensics

## Ordered Low-Noise Checklist

1. **Container & Metadata:** `exiftool`, `strings -n 6`, `binwalk -e` (into an isolated directory), and `scripts/artifact_triage.py` for trailing data after EOF markers.
2. **PNG Specifics:**
   - Check chunk CRCs and dimensions: `pngcheck -v image.png` (height/width mismatch in `IHDR` hides cropped bottom rows; verify `IHDR` CRC32 to recover true height).
   - Scan bit planes & LSB/MSB orders: `zsteg -a image.png`.
   - Inspect `tEXt`, `zTXt`, `iTXt`, and non-standard chunk types.
3. **JPEG Specifics:**
   - Inspect EXIF comments, DQT quantization tables, and appended bytes after `0xFFD9`.
   - Test passphrase embedding with `steghide info image.jpg` and fast dictionary check via `stegseek image.jpg <wordlist>`.
4. **Audio (WAV / FLAC / MP3):**
   - Generate spectrogram via `sox audio.wav -n spectrogram -o spec.png`.
   - Inspect sample LSBs, DTMF tones (`multimon-ng`), Morse/SSTV patterns, and dual-channel phase differences (`left - right`).
5. **Documents (PDF / DOCX / XLSX):**
   - Office OOXML files are ZIP archives—unzip and inspect `word/document.xml`, custom properties, comments, and embedded media.
   - PDFs: inspect object streams with `qpdf --qdf`, `pdfinfo`, and `pdftotext`.
