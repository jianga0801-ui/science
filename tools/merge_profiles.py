"""Merge base network profile with overlay files to produce runtime profiles.

Reads ``config/network_profiles/base.json`` and each ``*.overlay.json`` in the
same directory, merges them, and writes the result to
``skills/science_skills_common/network_profiles/``.

Usage::

    python tools/merge_profiles.py
    python tools/merge_profiles.py --dry-run
"""

from __future__ import annotations

import argparse
import copy
import json
import pathlib
import sys


CONFIG_DIR = pathlib.Path(__file__).resolve().parents[1] / "config" / "network_profiles"
RUNTIME_DIR = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills"
    / "science_skills_common"
    / "network_profiles"
)


def _deep_merge(base: dict, overlay: dict) -> dict:
    """Recursively merge *overlay* into *base* (mutates *base*)."""
    for key, value in overlay.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def merge_profile(base: dict, overlay: dict) -> dict:
    """Return a new profile dict with *overlay* merged into *base*.

    Handles the ``source_overrides`` key specially: each override is merged
    into the corresponding ``sources.<name>`` entry.  The wildcard key ``"*"``
    applies the override to **all** existing sources.
    """
    result = copy.deepcopy(base)
    overlay_copy = copy.deepcopy(overlay)

    source_overrides = overlay_copy.pop("source_overrides", {})
    _deep_merge(result, overlay_copy)

    sources = result.setdefault("sources", {})
    for source_name, override in source_overrides.items():
        if source_name == "*":
            for src in sources.values():
                _deep_merge(src, override)
        elif source_name in sources:
            _deep_merge(sources[source_name], override)
        else:
            sources[source_name] = override

    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Merge network profile overlays")
    parser.add_argument(
        "--dry-run", action="store_true", help="Print merged JSON without writing files."
    )
    parser.add_argument(
        "--config-dir", type=pathlib.Path, default=CONFIG_DIR,
        help="Directory containing base.json and *.overlay.json",
    )
    parser.add_argument(
        "--output-dir", type=pathlib.Path, default=RUNTIME_DIR,
        help="Directory to write merged profiles to",
    )
    args = parser.parse_args(argv)

    base_path = args.config_dir / "base.json"
    if not base_path.exists():
        print(f"[错误] 未找到基础 profile: {base_path}", file=sys.stderr)
        return 1

    base = json.loads(base_path.read_text(encoding="utf-8"))
    overlay_files = sorted(args.config_dir.glob("*.overlay.json"))

    if not overlay_files:
        print("[提示] 未找到 overlay 文件，仅输出 base profile。", file=sys.stderr)

    errors = 0
    for overlay_path in overlay_files:
        overlay = json.loads(overlay_path.read_text(encoding="utf-8"))
        profile_name = overlay.get("profile", overlay_path.stem.replace(".overlay", ""))
        merged = merge_profile(base, overlay)
        merged["profile"] = profile_name

        output_path = args.output_dir / f"{profile_name}.json"
        merged_json = json.dumps(merged, ensure_ascii=False, indent=2) + "\n"

        if args.dry_run:
            print(f"--- {profile_name} -> {output_path}")
            print(merged_json)
        else:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            output_path.write_text(merged_json, encoding="utf-8")
            print(f"[写入] {output_path}")

        # Round-trip self-check: compare with existing runtime file
        if output_path.exists():
            existing = json.loads(output_path.read_text(encoding="utf-8"))
            if existing != merged:
                print(
                    f"[警告] {output_path.name} 与 merge 输出不一致；"
                    f"请运行 release_check 验证。",
                    file=sys.stderr,
                )

    return errors


if __name__ == "__main__":
    raise SystemExit(main())
