# Scientific Data Formats: Identification, Stdlib Reach and Covert Channels

Companion to `quantum-bio-chem-astro.md`. Domain libraries are convenient but optional: every
format below is reachable with `struct`, `gzip`, `zlib` and text parsing. Each section gives the
first-bytes test, a stdlib-only path to the payload, and the covert channels that recur in CTFs.
Treat extensions as hints; the grammar decides.

## 0. First-Bytes Ladder

| Offset 0 evidence | Format | Confidence |
| :--- | :--- | :--- |
| `89 48 44 46 0D 0A 1A 0A` | HDF5 superblock | decisive |
| `SIMPLE  =` or `XTENSION=` at card 0 | FITS | decisive |
| `DICM` at offset 128 | DICOM Part 10 | decisive |
| `OPENQASM 2.0;` or `OPENQASM 3` | OpenQASM source | decisive |
| `##fileformat=VCF` | VCF | decisive |
| `InChI=1S/` or `InChI=1/` | InChI | decisive |
| `1F 8B` | gzip or BGZF wrapper | wrapper only |
| `>` at column 0 | FASTA | strong |
| `@` at column 0 plus a 4-line rhythm | FASTQ | strong |
| `ATOM  `, `HETATM` or `HEADER` at column 0 | PDB | strong |
| 4-byte tag then 2 ASCII VR letters, or 4-byte tag then a bounded 32-bit length | DICOM dataset | heuristic |

## 1. FASTA and FASTQ

- Grammar: a FASTA record is `>` plus header text to end of line, then sequence lines until the next
  `>` or end of file. FASTQ is a strict four-line rhythm: `@` header, sequence, `+` separator, and a
  quality string whose length equals the sequence length.
- Identify: first byte `>` (FASTA) or `@` (FASTQ) validated by the four-line check; a `.gz` wrapper
  starts `1F 8B`, and BGZF adds a `BC` extra field plus a `BSIZE` total-size field.
- Stdlib reach: decode as text, split on header lines, then report record count, per-record lengths,
  line-wrap widths, alphabet, GC fraction, duplicate names, and for FASTQ the Phred range
  (ASCII minus 33) and mean quality. `gzip.open` reads the wrapped forms.
- Covert channels: two bits per base (A/C/G/T admits 24 consistent mappings, so try all of them),
  codon translation in all six frames, payload in wrap widths or record order, header free text,
  homopolymer run lengths, and quality strings used as an obfuscated byte stream.

## 2. VCF

- Grammar: `##` meta lines, one `#CHROM POS ID REF ALT QUAL FILTER INFO FORMAT <sample...>` header,
  then tab-separated records. The `##fileformat=VCFv4.x` line is the tell.
- Identify: `##fileformat=VCF` at byte 0 after an optional gzip/BGZF wrapper; a `.vcf.gz` is usually
  BGZF, so decompress by block rather than assuming one gzip member.
- Stdlib reach: skip `#` lines, split on tabs, parse `INFO` as `key=value` pairs separated by `;`,
  parse `FORMAT` keys and each sample column, and collect the genotype vocabulary (`0/1`, `1|0`,
  `./.`), allele sets, POS deltas and QUAL decimals.
- Covert channels: genotype digits as base-4 or decimal digits, phased `|` versus unphased `/` as a
  bit, presence or absence of INFO flags as bits, the ID column as free text, sample column order,
  REF/ALT allele cycling, and POS gaps.

## 3. SMILES, InChI and SDF

