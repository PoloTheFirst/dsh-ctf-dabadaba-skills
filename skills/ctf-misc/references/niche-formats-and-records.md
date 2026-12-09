# Niche Formats, Archives, Fonts, MIDI & Structured Records

## Archives, Binary Records & Checksums

```bash
# Inspect archive central directory without blind extraction (prevents zip-slip/zip-bomb surprises)
7z l sample.zip
tar -tzf sample.tar.gz
python3 -c "import zipfile; [print(i.filename, i.file_size, hex(i.CRC), i.date_time) for i in zipfile.ZipFile('sample.zip').infolist()]"

# Inspect raw offsets, fixed-width fields, CRC-32, and epoch timestamps
python3 -c "import struct, zlib; print(struct.unpack('<H', bytes.fromhex('34 12'))[0], hex(zlib.crc32(b'123456789')))"
python3 -c "from datetime import datetime, timezone; print(datetime.fromtimestamp(1700000000, timezone.utc))"
```

- Use **ImHex** (local) or **HexEd.it** (online) with custom pattern overlays to inspect undocumented binary structs and endianness cleanly.
- Check UTF-8 byte encodings vs. Unicode codepoints (`'é'.encode('utf-8').hex()`, confusable homoglyphs, `unicodedata.name(ch)`).

## XML / XPath, Fonts & MIDI Forensics

- **XML & XPath (Python `xml.etree.ElementTree`):**
  ```python
  import xml.etree.ElementTree as ET
  root = ET.parse("catalog.xml").getroot()
  print(root.findtext("./shelf[@id='B']/volume"))
  ```
- **Font Forensics (`.ttf`, `.otf`, `.woff`, `.woff2` via `fontTools`):**
  ```bash
  ttx -o font.ttx challenge.ttf   # dump full XML glyph contours, cmap, and metadata tables
  ```
  Inspect `name` metadata records, custom `cmap` character remappings (visual substitution ciphers!), and hidden vector glyphs outside standard ASCII ranges.
- **MIDI Music Stego (`.mid` via Python `mido`):**
  ```python
  import mido
  mid = mido.MidiFile("song.mid")
  for i, track in enumerate(mid.tracks):
      for msg in track[:20]:
          print(i, msg)
  ```
  Check piano-roll note plots `(time, note)` for pixel art/text, `text`/`lyric`/`marker` meta-messages, note velocity values (`0–127` ASCII!), and hidden muted channels.

## Identifiers, Check Digits, Bibliographic Metadata & Trivia (Atlas)

- **Check-digit & identifier libraries:** `isbnlib` (ISBN-10/ISBN-13 normalization & validation), `python-stdnum` (over 100 standard identifiers: ISBN, ISSN, EAN/UPC/GTIN, IBAN, VAT, Luhn, IMEI, VIN), and `schwifty` (IBAN/BIC).
- **Verify check digits before lookup:** A single transposed digit breaks online queries. Check **GS1** (UPC/EAN/GTIN/SSCC), **Luhn** (mod-10), **MAC OUI**, and **ICAO 9303 MRZ** (passport/ID machine-readable zone check digits).
- **Bibliographic & factual verification:** **OpenLibrary**, **ISBNdb**, **WorldCat**, **Google Books**, **Crossref** (DOIs), **OEIS** (integer sequences), **Wikidata**, **MusicBrainz**/**Discogs**, and **IMDb**/**TMDB**.
- **Survey / trivia / meta discipline:** Check challenge bundle comments, exact regional/edition metadata, rules pages, and archive history before guessing.

## Index-Only Compressor Inversion

- **Selection rule, not brute force:** a compressor that emits permutation indices can be inverted by rebuilding the encoder's selection rule; the original dictionary is usually unnecessary.
- Trap: assuming a data-dependent grammar requires the original dictionary to decode.
- Fallback: re-implement the selection rule, invert it step by step, and require an exact round trip on the shipped sample.
- Verify: the round trip reproduces the compressed stream byte-for-byte before the flag stream is decoded.
