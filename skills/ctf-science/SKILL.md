---
name: ctf-science
description: Analyzes scientific, quantum, bioinformatics, chemistry, astronomy, physics, and healthcare CTF datasets (QASM, FASTA/BAM/VCF, SMILES/PDB, FITS, DICOM/FHIR) using Qiskit/Cirq/Stim, Biopython/samtools/BLAST, RDKit/Open Babel, Astropy/DS9/uproot, and pydicom. Use for science-themed CTF artifacts.
license: MIT
compatibility: python3 >= 3.10; optional qiskit, qiskit-aer, cirq, pennylane, stim, pytket, qutip, biopython, pysam, seqkit, samtools, bcftools, blast, rdkit, openbabel, astropy, healpy, skyfield, uproot, pydicom, dcmtk, nibabel.
metadata:
  category: science
  version: "1.4.0"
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

## References

- [references/quantum-bio-chem-astro.md](references/quantum-bio-chem-astro.md) — Concrete parser snippets and workflow checklists for Quantum, Bioinformatics, Chemistry, Astronomy/Physics, and Healthcare/DICOM CTF artifacts.
