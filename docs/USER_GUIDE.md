<p align="center"><img src="../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">User Guide</h1>

<p align="center"><a href="../README.md">DSH CTF Dabadaba Skills</a> · <a href="README.md">Guides</a> · <a href="STATUS.md">Release guide</a> · <a href="VERSIONS.md">Versions</a></p>

Complete installation, prerequisite setup, configuration, verification, and troubleshooting guide for `dsh-ctf-dabadaba-skills` (`v1.8.3`).

---

## 1. Runtime Prerequisites

| Requirement | Minimum Version | Check Command |
| :--- | :--- | :--- |
| DeepSeek Harness (`@deepseek-ai/dsh`) | `>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0 || >=0.3.0-rc.0 <0.4.0-0` (verified `0.2.2-rc.5`, `0.2.3-alpha.2`, `0.2.3`, `0.2.9`, `0.3.0-rc.3`) | `dsh --version` |
| Node.js | `>=20.11.0` | `node --version` |
| pnpm | `>=9` | `pnpm --version` |
| Python 3 (for bundled scripts) | `>=3.10` | `python3 --version` |

### Optional Domain CTF Tooling

The 16 bundled helper scripts (`jwt_inspect.py`, `crypto_triage.py`, `der_ec.py`, `artifact_triage.py`, `jail_static_matrix.py`, `payload_shape.py`, `patch_check.py`, `decode_chain.py`, `pickle_forge.py`, `pcap_triage.py`, `pwn_scaffold.py`, `binary_triage.py`, `vm_recover.py`, `science_probe.py`, `flag_ledger.py`, `writeup_check.py`) use the Python 3 standard library only. Ten are read-only analyzers; `der_ec.py`, `pwn_scaffold.py` and `pickle_forge.py` write an artefact only to an explicit `--out` path; `flag_ledger.py` appends candidate digests to a ledger file; `patch_check.py` replays operator-supplied probe commands, and `writeup_check.py` executes manifest steps and can write a redacted report. Install domain CLI tools as needed for your active CTF categories (see [docs/TOOL_CATALOG.md](TOOL_CATALOG.md) for the complete 400+ tool list and base-image smoke test):

#### Arch Linux / CachyOS

```bash
# Core RE, Forensics, Web, Hardware & OSINT tools
sudo pacman -S --needed \
  python gdb binutils radare2 wireshark-cli sleuthkit binwalk \
  perl-image-exiftool steghide sox zbar ffuf curl jq bind whois sigrok-cli squashfs-tools

# Python crypto/constraint libraries (prefer a project venv or uv)
python3 -m venv ~/.venvs/ctf
~/.venvs/ctf/bin/pip install pycryptodome sympy gmpy2 z3-solver volatility3 pwntools slither-analyzer
```

#### Debian / Ubuntu

```bash
sudo apt-get update && sudo apt-get install -y \
  python3 python3-venv gdb binutils radare2 tshark sleuthkit binwalk \
  libimage-exiftool-perl steghide sox zbar-tools curl jq dnsutils whois sigrok-cli squashfs-tools

python3 -m venv ~/.venvs/ctf
~/.venvs/ctf/bin/pip install pycryptodome sympy gmpy2 z3-solver volatility3 pwntools slither-analyzer
```

For `ctf-blockchain`, install Foundry via `foundryup` (`forge`, `cast`, `anvil`). For `ctf-reverse` decompilation, install Ghidra (`analyzeHeadless`) and `jadx`/`apktool`.

---

## 2. Installing the DSH Plugin

### Option A — DSH Market, Release Tarball, or CLI (`dsh plugin add`)

```bash
# Recommended: prebuilt GitHub Release tarball (zero build approval needed)
dsh plugin --profile web add https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills/releases/download/v1.8.3/dsh-ctf-dabadaba-skills-1.8.3.tgz

# Or directly from GitHub main branch
dsh plugin --profile web add github:PoloTheFirst/dsh-ctf-dabadaba-skills#main
```

*(In **DSH Desktop** or `dsh web` with `dshmarket` installed, open **Plugins → Plugin Market** and install `PoloTheFirst/dsh-ctf-dabadaba-skills` in one click; or use **Plugins → Add plugin** with the tarball URL or `github:PoloTheFirst/dsh-ctf-dabadaba-skills#main`.)*