- Grammar: SMILES is single-line ASCII graph notation: element tokens (`C`, `Cl`, `[NH4+]`), bonds
  (`-`, `=`, `#`, `:`, `/`, `\`), branches `(...)`, ring closures as digit pairs, aromatic lowercase.
  InChI is layered text starting `InChI=1S/` (standard) or `InChI=1/` (non-standard). SDF/MOL has a
  counts line and records separated by `$$$$`.
- Identify: `InChI=1S/` is decisive. SMILES has no magic, so require one line dominated by SMILES
  tokens with balanced parentheses and paired ring digits.
- Stdlib reach: count atom tokens per element, ring-closure digits, stereo markers (`@`, `@@`, `/`,
  `\`), charges and isotope brackets; read SDF `> <field>` data blocks. Canonicalisation needs a
  chemistry library, so compare canonical and isomeric strings only when one is available.
- Covert channels: atom write order versus canonical order is a permutation, isotope and charge
  digits, explicit hydrogens, reused ring numbers, SDF data fields and 3D coordinates, and the InChI
  `/t`, `/m`, `/s` and `/i` layers.

## 4. PDB

- Grammar: fixed-column text records: `HEADER`, `REMARK`, `SEQRES`, `CRYST1`, `MODEL`/`ENDMDL`,
  `ATOM`/`HETATM`, `TER`, `CONECT`, `MASTER`. mmCIF is the modern `data_` plus `_atom_site.` loop.
- Identify: `ATOM  `, `HETATM` or `HEADER` at column 0 with the 80-column rhythm; a file starting
  `data_` is mmCIF, not PDB.
- Stdlib reach: slice by 1-based inclusive columns, never by whitespace: record 1-6, serial 7-11,
  atom name 13-16, altLoc 17, resName 18-20, chainID 22, resSeq 23-26, x 31-38, y 39-46, z 47-54,
  occupancy 55-60, tempFactor 61-66, element 77-78.
- Covert channels: occupancy and B-factor decimals as fractional digits, altLoc letters, chain
  order, `REMARK`/`HISTORY` text, serial gaps, `MODEL` ordering, low-order coordinate digits, and
  `CONECT` adjacency as a graph.

## 5. FITS

- Grammar: 80-byte ASCII header cards accumulated in 2880-byte blocks; an `END` card closes the
  header, then `abs(BITPIX)/8 * NAXIS1 * ... * NAXISn + PCOUNT` data bytes follow, padded to the
  next 2880-byte boundary. One file is a concatenation of HDUs.
- Identify: `SIMPLE  =` (primary) or `XTENSION=` (extension) in the first 80 bytes; FITS is always
  big-endian on disk.
- Stdlib reach: walk `len(data)//2880` blocks, read keyword bytes 0-8, `= ` at 8-10 and the value at
  10-30 (or 31-80), then parse `NAXIS`, `NAXISn`, `BITPIX` (8/16/32/64/-32/-64), `PCOUNT`,
  `GCOUNT`, `BSCALE`, `BZERO`. Apply `value*BSCALE + BZERO` before interpreting integers.
- Covert channels: `COMMENT`/`HISTORY` cards, header-only HDUs (`NAXIS=0`) inserted mid-file, bytes
  after `END` inside the header block, BITPIX reinterpretation, BSCALE/BZERO wrapping, extension
  ordering, and blank keyword names.

## 6. DICOM

- Grammar: optional 128-byte preamble plus `DICM`, then attributes of the form group, element, VR,
  length, value. Explicit VR writes two ASCII VR letters (`UL`, `OB`, `SQ`, `UN`...) and a 2-byte
  length, except long-form VRs (`OB OW OF SQ UT UN` and the later 32-bit set) which use 2 reserved
  bytes plus a 4-byte length. Implicit VR omits the VR: 4-byte tag then 4-byte length. The transfer
  syntax at `(0002,0010)` names the byte order and VR mode.
- Identify: `DICM` at offset 128 is decisive; a preamble-less file still parses as a tag stream, so
  accept a run of at least three self-consistent tags whose lengths stay inside the file.
- Stdlib reach: unpack `HH` then the length; stop at `(FFFE,E000)` items and `(FFFE,E00D)` item
  delimiters; `(7FE0,0010)` pixel data length divided by `rows * columns * bits/8` gives the frame
  count; undefined length `FFFFFFFF` must be walked item by item.
- Covert channels: private tags (odd group) holding small integers or a permutation, `60xx,3000`
  overlays, `(0028,0100)` bits allocated versus bits stored, padding bytes, free-text descriptions,
  group-length elements, and tag order itself.

## 7. HDF5

- Grammar: the 8-byte signature opens a superblock that declares offset and length sizes plus the
  root group entry; groups are B-tree v1 (`TREE`) plus symbol-table nodes (`SNOD`) plus a local heap
  (`HEAP`), or v2 link messages; object headers (`OHDR`, or version byte `01`) carry typed messages
  for datatype, data layout, attributes and filters.
- Identify: signature at offset 0 is decisive; a user block can shift it, so test common offsets and
  report the one that matches.
- Stdlib reach: read the superblock (version, offset size, length size, base address, EOF address),
  count `TREE`/`SNOD`/`HEAP`/`OHDR` signatures, and recover old-style dataset names from the
  null-terminated strings in the local heap data segment. Chunked data with filter id 1 is deflate,
  decodable with `zlib` per chunk.
- Covert channels: attribute strings (`units`, `description`, `title`), dataset names spelling a
  message, chunk order and shape, deflate filters, endianness and string padding, superblock user
  block.

## 8. OpenQASM 2 and 3

- Grammar: `OPENQASM 2.0;` plus `include "qelib1.inc";`, `qreg q[n];`, `creg c[n];`, and gate lines
  ending in `;`. Version 3 uses `qubit[n] q;`, `bit[n] c;`, `stdgates.inc` and typed classical
  declarations. Comments run from `//` to end of line.
- Identify: `OPENQASM` at byte 0; the version token distinguishes the dialects.
- Stdlib reach: strip comments, split on `;`, classify declarations, gate applications and
  `measure q[i] -> c[j]`; invert a circuit by reversing the gate list and inverting each gate
  (`x y z h cx cz swap` are self-inverse; `s`/`sdg`, `t`/`tdg`, `rx(a)`/`rx(-a)` pair up).
- Covert channels: measurement maps as permutations, gate names or parameters spelling ASCII,
  `if(c==k)` classical branches, opaque gate declarations, `reset` placement, register sizes, and
  comment text.

## 9. Working Rules

- Identify first, decode second: record offset, signature and the field that proves the format.
- Never trust an extension, and never trust a declared length without a bounds check.
- Keep a hexdump beside the parse; when a stdlib parser disagrees with a declared size, print both.
- Re-encode only after reproducing the original bytes exactly.

## 10. Corpus Anchors (offline, licence-clean)

- THCon/2024/misc/AliSec ships `secs.fasta`: four `NM_000379.4` XDH mRNA variants of 5802, 5797, 5810 and 5779 characters, and the handout states each character encodes two bits. That is the §1 two-bit-per-base channel: decode by diffing the four records against each other, not by decoding one in isolation, and confirm the mapping by re-encoding to the original bytes.
- Wargames.MY/2024/misc/The_DCM_Meta ships `challenge.dcm` (396 B) plus a 32-element permutation: a §6 private-tag payload where the tag stream is the ciphertext and the permutation is the read order. Parse tags with `struct` before reaching for `pydicom` - the file is small enough to dump whole.
- TexSAW/2026/misc/Model_Heist ships `model.h5` (1 312 112 B): a §7 HDF5 payload where dataset names and attribute strings, not weight tensors, carry the message. Read the superblock and the local heap first; a Keras file with no readable names in the heap is a v2-link-message file and needs a different walk.
