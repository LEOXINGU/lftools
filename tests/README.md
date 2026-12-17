# LFTools release checks

Keep this directory in Git. The installer excludes it. Run from the repository root.

- Run the Python unit tests with `python -m unittest discover -s tests`.
- Run `python tests/package_plugin.py dist` in a clean checkout with Git installed. The script also includes local, untracked runtime files in the listed directories. Check `git status` before release.
- Extract the ZIP outside the checkout. In the QGIS Python environment run `python tests/qgis_release.py PATH_TO_EXTRACTED_LFTOOLS PROFILE_WITH_WMM`. The second directory must contain verified WMM2020 and WMM2025 installations. The test copies them into an isolated profile. Add `--online` to check a GitHub release and GEM-15 STAC.
- Additional QGIS integration tests use local fixtures. See each script for arguments. Never commit survey files, profiles, executable packages or test output.
- Scan the extracted package using Bandit and detect-secrets. Review results against the current QGIS rules at https://plugins.qgis.org/docs/security-scanning/rules before submitting.
