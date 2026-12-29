#!/usr/bin/env python3
"""Compare Argonium's Chromium pin with the upstream Windows repository."""

import argparse


def parse_version(version: str) -> tuple[int, int, int, int]:
    """Parse a four-component Chromium version."""
    normalized = version.strip()
    components = normalized.split('.')
    if len(components) != 4 or any(not item.isdecimal() for item in components):
        raise ValueError(
            f'Expected a four-component numeric version, got {version!r}')
    return (
        int(components[0]),
        int(components[1]),
        int(components[2]),
        int(components[3]),
    )


def is_newer_version(local_version: str, upstream_version: str) -> bool:
    """Return whether upstream_version is numerically newer than local_version."""
    return parse_version(upstream_version) > parse_version(local_version)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_version')
    parser.add_argument('upstream_version')
    args = parser.parse_args()

    local_version = args.local_version.strip()
    upstream_version = args.upstream_version.strip()
    try:
        update_available = is_newer_version(local_version, upstream_version)
    except ValueError as error:
        parser.error(str(error))

    print(f'local_version={local_version}')
    print(f'upstream_version={upstream_version}')
    print(f'update_available={str(update_available).lower()}')


if __name__ == '__main__':
    main()
