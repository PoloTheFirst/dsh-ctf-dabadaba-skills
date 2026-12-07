#!/usr/bin/env node
/**
 * Deterministic index.json generator for the CTF skill registry.
 *
 * Reads every skills/<name>/SKILL.md frontmatter with the same yaml parser the
 * plugin uses, then emits a stable, hand-edit-free JSON catalog. `--check`
 * exits non-zero when the file on disk differs from the generated text.
 */
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse as parseYaml } from 'yaml';

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const INDEX_PATH = join(ROOT, 'index.json');
const GENERATED_AT = '2026-12-07T00:00:00Z';

/** Stable, human-curated search terms per category (no runtime derivation drift). */
const CATEGORY_KEYWORDS = {
  'ai-ml': ['llm-security', 'model-artifacts', 'adversarial-ml'],
  api: ['graphql', 'jwt', 'grpc', 'websocket'],
  blockchain: ['evm', 'solidity', 'solana', 'defi'],
  cloud: ['kubernetes', 'container', 'iam', 'active-directory'],
  crypto: ['rsa', 'ecc', 'lattice', 'zkp'],
  forensics: ['dfir', 'memory-dump', 'disk-image', 'registry'],
  'game-vm': ['game-boy', 'emulator', 'rom', 'bytecode-vm'],
  hardware: ['firmware', 'uefi', 'can-bus', 'sdr'],
  jail: ['pyjail', 'sandbox-escape', 'seccomp', 'gtfobins'],
  live: ['attack-defense', 'koth', 'sla', 'patching'],
  malware: ['unpacking', 'c2', 'yara', 'sandbox'],
  misc: ['encodings', 'esolang', 'sat-solver', 'isbn'],
  mobile: ['android', 'apk', 'ios', 'frida'],
  network: ['pcap', 'tls', 'wifi', 'scada'],
  osint: ['geolocation', 'archives', 'metadata', 'social-media'],
  ppc: ['optimization', 'cp-sat', 'profiling', 'algorithms'],
  pwn: ['buffer-overflow', 'rop', 'heap', 'kernel'],
  reverse: ['disassembly', 'ghidra', 'decompiler', 'anti-debug'],
  science: ['quantum', 'bioinformatics', 'chemistry', 'astronomy'],
  stego: ['lsb', 'polyglot', 'audio-stego', 'unicode'],
  web: ['sqli', 'xss', 'ssrf', 'deserialization'],
  workflow: ['triage', 'routing', 'evidence-ledger', 'ctf-intake'],
  writeup: ['reporting', 'flag-redaction', 'reproducibility'],
};

function listPayload(skillDir, sub) {
  const subDir = join(skillDir, sub);
  if (!existsSync(subDir)) return [];
  const out = [];
  const walk = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      if (entry.name === '__pycache__' || entry.name.endsWith('.pyc')) continue;
      const full = join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (entry.isFile()) out.push(relative(skillDir, full).split('\\').join('/'));
    }
  };
  walk(subDir);
  return out.sort();
}

export function buildIndex() {
  const pkg = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'));
  const skillsRoot = join(ROOT, 'skills');
  const names = readdirSync(skillsRoot, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort();
  const skills = names.map((name) => {
    const skillDir = join(skillsRoot, name);
    const raw = readFileSync(join(skillDir, 'SKILL.md'), 'utf8');
    const fm = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/u.exec(raw);
    if (!fm) throw new Error(`skills/${name}/SKILL.md missing frontmatter`);
    const data = parseYaml(fm[1]) ?? {};
    const category = data?.metadata?.category;
    if (typeof category !== 'string') throw new Error(`skills/${name}/SKILL.md missing metadata.category`);
    return {
      name,
      category,
      description: String(data.description ?? '').trim(),
      path: `skills/${name}`,
      entrypoint: `skills/${name}/SKILL.md`,
      references: listPayload(skillDir, 'references'),
      scripts: listPayload(skillDir, 'scripts'),
      keywords: [category, ...(CATEGORY_KEYWORDS[category] ?? [])],
    };
  });
  return {
    version: pkg.version,
    generated_at: GENERATED_AT,
    repository: 'https://github.com/PoloTheFirst/dsh-ctf-dabadaba-skills',
    domain: 'ctf',
    total_skills: skills.length,
    skills,
  };
}

export function renderIndex() {
  return JSON.stringify(buildIndex(), null, 2) + '\n';
}

const isDirectRun = process.argv[1] && resolve(process.argv[1]) === resolve(fileURLToPath(import.meta.url));
if (isDirectRun) {
  const text = renderIndex();
  if (process.argv.includes('--check')) {
    const current = existsSync(INDEX_PATH) ? readFileSync(INDEX_PATH, 'utf8') : '';
    if (current !== text) {
      console.error('index.json is stale: run node scripts/generate-index.mjs');
      process.exit(1);
    }
    console.log('index.json is up to date');
  } else {
    writeFileSync(INDEX_PATH, text);
    console.log(`index.json written (${text.length} bytes)`);
  }
}