### Option B — Non-Persistent `--patch` Overlay

Create `local-ctf.patch.yml` pointing at a local clone:

```yaml
- insert:
    - id: dsh-ctf-dabadaba-skills
      name: /absolute/path/to/dsh-ctf-dabadaba-skills/lib/index.js
      config:
        categories:
          blockchain: true
          hardware: true
          science: true
```

Launch or inspect with:

```bash
dsh --profile web --patch ./local-ctf.patch.yml --dump-config
```

### Option C — Standalone Copy (No DSH Plugin)

```bash
cp -r skills/* ~/.dsh/skills/
```

---

## 3. Plugin Configuration Reference

In your profile's `cordis.patch.yml` (remember DSH replaces the `config` block rather than deep-merging partial keys):

```yaml
- id: dsh-ctf-dabadaba-skills
  name: dsh-ctf-dabadaba-skills
  config:
    providerName: dsh-ctf-dabadaba-skills
    categories:
      ai-ml: true
      api: true
      blockchain: true
      cloud: true
      crypto: true
      forensics: true
      game-vm: true
      hardware: true
      jail: true
      live: true
      malware: true
      misc: true
      mobile: true
      network: true
      osint: true
      ppc: true
      pwn: true
      reverse: true
      science: true
      stego: true
      web: true
      workflow: true
      writeup: true
    disabledSkills:
      - ctf-osint
    overrides:
      ctf-misc:
        modelInvocable: false
        userInvocable: true
```

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `providerName` | `string` | `"dsh-ctf-dabadaba-skills"` | Unique provider label in `ctx.skills`. |
| `skillsDir` | `string` | `""` | Optional absolute path overriding the packaged `skills/` root. |
| `categories` | `object` | All `true` | Enable or disable any of the 23 skill categories. |
| `disabledSkills` | `string[]` | `[]` | Exact kebab-case skill names to omit from registration. |
| `overrides` | `Record<string, object>` | `{}` | Override `description`, `modelInvocable`, or `userInvocable` per skill. |

---

## 4. Verification & Usage

1. **Confirm plugin wiring:**
   ```bash
   dsh --profile web --dump-config | grep -A 5 "dsh-ctf-dabadaba-skills"
   ```
2. **Automatic vs. Explicit Invocation:**
   - **Automatic:** Ask a domain question (e.g., *"Inspect this PCAP and memory dump"*); DSH matches startup descriptions and loads `ctf-network` / `ctf-forensics` on demand.
   - **Explicit Slash Command:** Type `/ctf-crypto`, `/ctf-reverse`, `/ctf-triage`, `/ctf-ppc`, `/ctf-science`, `/ctf-live`, `/ctf-writeup`, etc., directly in the DSH prompt to inject that skill immediately.
   - **Local Overrides:** Placing a custom `SKILL.md` in `<project>/.dsh/skills/ctf-web/SKILL.md` (rank `100`) automatically overrides the bundled plugin version (rank `600`).

---

## 5. Troubleshooting

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| Plugin skipped on boot with compatibility warning | Running DSH version outside the declared range (`>=0.2.2-rc.1 <0.3.0-0 || >=0.2.3-alpha.0 <0.3.0-0 || >=0.3.0-rc.0 <0.4.0-0`) | Upgrade DSH or check `dsh --version`; review `dsh plugin --profile <name> allow-version <package@version> --dsh-version <exact> --accept-risk` only if intentionally testing an unlisted version. |
| Skill missing from `/skill` menu | Disabled via `categories`, `disabledSkills`, or `overrides.<name>.userInvocable: false` | Check your profile's `cordis.patch.yml` and run `dsh --dump-config`. |
| `skillsDir` throws on startup | Relative path supplied in `config.skillsDir` | Leave `skillsDir` unset (recommended) or pass an absolute path. |
| Local model picks `ctf-misc` too often | Broad prompt with ambiguous wording | Start with `/ctf-triage` or set `overrides.ctf-misc.modelInvocable: false` to make `ctf-misc` explicit-only. |
