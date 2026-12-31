# Normalised copies of the constructed media

Each [constructed pattern](../media/README.md) has one copy on the export path `fixtures-1`. The longer side becomes 12 pixels, and the copy is a JPEG file with quality 90 and without metadata. The settings fit the tiny patterns and are no proposal for a study.

[history.json](history.json) names the original, the state of the provenance check and every transformation of each copy. `not_checked` means that no validator exists yet. It does not mean that a manifest is missing.

The files are under the MIT licence like their originals. `uv run python scripts/build_fixtures.py` writes them again.
