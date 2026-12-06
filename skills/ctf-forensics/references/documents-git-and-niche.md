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

## Extended PDF, Office Macro & Email Tooling (Atlas)

- **PDF deep inspection:** Complement `qpdf`/`pdfdetach`/`pdf-parser` with `peepdf` (interactive object/JS tree), `pdfcpu` (validation, attachments, annotations), `Origami`, and `pdfimages -list`.
- **Office & RTF deobfuscation:** `msoffcrypto-tool` (decrypt password-protected OOXML/OLE2 once password is recovered), `XLMMacroDeobfuscator` (Excel 4.0 XLM macros), `pcodedmp` (VBA p-code stomping detection), `oleid`/`olemeta`/`oletimes`/`oleobj`/`rtfobj`, and `OffVis`.
- **Email & archives:** `emlAnalyzer`, `msgconvert`, `readpst`/`pffexport` (`libpff`) for `.eml`/`.msg`/`.pst`/`.ost`; `zipdetails` to spot ZIP extra fields, comment payloads, or spoofed compression flags.
