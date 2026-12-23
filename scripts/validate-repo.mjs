#!/usr/bin/env node
/**
 * Fail-closed repository verification suite for dsh-ctf-dabadaba-skills.
 *
 * Validates AAIF SKILL.md compliance, internal 7-digit version-code sync vs.
 * public SemVer isolation, atelier.yaml schema & doc paths, compiled DSH Cordis
 * plugin behavior/disposal, SVG XML validity, script syntax, and secret hygiene.
 */

import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import semver from 'semver';
import { parse as parseYaml } from 'yaml';
import { renderIndex } from './generate-index.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ALLOWED_CATEGORIES = new Set([
  'ai-ml',
  'api',
  'blockchain',
  'cloud',
  'crypto',
  'forensics',
  'game-vm',
  'hardware',
  'jail',
  'live',
  'malware',
  'misc',
  'mobile',
  'network',
  'osint',
  'ppc',
  'pwn',
  'reverse',
  'science',
  'stego',
  'web',
  'workflow',
  'writeup',
]);

const SKILL_NAME_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const SEMVER_BCM_RE = /^(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]?)\.(0|[1-9][0-9]?)(?:-dev\.([1-9][0-9]?))?$/;

const failures = [];
const passes = [];

function pass(label) {
  passes.push(label);
  console.log(`PASS  ${label}`);
}

function fail(label) {
  failures.push(label);
  console.error(`FAIL  ${label}`);
}

function walkFiles(dir, skip = new Set(['node_modules', '.git', '.pnpm-store', '__pycache__', '.ruff_cache', '.mypy_cache'])) {
  const out = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (skip.has(entry.name)) continue;
    const full = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walkFiles(full, skip));
    else if (entry.isFile()) out.push(full);
  }
  return out;
}

function computeInternalVersionCode(version) {
  if (/-rc\b|-alpha\b|-beta\b|\+/i.test(version)) {
    throw new Error(`Unsupported prerelease/build tier in version "${version}" (no RC or +build allowed)`);
  }
  const m = SEMVER_BCM_RE.exec(version);
  if (!m) {
    throw new Error(`Invalid SemVer "${version}" (expected M.m.p or M.m.p-dev.N)`);
  }
  const major = Number(m[1]);
  const minor = Number(m[2]);
  const patch = Number(m[3]);
  const dev = m[4] !== undefined ? Number(m[4]) : null;
  if (major > 2099 || minor > 98 || patch > 98) {
    throw new Error(`Version component exceeds Atelier Cockpit bounds: "${version}"`);
  }
  let code = major * 1_000_000 + minor * 10_000 + patch * 100;
  if (dev !== null) code += dev - 100;
  if (code < 1 || code > 2_100_000_000) {
    throw new Error(`Computed version code out of range: ${code}`);
  }
  return code;
}

// The versioned authoring blueprint is supplied by Cockpit, outside the local inventory.
function localBlueprintEntries(blueprint) {
  const paths = blueprint?.skills;
  const shared = 'skills/project-blueprint';
  if (
    blueprint?.version !== '1.11.0' ||
    !Array.isArray(paths) ||
    !paths.includes(shared) ||
    new Set(paths).size !== paths.length ||
    !paths.every((p) => typeof p === 'string' && /^skills\/[a-z0-9]+(?:-[a-z0-9]+)*$/.test(p))
  ) {
    return null;
  }
  return paths.filter((p) => p !== shared);
}

