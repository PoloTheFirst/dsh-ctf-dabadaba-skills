## Summary

- [ ] Describe the skill, script, or plugin change clearly.

## Verification Checklist

- [ ] `pnpm run typecheck` and `pnpm run build` pass with zero errors (and updated `lib/` is committed).
- [ ] `pnpm run validate` (`node scripts/validate-repo.mjs`) passes all AAIF, link, SVG, secret, and version-sync checks.
- [ ] Every modified `SKILL.md` stays strictly under 500 lines (target `<250`) with concise third-person description.
- [ ] All bundled Python/shell helpers are portable (no hardcoded user paths) and compile cleanly (`python3 -m py_compile`).
- [ ] Authorized-use and defensive hygiene verified (no leaked tokens, private flags, or offensive payloads).
