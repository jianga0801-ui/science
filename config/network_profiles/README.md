# Network Profiles

## Overlay System

Network profiles use a **base + overlay** architecture to avoid duplicating the full source list across every profile variant.

| File | Role |
|------|------|
| `base.json` | Complete source definitions (official API, mirrors, alternatives, strategy, license notes) for every database. Official sources only, no mirror rewriting. |
| `china.overlay.json` | Domestic network optimizations layered on top of `base.json`. Adds PDBJ mirror for PDB downloads, Europe PMC fallback for PubMed, and Tsinghua PyPI mirror. |
| `enterprise.overlay.json` | Intranet / self-hosted template. Wildcards all sources to `customize_per_enterprise_network`; actual private addresses can be supplied via `SCIENCE_NETWORK_PROFILE_DIR`. |

## How Merges Work

`tools/merge_profiles.py` merges `base.json` with each `*.overlay.json` file:

1. Start with a copy of `base.json`.
2. Override top-level keys (`profile`, `description`, `proxy_env`, `pypi`) from the overlay.
3. Apply `source_overrides`: for each named source, deep-merge the override fields onto the base source entry. The wildcard key `"*"` applies overrides to every source.
4. Write the merged result as `{profile_name}.json` into `skills/science_skills_common/network_profiles/`.

At **runtime**, `http_client.py` loads the pre-merged `{name}.json` from the package — it never reads overlay files directly.

To regenerate runtime profiles from overlay sources:

```powershell
python tools/merge_profiles.py
# or preview without writing:
python tools/merge_profiles.py --dry-run
```

## Adding a New Profile

1. Create `config/network_profiles/{name}.overlay.json` with only the fields that differ from `base.json`.
2. Add `"{name}"` to `network_profiles` in `config/package_manifest.json`.
3. Run `python tools/merge_profiles.py` and keep `config/network_profiles/{name}.json` in sync if storing merged copies at the repository root.

## Modifying an Existing Profile

- **To change a source for all profiles**: edit `base.json`.
- **To change a source for one profile only**: edit the corresponding `.overlay.json`.
- **To add a new data source**: add it to `base.json` first, then add overrides in any overlay that needs non-default behavior.

After editing, run `python tools/merge_profiles.py` and `python -m unittest tests/test_http_client_network_profiles.py` to verify consistency.
