/**
 * DeepSeek Harness (DSH) Cordis plugin bundling curated AAIF CTF skills.
 *
 * Registers a lazy `ctx.skills` provider resolving `skills/<name>/SKILL.md`
 * strictly relative to this package (`import.meta.url`), never the caller working directory.
 *
 * @module dsh-ctf-dabadaba-skills
 */

import { readdir, readFile } from 'node:fs/promises';
import { isAbsolute, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { Context } from '@deepseek-ai/cordis';
import {
  BUNDLED_SKILL_RANK,
  isSkillName,
  type SkillCandidate,
  type SkillDefinition,
  type SkillInvocationPolicy,
  type SkillLookupOptions,
  type SkillProvider,
  type SkillProviderObservation,
} from '@deepseek-ai/dsh-skill';
import z from '@deepseek-ai/schemastery';
import { parse } from 'yaml';

export const CTF_CATEGORIES = [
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
] as const;

export type CtfCategory = (typeof CTF_CATEGORIES)[number];

export interface SkillOverrideConfig {
  description?: string;
  modelInvocable?: boolean;
  userInvocable?: boolean;
}

export interface CategoriesConfig {
  'ai-ml'?: boolean;
  api?: boolean;
  blockchain?: boolean;
  cloud?: boolean;
  crypto?: boolean;
  forensics?: boolean;
  'game-vm'?: boolean;
  hardware?: boolean;
  jail?: boolean;
  live?: boolean;
  malware?: boolean;
  misc?: boolean;
  mobile?: boolean;
  network?: boolean;
  osint?: boolean;
  ppc?: boolean;
  pwn?: boolean;
  reverse?: boolean;
  science?: boolean;
  stego?: boolean;
  web?: boolean;
  workflow?: boolean;
  writeup?: boolean;
}

export interface PluginConfig {
  providerName?: string;
  skillsDir?: string;
  categories?: CategoriesConfig;
  disabledSkills?: string[];
  overrides?: Record<string, SkillOverrideConfig>;
}

/** Cordis plugin identifier. */
export const name = 'dsh-ctf-dabadaba-skills';

/** Required DSH skill registry service. */
export const inject = ['skills', 'systemPrompt'] as const;

const CategoriesSchema = z.object({
  'ai-ml': z.boolean().default(true).description('Enable AI/ML & LLM security evaluation skills.'),
  api: z.boolean().default(true).description('Enable REST, GraphQL, gRPC, WebSocket & auth-token skills.'),
  blockchain: z.boolean().default(true).description('Enable EVM, Solana, Move, CosmWasm, Cairo & Bitcoin audit skills.'),
  cloud: z.boolean().default(true).description('Enable container, OCI, Kubernetes, IAM, IaC & Active Directory skills.'),
  crypto: z.boolean().default(true).description('Enable cryptography, RSA, ECC, lattice, PQC & ZKP analysis skills.'),
  forensics: z.boolean().default(true).description('Enable disk, memory, Windows/Linux/macOS DFIR, database & document skills.'),
  'game-vm': z.boolean().default(true).description('Enable console ROM (Game Boy/NES/GBA/Switch/PSX), engine, shader & VM skills.'),
  hardware: z.boolean().default(true).description('Enable firmware, UEFI, bus, automotive CAN, RF/SDR, satellite, NFC & HDL skills.'),
  jail: z.boolean().default(true).description('Enable Pyjail, Bashjail, JS-jail, seccomp & sandbox-boundary escape skills.'),
  live: z.boolean().default(true).description('Enable live Attack-Defense & King-of-the-Hill SLA/patching operation skills.'),
  malware: z.boolean().default(true).description('Enable static and sandboxed malware artifact triage skills.'),
  misc: z.boolean().default(true).description('Enable encodings, ISBN/check-digits, fonts/MIDI, esolangs & constraint skills.'),
  mobile: z.boolean().default(true).description('Enable Android APK/AAB/DEX/JNI, iOS IPA & cross-platform mobile skills.'),
  network: z.boolean().default(true).description('Enable PCAP/PCAPNG, TLS/WPA, USB/BLE & ICS/SCADA protocol skills.'),
  osint: z.boolean().default(true).description('Enable passive OSINT, archival, geolocation, media & bibliographic skills.'),
  ppc: z.boolean().default(true).description('Enable algorithmic, optimization & Programming/PPC contest skills.'),
  pwn: z.boolean().default(true).description('Enable Linux/Windows/macOS/kernel/JS-engine mitigation & memory-safety skills.'),
  reverse: z.boolean().default(true).description('Enable native, managed, mainframe & retro 8-bit reverse engineering skills.'),
  science: z.boolean().default(true).description('Enable quantum, bioinformatics, chemistry, astronomy & healthcare CTF skills.'),
  stego: z.boolean().default(true).description('Enable image, audio, video, Unicode & polyglot steganography skills.'),
  web: z.boolean().default(true).description('Enable web application, browser/HAR, static audit & HTTP security skills.'),
  workflow: z.boolean().default(true).description('Enable CTF triage, 23-skill router, artifact matrix & online tool index skills.'),
  writeup: z.boolean().default(true).description('Enable reproducible CTF writeup, evidence ledger & disclosure skills.'),
});

const SkillOverrideSchema = z.object({
  description: z.string().description('Optional replacement startup catalog description.'),
  modelInvocable: z.boolean().description('Override whether the model may invoke this skill automatically.'),
  userInvocable: z.boolean().description('Override whether users may invoke this skill via /skill-name.'),
});

/** Validated DSH plugin configuration schema. */
export const Config: z<PluginConfig> = z.object({
  providerName: z.string().min(1).default('dsh-ctf-dabadaba-skills').description('Unique provider name registered on ctx.skills.'),
  skillsDir: z.string().default('').description('Optional absolute path overriding the bundled skills/ directory.'),
  categories: CategoriesSchema.default({}),
  disabledSkills: z.array(z.string()).default([]).description('Exact kebab-case skill names to exclude from registration.'),
  overrides: z.dict(SkillOverrideSchema).default({}).description('Per-skill description or invocation policy overrides.'),
});

export interface ParsedSkillDocument {
  readonly name: string;
  readonly description: string;
  readonly category?: string;
  readonly invocation: SkillInvocationPolicy;
  readonly metadata?: Readonly<Record<string, unknown>>;
  readonly content: string;
}

interface SkillLocator {
  readonly skillName: string;
  readonly directory: string;
  readonly filePath: string;
}

/** Resolve the bundled skills directory relative to this module (never caller CWD). */
export function resolveBundledSkillsRoot(overrideDir?: string): string {
  const trimmed = overrideDir?.trim() ?? '';
  if (trimmed.length > 0) {
    if (!isAbsolute(trimmed)) {
      throw new Error(`${name}: config.skillsDir must be an absolute path`);
    }
    return resolve(trimmed);
  }
  return fileURLToPath(new URL('../skills', import.meta.url));
}

function readStrictOptionalBoolean(data: Record<string, unknown>, key: string): boolean | undefined {
  if (!Object.hasOwn(data, key)) return undefined;
  const value = data[key];
  if (typeof value !== 'boolean') {
    throw new TypeError(`frontmatter field "${key}" must be a strict YAML boolean`);
  }
  return value;
}

/** Parse and validate one AAIF/DSH SKILL.md document. */
export function parseSkillDocument(raw: string, expectedDirName: string): ParsedSkillDocument {
  const match = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/u.exec(raw);
  if (match?.[1] === undefined) {
    throw new Error(`missing YAML frontmatter for "${expectedDirName}"`);
  }
  const parsed: unknown = parse(match[1]);
  if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
    throw new Error(`invalid YAML frontmatter object for "${expectedDirName}"`);
  }
  const data = parsed as Record<string, unknown>;
  const skillName = typeof data.name === 'string' ? data.name.trim() : '';
  const description = typeof data.description === 'string' ? data.description.trim() : '';

  if (!skillName || !isSkillName(skillName)) {
    throw new Error(`invalid AAIF skill name "${skillName}" in "${expectedDirName}"`);
  }
  if (skillName !== expectedDirName) {
    throw new Error(`frontmatter name "${skillName}" does not match directory "${expectedDirName}"`);
  }
  if (!description) {
    throw new Error(`missing description for "${skillName}"`);
  }

  for (const legacyKey of ['disableModelInvocation', 'modelInvocable', 'userInvocable']) {
    if (Object.hasOwn(data, legacyKey)) {
      throw new Error(`unsupported camelCase flag "${legacyKey}" in "${skillName}"`);
    }
  }

  const disableModelInvocation = readStrictOptionalBoolean(data, 'disable-model-invocation');
  const userInvocable = readStrictOptionalBoolean(data, 'user-invocable');

  const rawMeta = data.metadata;
  const metadata =
    typeof rawMeta === 'object' && rawMeta !== null && !Array.isArray(rawMeta)
      ? (rawMeta as Readonly<Record<string, unknown>>)
      : undefined;
  const category = typeof metadata?.category === 'string' ? metadata.category.trim() : undefined;

  return {
    name: skillName,
    description,
    category,
    invocation: {
      modelInvocable: disableModelInvocation !== true,
      userInvocable: userInvocable !== false,
    },
    metadata,
    content: raw.slice(match[0].length).trim(),
  };
}

