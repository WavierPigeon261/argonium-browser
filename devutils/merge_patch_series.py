#!/usr/bin/env python3
"""Merge upstream and Argonium patch-series ordering without stale upstream entries."""

import argparse
from pathlib import Path
import sys

DOWNSTREAM_PATCH_PREFIX = 'ungoogled-chromium/windows/windows-argonium-'
DOWNSTREAM_PATCHES = {
    'ungoogled-chromium/windows/windows-disable-private-verification-tokens.patch',
}


def _entries(content: str) -> list[str]:
    entries = [line.strip() for line in content.splitlines() if line.strip()]
    if len(entries) != len(set(entries)):
        raise ValueError('Patch series contains duplicate entries.')
    return entries


def merge_patch_series(upstream: str, local: str) -> str:
    """Keep upstream order, retaining the Argonium-specific local series entries."""
    upstream_entries = _entries(upstream)
    local_entries = _entries(local)
    seen = set(upstream_entries)
    downstream_entries = [
        entry
        for entry in local_entries
        if entry.startswith(DOWNSTREAM_PATCH_PREFIX) or entry in DOWNSTREAM_PATCHES
    ]
    merged = upstream_entries + [
        entry for entry in downstream_entries if entry not in seen
    ]
    return '\n'.join(merged) + ('\n' if merged else '')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('upstream_series', type=Path)
    parser.add_argument('local_series', type=Path)
    args = parser.parse_args()
    try:
        upstream = args.upstream_series.read_text(encoding='utf-8')
        local = args.local_series.read_text(encoding='utf-8')
        merged = merge_patch_series(upstream, local)
    except ValueError as error:
        parser.error(str(error))
    upstream_entries = set(_entries(upstream))
    local_entries = _entries(local)
    stale_entries = [
        entry
        for entry in local_entries
        if entry not in upstream_entries
        and not entry.startswith(DOWNSTREAM_PATCH_PREFIX)
        and entry not in DOWNSTREAM_PATCHES
    ]
    if stale_entries:
        print(
            'Ignoring local series entries no longer present upstream: '
            + ', '.join(stale_entries),
            file=sys.stderr,
        )
    print(merged, end='')


if __name__ == '__main__':
    main()