function checkVersionSyncAndAtelier() {
  const pkg = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'));
  const pubVersion = pkg.version;
  let expectedCode;
  try {
    expectedCode = computeInternalVersionCode(pubVersion);
    pass(`SemVer "${pubVersion}" -> internal 7-digit code ${expectedCode}`);
  } catch (err) {
    fail(`Version math failed: ${err.message}`);
    return { pubVersion, expectedCode: null };
  }

  const atelierRaw = readFileSync(join(ROOT, 'atelier.yaml'), 'utf8');
  const atelier = parseYaml(atelierRaw);
  const allowedTop = new Set([
    'schema_version',
    'project',
    'maintenance',
    'blueprint',
    'docs',
    'drift_rules',
    'versions',
    'couplings',
    'links',
    'governance',
  ]);
  const unknownTop = Object.keys(atelier ?? {}).filter((k) => !allowedTop.has(k));
  if (atelier?.schema_version !== 2 || unknownTop.length > 0
      || atelier.maintenance?.profile !== 'atelier-universe'
      || atelier.maintenance?.release_track !== 'stable'
      || atelier.maintenance?.docs_synced_version !== pubVersion
      || atelier.maintenance?.standards?.icon !== pkg.icon) {
    fail(`atelier.yaml invalid schema, maintenance identity or unknown keys: ${unknownTop.join(', ')}`);
  } else {
    pass('atelier.yaml schema_version=2, release, documentation and icon match the package');
  }

  const versionSpecs = Array.isArray(atelier?.versions) ? atelier.versions : [];
  const codeSpec = versionSpecs.find((v) => v?.id === 'version-code' && v?.kind === 'bcm_version_code');
  const semverSpec = versionSpecs.find((v) => v?.id === 'version-name' && v?.kind === 'semver');
  if (!semverSpec || !codeSpec) {
    fail('atelier.yaml must declare both version-name (semver) and version-code (bcm_version_code)');
  } else {
    if (codeSpec.transform !== 'bcm_version_code') {
      fail(`atelier.yaml version-code transform must be "bcm_version_code", got "${codeSpec.transform}"`);
    }
    const patMatch = /^\^(\d{7})\$$/.exec(codeSpec.pattern ?? '');
    if (!patMatch || Number(patMatch[1]) !== expectedCode) {
      fail(`atelier.yaml version-code pattern "${codeSpec.pattern}" does not match expected ${expectedCode}`);
    } else {
      pass(`atelier.yaml internal version-code matches ${expectedCode}`);
    }
  }

  const versionTxtPath = join(ROOT, 'version.txt');
  if (existsSync(versionTxtPath)) {
    const versionTxt = readFileSync(versionTxtPath, 'utf8').trim();
    if (versionTxt !== pubVersion) {
      fail(`version.txt "${versionTxt}" does not match package.json "${pubVersion}"`);
    } else {
      pass(`version.txt agrees with package.json ("${pubVersion}")`);
    }
  }

  // Validate canonical single-current-release CHANGELOG.md contract
  const changelogText = readFileSync(join(ROOT, 'CHANGELOG.md'), 'utf8');
  const chLines = changelogText.split(/\r?\n/);
  const h2 = chLines.map((l, i) => [i, l]).filter(([, l]) => l.startsWith('## '));
  const h1 = chLines.map((l, i) => [i, l]).filter(([, l]) => l.startsWith('# '));
  const h3 = chLines.map((l, i) => [i, l]).filter(([, l]) => l.startsWith('### ')).map(([, l]) => l.slice(4));
  const expectedSections = ['Added', 'Changed', 'Fixed', 'Removed', 'Tests', 'Verified', 'Known limitations'];
  const nonEmptyLines = chLines.filter((l) => l.trim().length > 0);
  const lastLine = nonEmptyLines[nonEmptyLines.length - 1] ?? '';
  const expectedFooter = `**Version code/name: ${expectedCode} / ${pubVersion}.**`;
  const headingOk =
    h2.length === 1 &&
    h2[0][0] === 0 &&
    new RegExp(`^## v${pubVersion.replace(/\./g, '\\.')} \\(\\d{4}-\\d{2}-\\d{2}\\)$`).test(h2[0][1]) &&
    chLines[1]?.trim() === '' &&
    h1.length === 1 &&
    h1[0][0] === 2 &&
    JSON.stringify(h3) === JSON.stringify(expectedSections) &&
    lastLine === expectedFooter;
  if (!headingOk) {
    fail(`CHANGELOG.md does not match single-current-release seven-section format or footer "${expectedFooter}"`);
  } else {
    pass(`CHANGELOG.md matches canonical single-release contract (${expectedFooter})`);
  }

  // Ensure package/README/guide public files keep pure SemVer without internal integer leaks
  const codeStr = String(expectedCode);
  const publicFiles = [
    'package.json',
    'README.md',
    'docs/USER_GUIDE.md',
    'docs/GUIDELINES.md',
    'docs/ARCHITECTURE.md',
    'CONTRIBUTING.md',
    'SECURITY.md',
  ];
  let leaked = false;
  for (const rel of publicFiles) {
    const full = join(ROOT, rel);
    if (!existsSync(full)) {
      fail(`Required public file missing: ${rel}`);
      continue;
    }
    const text = readFileSync(full, 'utf8');
    if (text.includes(codeStr)) {
      fail(`Internal version code ${codeStr} leaked into public file: ${rel}`);
      leaked = true;
    }
  }
  if (!leaked) {
    pass(`Public files remain pure SemVer ("${pubVersion}") with zero internal code (${codeStr}) leaks`);
  }

  // Verify explicit doc paths & blueprint skills declared in atelier.yaml exist
  const declaredDocs = [
    ...(atelier?.docs?.include ?? []),
    ...(atelier?.drift_rules ?? []).flatMap((r) => r.docs ?? []),
  ].filter((p) => typeof p === 'string' && !p.includes('*') && !p.startsWith(':('));

  const missingDocs = declaredDocs.filter((rel) => !existsSync(join(ROOT, rel)));
  const localEntries = localBlueprintEntries(atelier?.blueprint);
  if (!localEntries) {
    fail('atelier.yaml must declare project-blueprint 1.11.0 once and use unique local skill paths');
    return { pubVersion, expectedCode };
  }
  const missingSkills = localEntries.filter(
    (rel) => !existsSync(join(ROOT, rel, 'SKILL.md')),
  );
  if (missingDocs.length || missingSkills.length) {
    fail(`atelier.yaml missing targets: docs=[${missingDocs.join(', ')}] skills=[${missingSkills.join(', ')}]`);
  } else {
    pass(`All ${new Set(declaredDocs).size} explicit atelier.yaml docs and ${localEntries.length} local skills exist`);
  }

  return { pubVersion, expectedCode };
}

