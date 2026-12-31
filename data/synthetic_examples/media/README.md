# Constructed media

Eleven patterns of 16 by 16 grey values in the plain PGM format. They were computed for this repository and show no person and no foreign material. They check the mechanics of rights, groups and splits, and they are no test set for a detector.

| Files | Content | Relation |
|---|---|---|
| `gradient-01` | Diagonal gradient | Original with a copy and an edit |
| `checker-01` | Checkerboard | Original with a copy |
| `stripes-01`, `dots-01` | Stripes and dots | Two originals that `stripes-dots-blend` combines |
| `rings-01`, `rings-02` | Rings around two centres | Two originals of one series, one with a copy |

A copy reduces the grey values to multiples of 32. The edit inverts a square of 6 by 6 values in the middle.

[inventory.json](inventory.json) states the origin, the rights and the relations of each file. After a change, `uv run python scripts/build_fixtures.py` writes the manifest, the report and the split again.
