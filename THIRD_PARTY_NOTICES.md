# Third-Party Notices & Upstream Attribution

`dsh-ctf-dabadaba-skills` is licensed under the **MIT License** ([LICENSE](LICENSE)). All skills were audited, refactored, modernized, and rewritten to comply with AAIF `agentskills.io` and DeepSeek Harness (`@deepseek-ai/dsh`) contracts.

## Upstream Skill & Design Sources

| Upstream Project | Author / Maintainer | License | Relationship to `dsh-ctf-dabadaba-skills` |
| :--- | :--- | :--- | :--- |
| [ljagiello/ctf-skills](https://github.com/ljagiello/ctf-skills) | Lukasz Jagiello | MIT | Audited baseline for `ctf-ai-ml`, `ctf-crypto`, `ctf-forensics`, `ctf-malware`, `ctf-misc`, `ctf-osint`, `ctf-pwn`, `ctf-reverse`, and `ctf-web`. Rewritten for DSH flags, `<250`-line budgets, `references/` disclosure, and 2026 tooling. |
| [Cristallin2006/DSH-CTF-Mode](https://github.com/Cristallin2006/DSH-CTF-Mode) | Cristallin2006 (with portions from zhaoxuya520/reverse-skill) | MIT | Conceptual methodology reference for evidence-ledger triage (`ctf-triage`), PCAP/RE checklists, and DSH skill integration. Proprietary runtime hooks and vendored engines were excluded. |
| [naravid19/claude-ctf-skills](https://github.com/naravid19/claude-ctf-skills) | naravid19 | MIT | Specialist routing pattern reference for `ctf-jail`; no files copied. |
| [mukul975/anthropic-cybersecurity-skills](https://github.com/mukul975/anthropic-cybersecurity-skills) | mukul975 | MIT | Schema shape reference for the generated `index.json` registry; no files copied. |
| [EvanThomasLuke/Awesome-AI-Hacking-Agents](https://github.com/EvanThomasLuke/Awesome-AI-Hacking-Agents) | Evan Thomas Luke | MIT | Agentic attack taxonomy reference for `ctf-jail` and `ctf-ai-ml`; no files copied. |
| [SeaOf0/dsh-redteam-model](https://github.com/SeaOf0/dsh-redteam-model) | SeaOf0 and contributors | MIT | Topic coverage reference for the `ctf-web`, `ctf-crypto`, `ctf-pwn`, `ctf-reverse` and `ctf-forensics` references added in 1.8.0, and for the flag-ledger, stuck-threshold and endgame ideas in `ctf-writeup`/`ctf-triage`. All text rewritten and shortened to this repository 150-line budget. |

CC BY-SA sources (ctf-wiki.org, hacktricks.wiki, PayloadsAllTheThings, and SecLists) are referenced by link only: no text from those sources is reproduced in this repository.

## Runtime & Build Dependencies

| Package | Scope | License | Role |
| :--- | :--- | :--- | :--- |
| `@deepseek-ai/cordis` | Peer / Dev | MIT | Cordis plugin context and `ctx.effect()` lifecycle |
| `@deepseek-ai/dsh-skill` | Peer / Dev | MIT | DSH `ctx.skills` provider registry contract (`BUNDLED_SKILL_RANK`) |
| `@deepseek-ai/schemastery` | Runtime | MIT | Typed plugin `Config` schema validation |
| `yaml` | Runtime | ISC | YAML frontmatter parser for `SKILL.md` discovery |
