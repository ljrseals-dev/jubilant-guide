# Asset spec (v0.1.0 — defaults, not yet verified against the engine)

| Class | Max tris (LOD0) | Max materials | Max texture |
|---|---|---|---|
| prop | 10,000 | 4 | 2048 |
| character | 50,000 | 8 | 4096 |
| environment | 100,000 | 16 | 4096 |

Rules enforced by the validator: names are `Letters_Digits` joined by single underscores; scale and rotation applied;
UVs present; no n-gons (>4 sides); ≤4 joint influences per vertex; ≤128 bones; textures exist and fit the limit.
Conventions: LODs `Name_LOD0/_LOD1` (only LOD0 counts toward budget); collision proxies `Name_COL` (exempt from UV/material rules).
Warnings: non-manifold edges on non-collision meshes.
Not yet checked: required PBR maps, pivot/origin rules, socket empties.
