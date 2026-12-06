# Quantum, Bioinformatics, Chemistry, Astronomy & Healthcare Reference

## 1. Quantum Computing (`.qasm`, Circuits, Stabilizers)

- **Core tools:** `Qiskit` / `Qiskit Aer`, `Cirq`, `PennyLane`, `QuTiP`, `pytket`, `stim` (fast Clifford/stabilizer circuits), `qsim`, `ProjectQ`, `OpenQASM` 2.0/3.0.
- **Common CTF patterns:**
  - **OpenQASM circuit simulation:** Load with `QuantumCircuit.from_qasm_file("chall.qasm")` in Qiskit; inspect `Statevector.from_instruction(qc)` for exact amplitudes before running shot-based measurement.
  - **Qubit endianness pitfall:** Qiskit orders bitstrings `q_{n-1}...q_0` (rightmost is `q0`), whereas Cirq and textbooks often print `q_0...q_{n-1}`. Always verify bit order on a small known basis state!
  - **Gate decomposition & inverse:** For a noiseless unitary circuit without mid-circuit measurements, applying `qc.inverse()` recovers the input basis state directly.
  - **State tomography & Pauli expectations:** Recover Bloch-sphere angles `(theta, phi)` from `X`, `Y`, `Z` measurement basis counts.
  - **Clifford / error-correction puzzles:** Use `stim.Circuit` for large stabilizer / surface-code challenges where full statevector simulation (`2^n`) would blow up RAM.

## 2. Bioinformatics (FASTA, FASTQ, BAM/SAM, VCF, Proteins)

- **Core tools:** `Biopython` (`Bio.SeqIO`, `Bio.Seq`), `pysam`, `seqkit`, `samtools`, `bcftools`, `bwa`, `minimap2`, `BLAST`, `HMMER`, `EMBOSS`, `FastQC`, `Trimmomatic`, `SPAdes`, `Prokka`, `MAFFT`, `IQ-TREE`, `IGV`, `SnapGene`/`Benchling`.
- **First-pass commands:**
  ```bash
  seqkit stats reads.fasta
  samtools flagstat aligned.bam && samtools view aligned.bam | head
  bcftools stats variants.vcf.gz
  ```
- **Common CTF patterns:**
  - **Base-4 DNA encoding:** Map `A/C/G/T` (2 bits/base, 24 permutations!) to ASCII bytes, or decode codon triplets via the standard genetic code across all 6 reading frames (3 forward + 3 reverse-complement).
  - **Hidden data in FASTQ quality scores or SAM auxiliary tags:** Inspect Phred quality strings and optional SAM/BAM fields (`pysam.AlignmentFile`).
  - **Reference alignment / variant diff:** Diff sample sequences against the exact reference genome/plasmid (`bwa` + `samtools` + `bcftools`)—flags are often embedded in SNPs/indels or inserted ORFs.
  - **Sequence identification:** Query unknown biological sequences via `BLAST` or protein families via `HMMER`.

## 3. Chemistry & Materials (SMILES, InChI, SDF, PDB, CIF)

- **Core tools:** `RDKit`, `Open Babel` (`obabel`), `PyMOL`, `Avogadro`, `ASE`, `pymatgen`, online lookups (`PubChem`, `ChEMBL`).
- **Quick RDKit inspection:**
  ```python
  from rdkit import Chem
  mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")
  print(Chem.MolToInchiKey(mol), Chem.MolToSmiles(mol, canonical=True))
  ```
- **Common CTF patterns:**
  - **Structure-to-identifier mapping:** Canonicalize SMILES/SDF/PDB to `InChIKey` or IUPAC name, then look up via PubChem/ChEMBL.
  - **PDB/CIF metadata & atom coordinates:** Inspect `HEADER`/`REMARK`/`SEQRES` lines; 3D atom `(x, y, z)` coordinates sometimes spell characters when projected onto XY/XZ/YZ planes (`matplotlib` scatter plot or `PyMOL`).
  - **Substructure / fingerprint matching:** Use RDKit Morgan fingerprints or SMARTS patterns to match functional groups.

## 4. Astronomy, Satellites & Particle Physics (FITS, TLE, ROOT)

- **Core tools:** `Astropy`, `SunPy`, `healpy`, `SAOImage DS9`, `cfitsio`, `Stellarium`, `Skyfield`, `poliastro`, `SGP4`, `ROOT`, `uproot` (pure-Python ROOT reader).
- **FITS inspection:**
  ```python
  from astropy.io import fits
  with fits.open("sky.fits") as hdul:
      hdul.info()
      for i, hdu in enumerate(hdul):
          print(f"--- HDU {i} ---", repr(hdu.header))
  ```
  - Check **all** HDUs (images + binary tables), WCS coordinates, `COMMENT`/`HISTORY` cards, and log/asinh stretches in `SAOImage DS9` or `matplotlib` (linear scaling often hides faint signals).
- **Particle physics (`.root`):** Inspect trees and branches without full CERN ROOT installation via `uproot.open("data.root").keys()`.
- **Orbital mechanics:** Propagate Two-Line Elements (TLE) with `Skyfield` / `SGP4` to compute ground tracks, pass times, or Doppler curves; record UTC epoch carefully.

## 5. Healthcare & Medical Data (DICOM, NIfTI, HL7/FHIR)

- **Core tools:** `pydicom`, `DCMTK` (`dcmdump`, `dcm2pnm`), `Orthanc`, `nibabel` (NIfTI `.nii`/`.nii.gz` and BIDS datasets), `HAPI FHIR`.
- **DICOM inspection:**
  ```bash
  dcmdump scan.dcm | head -n 80
  python3 -c 'import pydicom; ds=pydicom.dcmread("scan.dcm"); print(ds)'
  ```
  - Check private DICOM tags (odd group numbers), multi-frame pixel slices (`ds.pixel_array`), and window/level contrast adjustments—text or QR codes may sit in a single slice or Hounsfield-unit range.
  - For `.nii`/`.nii.gz` volumes, slice along all 3 orthogonal axes (axial, sagittal, coronal) with `nibabel` + `matplotlib`.
  - Never use real patient PHI in labs; CTF datasets use synthetic/anonymized phantoms only.