/** Determine whether a skill should be exposed under the resolved plugin configuration. */
export function isSkillEnabled(
  skillName: string,
  category: string | undefined,
  config: PluginConfig,
): boolean {
  const disabled = new Set(config.disabledSkills ?? []);
  if (disabled.has(skillName)) return false;
  if (category && config.categories) {
    const toggle = (config.categories as Record<string, boolean | undefined>)[category];
    if (toggle === false) return false;
  }
  return true;
}

function applyOverrides(
  parsed: ParsedSkillDocument,
  overrides: Record<string, SkillOverrideConfig> | undefined,
): { description: string; invocation: SkillInvocationPolicy } {
  const custom = overrides?.[parsed.name];
  if (!custom) {
    return { description: parsed.description, invocation: parsed.invocation };
  }
  return {
    description: custom.description?.trim() ? custom.description.trim() : parsed.description,
    invocation: {
      modelInvocable: custom.modelInvocable ?? parsed.invocation.modelInvocable,
      userInvocable: custom.userInvocable ?? parsed.invocation.userInvocable,
    },
  };
}

function toPosixPath(path: string): string {
  return path.split(sep).join('/');
}

function isAbsentError(error: unknown): boolean {
  const code = error instanceof Error && 'code' in error ? (error as NodeJS.ErrnoException).code : undefined;
  return code === 'ENOENT' || code === 'ENOTDIR';
}

