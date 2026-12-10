/**
 * DeepSeek Harness (DSH) Cordis plugin bundling curated AAIF CTF skills.
 *
 * Registers a lazy `ctx.skills` provider resolving `skills/<name>/SKILL.md`
 * strictly relative to this package (`import.meta.url`), never the caller working directory.
 *
 * @module dsh-ctf-dabadaba-skills
 */
import type { Context } from '@deepseek-ai/cordis';
import { type SkillInvocationPolicy, type SkillProviderObservation } from '@deepseek-ai/dsh-skill';
import z from '@deepseek-ai/schemastery';
export declare const CTF_CATEGORIES: readonly ["ai-ml", "api", "blockchain", "cloud", "crypto", "forensics", "game-vm", "hardware", "jail", "live", "malware", "misc", "mobile", "network", "osint", "ppc", "pwn", "reverse", "science", "stego", "web", "workflow", "writeup"];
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
export declare const name = "dsh-ctf-dabadaba-skills";
/** Required DSH skill registry service. */
export declare const inject: readonly ["skills", "systemPrompt"];
/** Validated DSH plugin configuration schema. */
export declare const Config: z<PluginConfig>;
export interface ParsedSkillDocument {
    readonly name: string;
    readonly description: string;
    readonly category?: string;
    readonly invocation: SkillInvocationPolicy;
    readonly metadata?: Readonly<Record<string, unknown>>;
    readonly content: string;
}
/** Resolve the bundled skills directory relative to this module (never caller CWD). */
export declare function resolveBundledSkillsRoot(overrideDir?: string): string;
/** Parse and validate one AAIF/DSH SKILL.md document. */
export declare function parseSkillDocument(raw: string, expectedDirName: string): ParsedSkillDocument;
/** Determine whether a skill should be exposed under the resolved plugin configuration. */
export declare function isSkillEnabled(skillName: string, category: string | undefined, config: PluginConfig): boolean;
/**
 * Discover flat `skills/<skill-name>/SKILL.md` candidates (strictly non-recursive).
 */
export declare function discoverBundledSkills(skillsRoot: string, providerName: string, config: PluginConfig, signal?: AbortSignal, warn?: (message: string) => void): Promise<SkillProviderObservation>;
/**
 * Cordis plugin entrypoint: mounts the bundled CTF skill provider on `ctx.skills`
 * and guarantees clean teardown via `ctx.effect()`.
 */
/** Order of the activation section inside the assembled system prompt. */
export declare const ACTIVATION_ORDER = 900;
/**
 * Standing activation rule. The tool catalogue arrives as a list of one-line
 * summaries, which models routinely read as passive taxonomy; this section states
 * that the entries are procedures to load before probing the artifacts.
 */
export declare const ACTIVATION_TEXT: string;
export declare function apply(ctx: Context, config?: PluginConfig): void;
//# sourceMappingURL=index.d.ts.map