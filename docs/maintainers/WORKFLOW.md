<p align="center"><img src="../../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">Review a documentation change</h1>

<p align="center"><a href="../../README.md">DSH CTF Dabadaba Skills</a> · <a href="../README.md">Guides</a> · <a href="../STATUS.md">Release guide</a> · <a href="../VERSIONS.md">Versions</a></p>

1. Read [the change guidelines](CHANGELOG_GUIDELINES.md) and review the task against the public guides.
2. Run `python3 tools/docs/manage.py check`. If the inventory is stale, inspect the changes before refreshing. Repeat the check and review `git diff --check`.
3. Use the package manager version in `package.json`. Install with `pnpm install --frozen-lockfile --ignore-scripts` and run the checks in `.github/workflows/validate.yml`. The build must leave the committed library unchanged.
4. Verify the public package contains no private input, local configuration or unpublished records. Keep release approval separate from a branch update.
