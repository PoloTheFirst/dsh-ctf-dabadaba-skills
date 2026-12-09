---
name: ctf-science
description: Analyzes scientific, quantum, bioinformatics, chemistry, astronomy, physics, and healthcare CTF datasets (QASM, FASTA/BAM/VCF, SMILES/PDB, FITS, DICOM/FHIR) using Qiskit/Cirq/Stim, Biopython/samtools/BLAST, RDKit/Open Babel, Astropy/DS9/uproot, and pydicom. Use for science-themed CTF artifacts.
license: MIT
compatibility: python3 >= 3.10; optional qiskit, qiskit-aer, cirq, pennylane, stim, pytket, qutip, biopython, pysam, seqkit, samtools, bcftools, blast, rdkit, openbabel, astropy, healpy, skyfield, uproot, pydicom, dcmtk, nibabel.
metadata:
  category: science
  version: "1.5.1"
  upstream: "CTF Tooling Atlas (MIT, authored clean-room)"
---

# CTF Science: Quantum, Bio, Chemistry, Astronomy & Healthcare

Science-themed CTFs encode flags or logic inside standard domain formats. Identify the exact scientific format, coordinate convention, and units first—use established domain parsers rather than hand-rolling brittle parsers.

## Step 1 — Identify Domain Format & Probe Tooling

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
file -b artifact.* && head -c 256 artifact.* | xxd
python3 -c '
for m in ("qiskit", "cirq", "stim", "Bio", "pysam", "rdkit", "astropy", "uproot", "pydicom", "nibabel"):
    try: __import__(m); print("ok", m)
    except Exception: print("missing", m)
'
```

| Artifact / Extension | Domain | Primary Libraries & Tools |
| :--- | :--- | :--- |
| `.qasm`, circuit JSON, Pauli/stabilizer tables | Quantum computing | `Qiskit`/`Qiskit Aer`, `Cirq`, `PennyLane`, `QuTiP`, `pytket`, `stim`, `OpenQASM` |
| `.fasta`, `.fastq`, `.bam`, `.sam`, `.vcf`, `.gbk` | Bioinformatics | `Biopython`, `pysam`, `seqkit`, `samtools`, `bcftools`, `BLAST`, `HMMER`, `MAFFT`, `IQ-TREE`, `IGV` |
| `.smiles`, `.sdf`, `.mol`, `.pdb`, `.cif`, `InChI` | Chemistry & materials | `RDKit`, `Open Babel`, `PyMOL`, `PubChem`/`ChEMBL`, `ASE`, `pymatgen` |
| `.fits`, `.fit`, `.root`, TLE / orbital ephemerides | Astronomy & physics | `Astropy`, `SunPy`, `healpy`, `SAOImage DS9`, `cfitsio`, `Skyfield`, `Stellarium`, `ROOT`/`uproot` |
| `.dcm` (DICOM), `.nii`/`.nii.gz`, HL7/FHIR JSON | Healthcare & medical imaging | `pydicom`, `DCMTK` (`dcmdump`), `Orthanc`, `nibabel` (NIfTI/BIDS), `HAPI FHIR` |

## Step 2 — Domain-Safe Analysis Principles

1. **Inspect headers and metadata first:** FITS headers (`astropy.io.fits`), DICOM tags (`dcmdump`/`pydicom`), FASTA descriptions, PDB `REMARK` records, and ROOT branch schemas frequently carry hidden fields, coordinate origins, or encoded payloads.
2. **Verify units, endianness, and conventions:** Confirm bit ordering in quantum registers (Qiskit little-endian qubit ordering vs Cirq big-endian), 0-based vs 1-based genomic coordinates (BED vs VCF/GFF), WCS celestial axes (RA/Dec J2000), and DICOM rescale slope/intercept.
3. **Simulate before assuming hardware noise:** For quantum circuits, inspect the exact statevector/unitary or stabilizer tableau (`Qiskit Aer`, `stim`) before adding shot-noise sampling.
4. **Cross-verify with a second domain check:** Translate DNA codons across all 6 reading frames (forward + reverse complement), canonicalize SMILES/InChI keys before lookup, and inspect multi-extension FITS HDUs.

## Step 3 — Offline Drill (practice, self-graded)

Friction closed: reaching for `pydicom`/`biopython`/`h5py` on a machine that has none of them, then mistaking a missing import for a missing vulnerability. Identify by magic and grammar with the standard library first.

```bash
python3 scripts/science_probe.py challenge.dcm secs.fasta model.h5
```

Pass condition: the probe names each format from bytes rather than extension and prints structure you can check against the handout - record count and residue lengths (FASTA), parsed tag count plus private groups (DICOM), superblock version and local-heap names (HDF5).

Then prove a two-bit-per-base decode round-trips, the channel THCon/2024/misc/AliSec uses:

```bash
python3 - <<'PY' > /tmp/two_bit.fasta
msg, inv = b'round-trip-check', {0: 'A', 1: 'C', 2: 'G', 3: 'T'}
bits = ''.join(format(b, '08b') for b in msg)
print('>two_bit_map AC=01')
print(''.join(inv[int(bits[i:i + 2], 2)] for i in range(0, len(bits), 2)))
PY
python3 scripts/science_probe.py /tmp/two_bit.fasta
```

Pass condition: re-encoding the decoded pairs reproduces the original bytes byte for byte before you trust any decode. Still unsolvable offline: BLAST/UniProt and PubChem/ChEMBL lookups, and any challenge whose answer lives in a hosted reference database.
## Scripts

- [scripts/science_probe.py](scripts/science_probe.py) — Read-only stdlib triage probe: identifies FASTA/FASTQ, VCF, SMILES/InChI, PDB, FITS, DICOM, HDF5 and OpenQASM by magic, grammar or extension and prints a structure summary. Run it before installing domain parsers.

## References

- [references/scientific-data-formats.md](references/scientific-data-formats.md) — First-bytes identification, stdlib-only payload reach and typical CTF covert channels for FASTA/FASTQ, VCF, SMILES/InChI, PDB, FITS, DICOM, HDF5 and OpenQASM, plus the three corpus anchors that motivated it.
- [references/quantum-bio-chem-astro.md](references/quantum-bio-chem-astro.md) — Concrete parser snippets and workflow checklists for Quantum, Bioinformatics, Chemistry, Astronomy/Physics, and Healthcare/DICOM CTF artifacts.
