# Image Steganography Workflows (PNG, JPEG, BMP, GIF)

## PNG, BMP & Lossless Carriers

```bash
# Structural & chunk integrity (flags modified IHDR height/width or extra IDAT/tEXt chunks)
pngcheck -v -t image.png

# Comprehensive LSB / bit-plane / order sweep (PNG & BMP)
zsteg -a image.png
zsteg -E "b1,rgb,lsb,xy" image.png > extracted.bin

# Inspect dimensions, color space, palette, and pixel statistics
magick identify -verbose image.png

# Compare two images via XOR or difference
magick composite -compose difference img1.png img2.png diff.png
```

- **Online / All-in-one visual inspection:** `Aperi'Solve` (self-hosted or web) runs `zsteg`, `steghide`, `outguess`, `exiftool`, `binwalk`, `strings`, and all RGB/alpha bit planes side by side.
- **Cropped PNG `IHDR` repair:** Tools like `PCRT` or a 10-line Python `zlib.crc32` loop recover original `(width, height)` matching the stored `IHDR` CRC32.
- **Palette & Alpha tricks:** Check PNG `PLTE` palette ordering, fully transparent pixels (`alpha == 0` hiding RGB payloads), and GIF frame delay sequences (`identify -format "%T\n" anim.gif`).

## JPEG & Lossy Carriers

```bash
exiftool -a -G1 -s photo.jpg
steghide info photo.jpg
steghide extract -sf photo.jpg -p ""                # try empty passphrase first
stegseek photo.jpg /usr/share/wordlists/rockyou.txt # fast passphrase search
outguess -r photo.jpg out.txt
```

- **Appended data / thumbnails:** Inspect EXIF `ThumbnailImage` (`exiftool -b -ThumbnailImage photo.jpg > thumb.jpg`) and bytes past JPEG EOI (`0xFFD9`).
- **DCT / Quantization tables:** Inspect unusual DQT tables (`djpeg` / `jpegio` / `stegoveritas`) when spatial LSB checks yield nothing.

## Extended Image Forensics & DCT Tooling (Atlas)

- **Visual & ELA suites:** **StegOnline** (browser bit-plane/LSB workbench), **Forensically** / **FotoForensics** (Error Level Analysis, clone detection, luminance gradients), and **Ghiro** / **Sherloq** (automated image forensics suites).
- **Stego detection & classical extractors:** `Stegdetect`, `StegExpose` (statistical LSB/chi-square triage), `jphide`, `openstego`, `silenteye`, `F5` (JPEG DCT stego), and `jpegdump` (JPEG marker/segment inspection).
- **Pixel & palette verification:** Inspect indexed-color PNG/GIF palettes (`pngcheck -p` / Pillow `im.getpalette()`), alpha channels (`im.getchannel("A")`), and non-zero trailing data after `IEND` / `0xFFD9`.
