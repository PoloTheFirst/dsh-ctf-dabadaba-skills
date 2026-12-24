<p align="center"><img src="../../assets/icon-180.png" width="44" height="44" alt="DSH CTF Dabadaba Skills icon"></p>

<h1 align="center">Authoring a guide</h1>

<p align="center"><a href="../../README.md">DSH CTF Dabadaba Skills</a> · <a href="../README.md">Guides</a> · <a href="../STATUS.md">Release guide</a> · <a href="../VERSIONS.md">Versions</a></p>

Start with the task readers can complete. Link to the relevant public guide and include one verifiable result. Keep release history and archived request text unchanged.

For a new guide, run `python3 tools/docs/new-document.py guide catalog-review` from the project root. Replace the draft questions and link the finished page from this handbook. Run `python3 tools/docs/manage.py refresh` and inspect the metadata diff. Only a repeatable refresh with a clean `check` result is ready for review.

Raw private input stays in ignored local storage. Use `python3 tools/docs/private_pins.py` only in a trusted checkout that has the private records.