function checkSkills(pubVersion, expectedCode) {
  const skillsRoot = join(ROOT, 'skills');
  const allSkillFiles = walkFiles(skillsRoot).filter((p) => p.endsWith('/SKILL.md'));
  const topDirs = readdirSync(skillsRoot, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort();

  const nested = allSkillFiles.filter((p) => relative(skillsRoot, p).split('/').length !== 2);
  if (nested.length > 0) {
    fail(`Nested SKILL.md violates flat loader rule: ${nested.map((p) => relative(ROOT, p)).join(', ')}`);
  } else {
    pass(`Flat skill layout verified (${topDirs.length} skills, 0 nested SKILL.md files)`);
  }

  let skillIssues = 0;
  for (const dirName of topDirs) {
    const skillDir = join(skillsRoot, dirName);
    const mdPath = join(skillDir, 'SKILL.md');
    if (!existsSync(mdPath)) {
      fail(`Missing SKILL.md in skills/${dirName}`);
      skillIssues++;
      continue;
    }
    const raw = readFileSync(mdPath, 'utf8');
    const lines = raw.split(/\r?\n/);
    if (lines.length >= 500) {
      fail(`skills/${dirName}/SKILL.md exceeds 500-line cap (${lines.length} lines)`);
      skillIssues++;
    } else if (lines.length >= 250) {
      fail(`skills/${dirName}/SKILL.md exceeds 250-line target (${lines.length} lines)`);
      skillIssues++;
    }

    if (expectedCode !== null && raw.includes(String(expectedCode))) {
      fail(`skills/${dirName}/SKILL.md leaks internal version code ${expectedCode}`);
      skillIssues++;
    }

    const fmMatch = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/u.exec(raw);
    if (!fmMatch) {
      fail(`skills/${dirName}/SKILL.md missing YAML frontmatter`);
      skillIssues++;
      continue;
    }
    let data;
    try {
      data = parseYaml(fmMatch[1]);
    } catch (err) {
      fail(`skills/${dirName}/SKILL.md invalid YAML: ${err.message}`);
      skillIssues++;
      continue;
    }

    if (data?.name !== dirName || !SKILL_NAME_RE.test(data.name) || data.name.length > 64) {
      fail(`skills/${dirName}/SKILL.md invalid name "${data?.name}"`);
      skillIssues++;
    }
    const desc = typeof data?.description === 'string' ? data.description.trim() : '';
    const descWords = desc ? desc.split(/\s+/).length : 0;
    if (!desc || descWords > 55 || desc.length > 400) {
      fail(`skills/${dirName}/SKILL.md description out of startup token budget (${descWords} words, ${desc.length} chars)`);
      skillIssues++;
    }

    for (const flag of ['user-invocable', 'disable-model-invocation']) {
      if (Object.hasOwn(data, flag) && typeof data[flag] !== 'boolean') {
        fail(`skills/${dirName}/SKILL.md flag "${flag}" must be strict YAML boolean`);
        skillIssues++;
      }
    }
    for (const bad of ['disableModelInvocation', 'userInvocable', 'modelInvocable', 'allowed-tools']) {
      if (Object.hasOwn(data, bad)) {
        fail(`skills/${dirName}/SKILL.md contains unsupported frontmatter key "${bad}"`);
        skillIssues++;
      }
    }
    const meta = data?.metadata ?? {};
    if (!ALLOWED_CATEGORIES.has(meta.category)) {
      fail(`skills/${dirName}/SKILL.md invalid metadata.category "${meta.category}"`);
      skillIssues++;
    }
    if (meta.version !== pubVersion) {
      fail(`skills/${dirName}/SKILL.md metadata.version "${meta.version}" != "${pubVersion}"`);
      skillIssues++;
    }

    // Check relative Markdown links
    const body = raw.slice(fmMatch[0].length);
    const linkedTargets = new Set(
      [...body.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)]
        .map((m) => m[1].split('#')[0].trim())
        .filter((target) => target && !/^(https?:|mailto:)/.test(target)),
    );
    const payloadFiles = [];
    for (const sub of ['references', 'scripts']) {
      const subDir = join(skillDir, sub);
      if (!existsSync(subDir)) continue;
      for (const file of walkFiles(subDir)) {
        payloadFiles.push(`${sub}/${relative(subDir, file).split('\\').join('/')}`);
      }
    }
    for (const relFile of payloadFiles) {
      if (!linkedTargets.has(relFile)) {
        fail(`skills/${dirName}/${relFile} is not linked from SKILL.md`);
        skillIssues++;
      }
    }
    for (const m of body.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)) {
      const target = m[1].split('#')[0].trim();
      if (!target || /^(https?:|mailto:|#)/.test(target)) continue;
      if (!existsSync(resolve(skillDir, target))) {
        fail(`skills/${dirName}/SKILL.md broken relative link: ${m[1]}`);
        skillIssues++;
      }
    }
  }

  if (skillIssues === 0) {
    pass(`All ${topDirs.length} SKILL.md files pass AAIF schema, <250-line budget, flag, link, and disclosure checks`);
  }
  return topDirs;
}

function checkScopedImportsAndBuild() {
  const srcFiles = walkFiles(join(ROOT, 'src')).filter((p) => p.endsWith('.ts'));
  let badImports = 0;
  for (const file of srcFiles) {
    const text = readFileSync(file, 'utf8');
    if (/from\s+['"](?:cordis|schemastery)['"]/.test(text)) {
      fail(`Bare cordis/schemastery import found in ${relative(ROOT, file)}`);
      badImports++;
    }
    if (/process\.cwd\s*\(/.test(text)) {
      fail(`Forbidden process.cwd() call found in ${relative(ROOT, file)}`);
      badImports++;
    }
  }
  if (badImports === 0) {
    pass('Scoped @deepseek-ai/* imports only and zero process.cwd() calls in src/');
  }

  for (const artifact of ['lib/index.js', 'lib/index.d.ts', 'cordis.patch.yml']) {
    if (!existsSync(join(ROOT, artifact))) {
      fail(`Missing built/packaging artifact: ${artifact}`);
    }
  }
}

async function checkCompiledPluginRuntime(totalSkills) {
  const modUrl = pathToFileURL(join(ROOT, 'lib/index.js')).href;
  const plugin = await import(modUrl);
  if (plugin.name !== 'dsh-ctf-dabadaba-skills' || !Array.isArray(plugin.inject) || plugin.inject[0] !== 'skills') {
    fail('Compiled plugin exports invalid name or inject array');
    return;
  }

  let registeredFactory = null;
  let providerDisposed = false;
  let effectTeardown = null;
  const mockCtx = {
    logger: { warn: (msg) => fail(`Unexpected plugin warning: ${msg}`) },
    skills: {
      registerProvider(factory) {
        registeredFactory = factory;
        return () => {
          providerDisposed = true;
        };
      },
    },
    effect(fn) {
      const gen = fn();
      if (gen && typeof gen[Symbol.iterator] === 'function') {
        const cleanups = [...gen];
        effectTeardown = () => cleanups.forEach((c) => c());
      } else if (typeof gen === 'function') {
        effectTeardown = gen;
      }
    },
  };

  plugin.apply(mockCtx, {
    disabledSkills: ['ctf-osint'],
    categories: { malware: false },
    overrides: { 'ctf-misc': { modelInvocable: false } },
  });

  if (!registeredFactory || !effectTeardown) {
    fail('Plugin apply() did not register provider inside ctx.effect()');
    return;
  }

  const provider = registeredFactory({
    signal: new AbortController().signal,
    invalidate: () => {},
  });
  const expectedFiltered = totalSkills - 2;
  const obs = await provider.list({});
  if (!obs.complete || obs.candidates.length !== expectedFiltered) {
    fail(`Expected ${expectedFiltered} filtered skills (${totalSkills} - osint - malware), got ${obs.candidates.length} (complete=${obs.complete})`);
    return;
  }

  const misc = obs.candidates.find((c) => c.name === 'ctf-misc');
  if (!misc || misc.invocation.modelInvocable !== false || misc.invocation.userInvocable !== true) {
    fail('Per-skill override did not apply cleanly to ctf-misc');
    return;
  }

  const loaded = await provider.get(misc, {});
  if (!loaded || !loaded.content.includes('# CTF Miscellaneous')) {
    fail('provider.get() failed to load ctf-misc SKILL.md body');
    return;
  }

  // Test full unfiltered catalog load too
  const fullObs = await plugin.discoverBundledSkills(plugin.resolveBundledSkillsRoot(), 'dsh-ctf-dabadaba-skills', {});
  if (fullObs.candidates.length !== totalSkills) {
    fail(`Expected ${totalSkills} unfiltered bundled skills, got ${fullObs.candidates.length}`);
    return;
  }

  effectTeardown();
  if (!providerDisposed) {
    fail('ctx.effect() teardown did not invoke ctx.skills.registerProvider disposer');
    return;
  }

  pass(`Compiled plugin lib/index.js verified (${totalSkills} skills, category/disable/override filters, lazy get, clean ctx.effect disposal)`);
}

function checkSvgs() {
  const svgDir = join(ROOT, 'docs/assets');
  const svgs = readdirSync(svgDir).filter((f) => f.endsWith('.svg')).sort();
  if (svgs.length < 3) {
    fail(`Expected at least 3 SVGs in docs/assets/, found ${svgs.length}`);
    return;
  }
  const pyCheck = spawnSync(
    'python3',
    [
      '-c',
      `
import sys, xml.etree.ElementTree as ET, pathlib
for p in sys.argv[1:]:
    text = pathlib.Path(p).read_text(encoding='utf-8')
    root = ET.fromstring(text)
    assert root.tag.endswith('svg'), f'{p}: root is not svg'
    assert 'viewBox' in root.attrib, f'{p}: missing viewBox'
    for bad in ('http://', 'https://'):
        for line in text.splitlines():
            if 'xmlns' in line:
                continue
            assert bad not in line, f'{p}: external URL found: {line}'
print('SVG_XML_OK')
`,
      ...svgs.map((f) => join(svgDir, f)),
    ],
    { encoding: 'utf8' },
  );
  if (pyCheck.status !== 0) {
    fail(`SVG XML validation failed: ${pyCheck.stderr || pyCheck.stdout}`);
  } else {
    pass(`All ${svgs.length} SVGs pass strict XML & zero-external-resource validation`);
  }
}

function checkScripts() {
  const scriptFiles = walkFiles(join(ROOT, 'skills')).filter((p) => p.includes('/scripts/'));
  const pyFiles = scriptFiles.filter((p) => p.endsWith('.py'));
  const shFiles = scriptFiles.filter((p) => p.endsWith('.sh'));

  for (const sf of scriptFiles) {
    const mode = statSync(sf).mode;
    if ((mode & 0o111) === 0) {
      fail(`Script is not executable: ${relative(ROOT, sf)}`);
    }
  }

  if (pyFiles.length > 0) {
    const comp = spawnSync(
      'python3',
      [
        '-B',
        '-c',
        'import ast, pathlib, sys\nfor p in sys.argv[1:]: ast.parse(pathlib.Path(p).read_text(encoding="utf-8"), filename=p)\n',
        ...pyFiles,
      ],
      { encoding: 'utf8' },
    );
    if (comp.status !== 0) {
      fail(`python3 syntax check failed: ${comp.stderr}`);
    } else {
      for (const py of pyFiles) {
        const help = spawnSync('python3', ['-B', py, '--help'], { encoding: 'utf8' });
        if (help.status !== 0) {
          fail(`Script --help failed for ${relative(ROOT, py)}: ${help.stderr}`);
        }
      }
      pass(`All ${pyFiles.length} Python helper scripts are executable, compile cleanly, and pass --help`);
    }

    const ruff = spawnSync('which', ['ruff'], { encoding: 'utf8' });
    if (ruff.status === 0) {
      const lint = spawnSync('ruff', ['check', ...pyFiles], { encoding: 'utf8' });
      if (lint.status !== 0) fail(`ruff lint failed: ${lint.stdout}`);
      else pass('ruff check passed');
    }
  }

  if (shFiles.length > 0) {
    const sc = spawnSync('which', ['shellcheck'], { encoding: 'utf8' });
    if (sc.status === 0) {
      const res = spawnSync('shellcheck', shFiles, { encoding: 'utf8' });
      if (res.status !== 0) fail(`shellcheck failed: ${res.stdout}`);
      else pass('shellcheck passed');
    }
  }
}

function checkMarketMetadata() {
  const pkg = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'));
  const iconRel = pkg.icon;
  if (typeof iconRel !== 'string' || !iconRel.endsWith('.png')) {
    fail(`package.json icon must point to a raster .png file, got "${iconRel}"`);
  } else {
    const iconPath = join(ROOT, iconRel);
    if (!existsSync(iconPath)) {
      fail(`Missing icon file declared in package.json: ${iconRel}`);
    } else {
      const buf = readFileSync(iconPath);
      const isPng = buf.length >= 24 && buf.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
      const width = isPng ? buf.readUInt32BE(16) : 0;
      const height = isPng ? buf.readUInt32BE(20) : 0;
      if (!isPng || width !== 180 || height !== 180 || buf.length > 256 * 1024) {
        fail(`Icon ${iconRel} invalid (png=${isPng}, ${width}x${height}, ${buf.length}B)`);
      } else {
        pass(`DSH Market icon ${iconRel} valid (${width}x${height} PNG, ${(buf.length / 1024).toFixed(1)} KiB <= 256 KiB)`);
      }
    }
  }

  let localeErr = 0;
  for (const loc of ['en', 'zh']) {
    const rel = `locale/${loc}.json`;
    const full = join(ROOT, rel);
    if (!existsSync(full)) {
      fail(`Missing DSH locale manifest: ${rel}`);
      localeErr++;
      continue;
    }
    try {
      const data = JSON.parse(readFileSync(full, 'utf8'));
      if (!data?.meta?.title || !data?.meta?.description) {
        fail(`${rel} missing meta.title or meta.description`);
        localeErr++;
      }
    } catch (err) {
      fail(`${rel} invalid JSON: ${err.message}`);
      localeErr++;
    }
  }
  if (localeErr === 0) {
    pass('Bilingual DSH locale manifests (locale/en.json, locale/zh.json) valid');
  }
}

function checkSecretsAndHostPaths() {
  const files = walkFiles(ROOT);
  const hostPathRe = new RegExp(`(?:/ho${'me'}/[a-zA-Z0-9._-]+|/Us${'ers'}/[a-zA-Z0-9._-]+|/ro${'ot'}/[a-zA-Z0-9._-]+)`);
  const secretPatterns = [
    ['GitHub token', /\bgh[pousr]_[A-Za-z0-9]{20,}\b/],
    ['OpenAI/API key', /\bsk-[A-Za-z0-9]{24,}\b/],
    ['AWS access key', /\bAKIA[0-9A-Z]{16}\b/],
    ['Private key header', /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/],
  ];

  let issues = 0;
  for (const file of files) {
    const rel = relative(ROOT, file);
    // docs/prompts/local/ is the gitignored workstation-prompt archive (UNIVERSAL_AGENT_RULES 3.3/4.3):
    // holding host paths is its purpose, so the path gate must not walk it.
    if (rel.startsWith('docs/prompts/local/')) continue;
    if (rel === 'pnpm-lock.yaml' || /\.(png|jpg|jpeg|webp|tgz)$/i.test(rel)) continue;
    const text = readFileSync(file, 'utf8');
    if (hostPathRe.test(text)) {
      fail(`Local host user path found in ${rel}`);
      issues++;
    }
    for (const [label, re] of secretPatterns) {
      if (re.test(text)) {
        fail(`Potential ${label} detected in ${rel}`);
        issues++;
      }
    }
  }
  if (issues === 0) {
    pass(`Secret, private-key, and zero-host-path hygiene scan clean across ${files.length} files`);
  }
}

function checkIndex(skillNames, pubVersion) {
  const indexPath = join(ROOT, 'index.json');
  if (!existsSync(indexPath)) {
    fail('index.json missing: run node scripts/generate-index.mjs');
    return;
  }
  const onDisk = readFileSync(indexPath, 'utf8');
  let data;
  try {
    data = JSON.parse(onDisk);
  } catch (err) {
    fail(`index.json invalid JSON: ${err.message}`);
    return;
  }
  const issues = [];
  if (!Array.isArray(data.skills)) {
    issues.push('skills is not an array');
  } else {
    if (data.total_skills !== data.skills.length) issues.push(`total_skills ${data.total_skills} != entries ${data.skills.length}`);
    if (data.total_skills !== skillNames.length) issues.push(`total_skills ${data.total_skills} != filesystem ${skillNames.length}`);
    if (data.version !== pubVersion) issues.push(`version ${data.version} != package.json ${pubVersion}`);
    const names = data.skills.map((s) => s.name);
    if (new Set(names).size !== names.length) issues.push('duplicate skill names');
    if (JSON.stringify(names) !== JSON.stringify([...skillNames].sort())) issues.push(`name set differs from skills/ directories`);
    for (const skill of data.skills) {
      if (!skill.entrypoint || !existsSync(join(ROOT, skill.entrypoint))) issues.push('missing entrypoint ' + skill.entrypoint);
      if (!ALLOWED_CATEGORIES.has(skill.category)) issues.push('invalid category ' + skill.category);
      if (!Array.isArray(skill.keywords) || skill.keywords.length === 0) issues.push('empty keywords for ' + skill.name);
    }
  }
  if (issues.length > 0) {
    fail('index.json drift: ' + issues.join('; ') + ' (run node scripts/generate-index.mjs)');
    return;
  }
  pass(`index.json registry valid (${data.total_skills} skills, v${data.version})`);
  if (onDisk !== renderIndex()) {
    fail('index.json is stale: regenerate with node scripts/generate-index.mjs');
  } else {
    pass('index.json is byte-identical to generator output (deterministic)');
  }
}

function checkDocsCounts(totalSkills) {
  const issues = [];
  const readme = readFileSync(join(ROOT, 'README.md'), 'utf8');
  const rm = /^## Skill Taxonomy \(`(\d+)` Skills/m.exec(readme);
  if (!rm) issues.push('README missing taxonomy heading');
  else if (Number(rm[1]) !== totalSkills) issues.push(`README taxonomy says ${rm[1]} skills, filesystem has ${totalSkills}`);
  const audit = readFileSync(join(ROOT, 'docs/AUDIT_REPORT.md'), 'utf8');
  const am = /Final Shipped Flat Catalog \(`v[\d.]+\x60\):\*\* \*\*(\d+) AAIF-compliant skills/.exec(audit);
  if (!am) issues.push('AUDIT_REPORT missing shipped-catalog count');
  else if (Number(am[1]) !== totalSkills) issues.push(`AUDIT_REPORT catalog says ${am[1]} skills, filesystem has ${totalSkills}`);
  const atelier = parseYaml(readFileSync(join(ROOT, 'atelier.yaml'), 'utf8'));
  const declared = localBlueprintEntries(atelier?.blueprint)?.length;
  if (declared !== totalSkills) issues.push('atelier.yaml declares ' + declared + ' skills, filesystem has ' + totalSkills);
  if (issues.length > 0) {
    fail('Documentation count drift: ' + issues.join('; '));
  } else {
    pass(`Documentation counts agree with filesystem (${totalSkills} skills: README, AUDIT_REPORT, atelier.yaml)`);
  }
}

function checkPromptArchiveHygiene() {
  const ignore = readFileSync(join(ROOT, '.gitignore'), 'utf8');
  if (!/^docs\/prompts\/local\/?$/m.test(ignore)) {
    fail('.gitignore must ignore docs/prompts/local/ (UNIVERSAL_AGENT_RULES 3.3/4.3)');
  } else {
    pass('docs/prompts/local/ is gitignored (workstation-path prompt archive cannot be committed)');
  }
}

function checkCompatibilityRanges() {
  const pkg = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'));
  const dshRange = pkg?.engines?.dsh;
  const skillPeer = pkg?.peerDependencies?.['@deepseek-ai/dsh-skill'];
  const cordisPeer = pkg?.peerDependencies?.['@deepseek-ai/cordis'];
  const dshAccept = ['0.2.2-rc.5', '0.2.3-alpha.2', '0.2.3', '0.2.9', '0.3.0-rc.3', '0.3.0'];
  const dshReject = ['0.1.9', '0.2.1', '0.3.0-alpha.1', '1.0.0'];
  const cordisAccept = ['4.1.0', '4.2.0-alpha.1', '4.2.0-alpha.3', '4.2.0', '4.2.1'];
  const cordisReject = ['5.0.0'];
  const issues = [];
  const matrix = (label, range, accept, reject) => {
    if (typeof range !== 'string' || range.trim() === '') {
      issues.push(`${label} range missing`);
      return;
    }
    for (const opts of [undefined, { includePrerelease: true }]) {
      const mode = opts ? 'includePrerelease' : 'plain';
      for (const v of accept) {
        if (!semver.satisfies(v, range, opts)) issues.push(`${label} rejects ${v} (${mode})`);
      }
      for (const v of reject) {
        if (semver.satisfies(v, range, opts)) issues.push(`${label} accepts ${v} (${mode})`);
      }
    }
  };
  matrix('engines.dsh', dshRange, dshAccept, dshReject);
  matrix('peer @deepseek-ai/dsh-skill', skillPeer, dshAccept, dshReject);
  matrix('peer @deepseek-ai/cordis', cordisPeer, cordisAccept, cordisReject);
  if (issues.length > 0) {
    fail('Compatibility ranges drift: ' + issues.join('; '));
  } else {
    pass('Compatibility ranges accept DSH 0.2.2-rc.5/0.2.3-alpha.2/0.2.3/0.2.9/0.3.0-rc.3/0.3.0 and cordis 4.1.0/4.2.0-alpha.x/4.2.1, reject 0.1.9/0.2.1/0.3.0-alpha.1/1.0.0/5.0.0 (plain + includePrerelease)');
  }
}

function scanFlagShapes(entries) {
  const SHAPE = /(?<![A-Za-z0-9_])(flag|FLAG|Flag|CTF|ctf|HTB|SEKAI|csawctf|picoCTF|uiuctf|ictf)\{([^}\n]{2,120})\}/g;
  const hits = [];
  for (const [label, text] of entries) {
    for (const m of String(text).matchAll(SHAPE)) {
      const body = m[2];
      if (/^[.\s]*$/.test(body) || /^<[^>]*>$/.test(body)) continue;
      hits.push(label + ': ' + m[0].slice(0, 48));
    }
  }
  return hits;
}

function checkAntiFlagLeak() {
  const entries = [];
  for (const dir of ['skills', 'docs']) {
    for (const file of walkFiles(join(ROOT, dir))) {
      if (!/\.(md|json|txt|mjs|py|svg|yml|yaml)$/.test(file)) continue;
      if (file.includes('docs/prompts/')) continue;
      entries.push([relative(ROOT, file), readFileSync(file, 'utf8')]);
    }
  }
  const hits = scanFlagShapes(entries);
  const negative = scanFlagShapes([['synthetic/reference.md', 'example: flag{deadbeef}']]);
  const issues = [];
  if (hits.length > 0) issues.push('flag-shaped literal in shipped text: ' + hits.slice(0, 3).join(' | '));
  if (negative.length === 0) issues.push('negative self-test did not fire on flag{deadbeef}');
  if (issues.length > 0) {
    fail('Anti-flag-leak: ' + issues.join('; '));
  } else {
    pass('No flag-shaped literal under skills/ or docs/ and the leak check fires on a synthetic flag{deadbeef}');
  }
}

const FORBIDDEN_SKILL_VOCAB = [
  'harness/',
  'blind_guard',
  'derivation.jsonl',
  'sealed hash',
  'sealed digest',
  'Blind baseline v4',
  '--challenge-dir',
  'stdout_sha256',
  'canary_sha256',
  'bring-up',
  'rotate_flag',
  'sandbox.py',
  'run-v15t',
  'flag_injection',
  'service.json',
];

function scanForbiddenSkillVocab(entries) {
  const hits = [];
  for (const [label, text] of entries) {
    for (const needle of FORBIDDEN_SKILL_VOCAB) {
      if (text.includes(needle)) hits.push(label + ': ' + needle);
    }
  }
  return hits;
}

function checkSkillVocabulary() {
  const entries = walkFiles(join(ROOT, 'skills')).map((file) => [relative(ROOT, file), readFileSync(file, 'utf8')]);
  const hits = scanForbiddenSkillVocab(entries);
  const negative = scanForbiddenSkillVocab([['synthetic/reference.md', FORBIDDEN_SKILL_VOCAB.join(' ')]]);
  const issues = [];
  if (hits.length > 0) issues.push('forbidden v1.4.0 vocabulary under skills/: ' + hits.slice(0, 3).join(' | '));
  if (negative.length !== FORBIDDEN_SKILL_VOCAB.length) issues.push('negative self-test did not fire on all ' + FORBIDDEN_SKILL_VOCAB.length + ' forbidden strings');
  if (issues.length > 0) {
    fail('Skill vocabulary: ' + issues.join('; '));
  } else {
    pass('No v1.4.0 harness vocabulary under skills/ (' + FORBIDDEN_SKILL_VOCAB.length + ' forbidden strings) and the scan fires on all of them in a synthetic sample');
  }
}

function checkSkillBudget() {
  const issues = [];
  let skills = 0;
  let refs = 0;
  for (const dirName of readdirSync(join(ROOT, 'skills'))) {
    const skillDir = join(ROOT, 'skills', dirName);
    if (!statSync(skillDir).isDirectory()) continue;
    skills += 1;
    const skillFile = join(skillDir, 'SKILL.md');
    if (existsSync(skillFile) && readFileSync(skillFile, 'utf8').split('\n').length > 150) {
      issues.push(dirName + '/SKILL.md exceeds 150 lines');
    }
    const refDir = join(skillDir, 'references');
    if (existsSync(refDir)) {
      for (const ref of readdirSync(refDir)) {
        refs += 1;
        if (readFileSync(join(refDir, ref), 'utf8').split('\n').length > 150) {
          issues.push(dirName + '/references/' + ref + ' exceeds 150 lines');
        }
      }
    }
    const scriptDir = join(skillDir, 'scripts');
    if (existsSync(scriptDir) && readdirSync(scriptDir).length > 2) {
      issues.push(dirName + ' ships more than 2 helper scripts');
    }
  }
  const padded = new Array(151).fill('x').join('\n');
  if (padded.split('\n').length <= 150) issues.push('negative self-test did not fire on a 151-line file');
  if (issues.length > 0) {
    fail('Skill budget: ' + issues.slice(0, 4).join('; '));
  } else {
    pass('Skill budget holds (' + skills + ' SKILL.md <=150 lines, ' + refs + ' references <=150 lines, <=2 scripts each) and a 151-line file is rejected');
  }
}

function checkArtifactExclusion() {
  const banned = ['docs/prompts/local/', 'training-v1.4.0', 'sealed-spoilers', '.pyc'];
  const listed = spawnSync('git', ['ls-files'], { cwd: ROOT, encoding: 'utf8' });
  const issues = [];
  if (listed.status !== 0) {
    issues.push('git ls-files failed: ' + String(listed.stderr || '').slice(0, 120));
  } else {
    const tracked = listed.stdout.split('\n').filter(Boolean);
    const bad = tracked.filter((p) => banned.some((needle) => p.includes(needle)));
    if (bad.length > 0) issues.push('tracked training artifact: ' + bad.slice(0, 3).join(', '));
  }
  const negative = ['docs/prompts/local/PLAN.md', 'runs/sealed-spoilers/x.json', 'lib/index.pyc'].filter((p) => banned.some((n) => p.includes(n)));
  if (negative.length !== 3) issues.push('negative self-test did not fire on staged training paths');
  if (issues.length > 0) {
    fail('Artifact exclusion: ' + issues.join('; '));
  } else {
    pass('Tracked tree excludes docs/prompts/local/, training-v1.4.0, sealed-spoilers and .pyc, and the exclusion check fires on staged samples');
  }
}

async function main() {
  console.log('=== dsh-ctf-dabadaba-skills Repository Verification ===');
  const metadataOnly = process.argv.length === 3 && process.argv[2] === '--metadata-only';
  if (process.argv.length > 2 && !metadataOnly) {
    throw new Error('Expected no arguments or --metadata-only');
  }
  const { pubVersion, expectedCode } = checkVersionSyncAndAtelier();
  const skillNames = checkSkills(pubVersion, expectedCode);
  checkScopedImportsAndBuild();
  if (!metadataOnly) await checkCompiledPluginRuntime(skillNames.length);
  checkIndex(skillNames, pubVersion);
  checkDocsCounts(skillNames.length);
  checkPromptArchiveHygiene();
  checkCompatibilityRanges();
  checkSvgs();
  checkMarketMetadata();
  if (metadataOnly) {
    console.log('Package metadata only. Runtime, helper programs and repository-wide scans excluded.');
  } else {
    checkScripts();
    checkAntiFlagLeak();
    checkSkillVocabulary();
    checkSkillBudget();
    checkArtifactExclusion();
    checkSecretsAndHostPaths();
  }

  console.log(`\nSummary: ${passes.length} passed, ${failures.length} failed`);
  if (failures.length > 0) {
    process.exit(1);
  }
}

await main();
