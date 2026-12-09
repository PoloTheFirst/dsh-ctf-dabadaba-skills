# Documents, Email, Git Internals & Niche 3D Forensics

## PDF & Office Documents

```bash
# PDF structure, embedded attachments & uncompressed object streams
qpdf --show-pages sample.pdf
qpdf --qdf --object-streams=disable sample.pdf expanded.pdf
pdfdetach -list notebook.pdf
pdfdetach -saveall -o ./pdf_attachments notebook.pdf
pdfimages -all sample.pdf ./pdf_imgs/img
pdf-parser.py --stats sample.pdf

# Office OOXML (.docx/.xlsx/.pptx are ZIP archives)
7z l report.docx && unzip -q report.docx -d ./docx_out
# Legacy OLE2 (.doc/.xls) & macros (strictly static)
oleid sample.doc && olevba --reveal sample.docm
```

- Check PDF incremental updates (multiple `%%EOF` markers preserving prior deleted pages!), white-on-white text layers, off-canvas annotations, and Office `docProps/core.xml` / `word/comments.xml` / `xl/sharedStrings.xml`.

## Email Archives & Git Internals

- **Email (`.eml`, `.mbox`, `.pst`, `.msg`):** Unpack Outlook `.pst` with `readpst -o ./mail_out archive.pst`, inspect MIME boundaries and `Received:` headers, and decode Base64/Quoted-Printable attachments.
- **Git repository forensics (`.git/`):**
  ```bash
  git log --all --stat --graph
  git fsck --full --no-reflogs --unreachable --lost-found
  git cat-file -p <dangling-sha>
  git stash list && git reflog show --all
  ```
  For exposed web `.git/` directories in authorized CTF labs, recover objects cleanly with `git-dumper`.

## 3D Printing & CAD Artifacts (`.gcode`, `.stl`, `.obj`, `.3mf`)

- **G-code (`.gcode`):** Inspect `G0`/`G1` `(X, Y, Z, E)` extrusion coordinates—render online via **NCViewer (`ncviewer.com`)** or slice by `Z` height in Python `matplotlib` (`E > prev_E` segments) to reveal text printed inside a hidden layer!
- **3D Meshes (`.stl`, `.obj`, `.3mf`):** Inspect internal cavities or hidden geometry inside `Blender`, `MeshLab`, or Python `trimesh` (note `.3mf` is a ZIP archive containing XML mesh definitions).

## Custom Containers Without Specifications

### Custom container, no statement

- **Known-plaintext corpus:** any entry whose plaintext is guessable (a saved HTML page, a Project Gutenberg text) supplies literal runs you can treat as ground truth: match those runs at candidate offsets to recover key bytes, confirm the field order, and anchor every later decode.
- **Back-references:** before hunting a hash or checksum, run the content-versus-position test. One code at two occurrences with different nearest sources, and one source at different lengths giving the same code, means the back-reference is a content fingerprint, not an offset. Do not spend a round trying to make it point somewhere.
- **Downstream redundancy:** image quantisation and Huffman tables, archive CRCs, and rendered output can pin unknown bytes. They validate consistency, not truth: a valid downstream bitstream is not proof that the content is correct.
- **Primitive budget:** cap the hunt at three hypothesis families, then report the exact blocking primitive and the evidence that would settle it, instead of guessing again.

## Extended PDF, Office Macro & Email Tooling (Atlas)

- **PDF deep inspection:** Complement `qpdf`/`pdfdetach`/`pdf-parser` with `peepdf` (interactive object/JS tree), `pdfcpu` (validation, attachments, annotations), `Origami`, and `pdfimages -list`.
- **Office & RTF deobfuscation:** `msoffcrypto-tool` (decrypt password-protected OOXML/OLE2 once password is recovered), `XLMMacroDeobfuscator` (Excel 4.0 XLM macros), `pcodedmp` (VBA p-code stomping detection), `oleid`/`olemeta`/`oletimes`/`oleobj`/`rtfobj`, and `OffVis`.
- **Email & archives:** `emlAnalyzer`, `msgconvert`, `readpst`/`pffexport` (`libpff`) for `.eml`/`.msg`/`.pst`/`.ost`; `zipdetails` to spot ZIP extra fields, comment payloads, or spoofed compression flags.

## Broken ZIP: read the central directory raw

- `NotImplementedError: zip file version` (or any extractor dying at the central directory) is a signal to walk `PK\x01\x02` records yourself: stride is 46 + name + extra + comment length, and every fixed-width field is readable.
- Dump each field as hex and ASCII before judging; a malformed `version made by` only breaks the extractor, not the record layout.
- Valid local-header CRC-32 values over payloads that are near-uniform across `string.printable` mean author filler, not ciphertext; a trailing `0xAA` run is deliberate padding that marks the message end.
- Verify by rebuilding a synthetic archive with the same construction and re-deriving the message from it.