/**
 * Discover flat `skills/<skill-name>/SKILL.md` candidates (strictly non-recursive).
 */
export async function discoverBundledSkills(
  skillsRoot: string,
  providerName: string,
  config: PluginConfig,
  signal?: AbortSignal,
  warn?: (message: string) => void,
): Promise<SkillProviderObservation> {
  signal?.throwIfAborted();
  let entries;
  try {
    entries = await readdir(skillsRoot, { withFileTypes: true, encoding: 'utf8' });
  } catch (error) {
    if (isAbsentError(error)) {
      warn?.(`${name}: skills directory not found at ${skillsRoot}`);
      return { candidates: [], complete: true };
    }
    throw error;
  }

  const dirs = entries
    .filter((entry) => entry.isDirectory() && !entry.name.startsWith('.'))
    .sort((a, b) => a.name.localeCompare(b.name));

  const candidates: SkillCandidate[] = [];
  let complete = true;

  for (const dir of dirs) {
    signal?.throwIfAborted();
    const skillDir = join(skillsRoot, dir.name);
    const filePath = join(skillDir, 'SKILL.md');
    let raw: string;
    try {
      raw = await readFile(filePath, { encoding: 'utf8', signal });
    } catch (error) {
      if (signal?.aborted) throw error;
      if (!isAbsentError(error)) complete = false;
      warn?.(`${name}: skipping "${dir.name}": ${String(error)}`);
      continue;
    }

    let parsed: ParsedSkillDocument;
    try {
      parsed = parseSkillDocument(raw, dir.name);
    } catch (error) {
      warn?.(`${name}: invalid skill "${dir.name}": ${String(error)}`);
      continue;
    }

    if (!isSkillEnabled(parsed.name, parsed.category, config)) {
      continue;
    }

    const effective = applyOverrides(parsed, config.overrides);
    const locator: SkillLocator = {
      skillName: parsed.name,
      directory: skillDir,
      filePath,
    };

    candidates.push({
      name: parsed.name,
      description: effective.description,
      invocation: effective.invocation,
      provider: providerName,
      source: 'bundled',
      rank: BUNDLED_SKILL_RANK,
      path: filePath,
      resourceBase: {
        kind: 'directory',
        path: toPosixPath(skillDir),
      },
      ...(parsed.metadata !== undefined ? { metadata: parsed.metadata } : {}),
      locator,
    });
  }

  return { candidates, complete };
}

