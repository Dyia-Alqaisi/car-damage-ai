# Review round 2 — Claude reviews Codex's phase 5 + 7 code

Verified: 42/42 tests pass when run independently (needed `--basetemp`; the shared pytest temp folder was locked by the Codex sandbox — environment issue, not code).

## Must fix
1. **Always-replace damage spills onto neighbour parts** (`severity.py`). A `lamp_broken` mask overlapping the bumper by >= 15% makes the *bumper* "replace". Always-replace types must only force replace on their own part family: lamp_broken -> headlight/tail_light, glass_shatter -> windshield/back_glass/mirror, tire_flat -> wheel. On other parts they should count as surface damage (treat like a dent of the same area) or be ignored, and the line should note it.
2. **Repair/replace logic is hard-coded** (dent severe -> replace, crack moderate -> replace) and duplicates `pricing/repair_rules.csv`. Read decisions from `repair_rules.csv` (single source of truth) so a garage-driven change needs no code change.
3. **Always-replace masks inflate the ratio of other damages** on the same part: the union used for severity should only include damages that use area thresholds.

## Should fix
4. Add tests for 1-3.
5. Tests fail on a fresh machine user because pytest's default temp dir can be locked: add `--basetemp` (e.g. in `pytest.ini`: `addopts = -p no:cacheprovider --basetemp=.pytest_tmp`) and gitignore it.

## Good
Multi-part assignment, union per part instance, demo-price flag, idempotency, audit atomicity, claim-level auth, EXIF strip + blur before storage, version hashes on claims.