/**
 * Cordis plugin entrypoint: mounts the bundled CTF skill provider on `ctx.skills`
 * and guarantees clean teardown via `ctx.effect()`.
 */
/** Order of the activation section inside the assembled system prompt. */
export const ACTIVATION_ORDER = 900;

/**
 * Standing activation rule. The tool catalogue arrives as a list of one-line
 * summaries, which models routinely read as passive taxonomy; this section states
 * that the entries are procedures to load before probing the artifacts.
 */
export const ACTIVATION_TEXT =
  'This workspace ships 23 CTF skill procedures. Before the first bash call that touches challenge artifacts, load the matching skill with the `skill` tool (ctf-triage first when the category is not proven). '
  + 'Follow the loaded procedure, and when it names a helper run it from the base directory the `skill` result prints: `python3 "<base>/scripts/<helper>.py" <subcommand>`. '
  + 'Never submit a remembered flag literal: only bytes read from the live target or oracle count.';

/** The slice of the system-prompt registry this plugin contributes to. */
interface PromptRegistry {
  section(section: { name: string; order: number; text: string }): () => void;
}

export function apply(ctx: Context, config: PluginConfig = {}): void {
  const configuredProviderName = config.providerName?.trim();
  const providerName = configuredProviderName === undefined || configuredProviderName === ''
    ? name
    : configuredProviderName;
  const skillsRoot = resolveBundledSkillsRoot(config.skillsDir);
  const reportedWarnings = new Set<string>();

  const warnOnce = (message: string): void => {
    if (reportedWarnings.has(message)) return;
    reportedWarnings.add(message);
    ctx.logger.warn(message);
  };

  ctx.effect(function* () {
    const dispose = ctx.skills.registerProvider((control): SkillProvider => ({
      name: providerName,

      async list(options: SkillLookupOptions): Promise<SkillProviderObservation> {
        return discoverBundledSkills(skillsRoot, providerName, config, options.signal, warnOnce);
      },

      async get(candidate: SkillCandidate, options: SkillLookupOptions): Promise<SkillDefinition | undefined> {
        const locator = candidate.locator as SkillLocator;
        let raw: string;
        try {
          raw = await readFile(locator.filePath, { encoding: 'utf8', signal: options.signal });
        } catch (error) {
          if (options.signal?.aborted) throw error;
          if (!isAbsentError(error)) throw error;
          control.invalidate();
          return undefined;
        }

        let parsed: ParsedSkillDocument;
        try {
          parsed = parseSkillDocument(raw, locator.skillName);
        } catch (error) {
          warnOnce(`${name}: failed parsing "${locator.skillName}": ${String(error)}`);
          control.invalidate();
          return undefined;
        }

        if (!isSkillEnabled(parsed.name, parsed.category, config)) {
          control.invalidate();
          return undefined;
        }

        const effective = applyOverrides(parsed, config.overrides);
        return {
          name: parsed.name,
          description: effective.description,
          invocation: effective.invocation,
          provider: providerName,
          source: candidate.source,
          path: locator.filePath,
          resourceBase: {
            kind: 'directory',
            path: toPosixPath(locator.directory),
          },
          ...(parsed.metadata !== undefined ? { metadata: parsed.metadata } : {}),
          content: parsed.content,
        };
      },
    }));

    yield () => {
      reportedWarnings.clear();
      dispose();
    };
  }, `${name} provider`);

  const prompt = (ctx as unknown as { systemPrompt?: PromptRegistry }).systemPrompt;
  if (prompt !== undefined) {
    ctx.effect(() => prompt.section({
      name: `${providerName}/activation`,
      order: ACTIVATION_ORDER,
      text: ACTIVATION_TEXT,
    }));
  }
}
