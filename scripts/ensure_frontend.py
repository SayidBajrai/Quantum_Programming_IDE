#!/usr/bin/env python3
"""Build frontend/static/js from frontend/src TypeScript when missing or stale.

The browser still loads classic .js files. Those files are generated artifacts —
edit frontend/src/*.ts and let this script (or npm run build:ts) refresh them.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys


def project_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def source_entries(root: str) -> list[str]:
    src_dir = os.path.join(root, 'frontend', 'src')
    if not os.path.isdir(src_dir):
        return []
    return sorted(
        name
        for name in os.listdir(src_dir)
        if name.endswith('.ts') and not name.endswith('.d.ts')
    )


def output_path(root: str, entry: str) -> str:
    return os.path.join(root, 'frontend', 'static', 'js', entry[:-3] + '.js')


def needs_build(root: str) -> bool:
    entries = source_entries(root)
    if not entries:
        return False

    newest_src = 0.0
    for name in entries:
        newest_src = max(newest_src, os.path.getmtime(os.path.join(root, 'frontend', 'src', name)))

    global_dts = os.path.join(root, 'frontend', 'src', 'global.d.ts')
    if os.path.isfile(global_dts):
        newest_src = max(newest_src, os.path.getmtime(global_dts))

    build_script = os.path.join(root, 'scripts', 'build-ts.mjs')
    if os.path.isfile(build_script):
        newest_src = max(newest_src, os.path.getmtime(build_script))

    for name in entries:
        js_path = output_path(root, name)
        if not os.path.isfile(js_path):
            return True
        if os.path.getmtime(js_path) < newest_src:
            return True
    return False


def which(cmd: str) -> str | None:
    return shutil.which(cmd)


def run(cmd: list[str], cwd: str) -> None:
    print('>', ' '.join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def npm_cmd() -> list[str]:
    npm = which('npm.cmd') or which('npm')
    if not npm:
        raise RuntimeError(
            'Node.js/npm not found. Install Node.js 18+ from https://nodejs.org/ '
            'so the TypeScript frontend can be built.'
        )
    return [npm]


# Packages required to build/vendor the frontend (must match package.json).
REQUIRED_NPM_PACKAGES = ('esbuild', 'monaco-editor', 'typescript')


def dependencies_ok(root: str) -> bool:
    """True when required frontend npm packages are present (not just node_modules/)."""
    node_modules = os.path.join(root, 'node_modules')
    if not os.path.isdir(node_modules):
        return False
    for pkg in REQUIRED_NPM_PACKAGES:
        if not os.path.isfile(os.path.join(node_modules, pkg, 'package.json')):
            return False
    return True


def ensure_dependencies(root: str) -> None:
    npm = npm_cmd()
    if dependencies_ok(root):
        return
    package_lock = os.path.join(root, 'package-lock.json')
    package_json = os.path.join(root, 'package.json')
    if not os.path.isfile(package_json):
        raise RuntimeError(f'package.json not found at {package_json}')
    if os.path.isfile(package_lock):
        # npm ci removes incomplete node_modules and installs from the lockfile.
        run(npm + ['ci'], root)
    else:
        run(npm + ['install'], root)
    if not dependencies_ok(root):
        missing = [
            pkg
            for pkg in REQUIRED_NPM_PACKAGES
            if not os.path.isfile(os.path.join(root, 'node_modules', pkg, 'package.json'))
        ]
        raise RuntimeError(
            'npm finished but required packages are still missing: '
            + ', '.join(missing)
        )


def vendor_monaco(root: str) -> None:
    """Copy Monaco AMD build into frontend/static/vendor for offline use."""
    loader = os.path.join(root, 'frontend', 'static', 'vendor', 'monaco', 'vs', 'loader.js')
    if os.path.isfile(loader):
        return
    ensure_dependencies(root)
    script = os.path.join(root, 'scripts', 'vendor_monaco.mjs')
    if os.path.isfile(script):
        run(npm_cmd() + ['run', 'vendor:monaco'], root)


def build_frontend(root: str) -> None:
    ensure_dependencies(root)
    vendor_monaco(root)
    run(npm_cmd() + ['run', 'build:ts'], root)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--force',
        action='store_true',
        help='Rebuild even when outputs look up to date',
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='Exit 1 when a rebuild is needed; do not build',
    )
    parser.add_argument(
        '--quiet-ok',
        action='store_true',
        help='Stay silent when the frontend is already up to date',
    )
    args = parser.parse_args(argv)
    root = project_root()

    entries = source_entries(root)
    if not entries:
        print('ERROR: No TypeScript sources found under frontend/src', file=sys.stderr)
        return 1

    stale = needs_build(root)
    if args.check:
        return 1 if stale else 0

    # Always ensure Monaco is vendored (offline editor), even when JS is fresh.
    try:
        vendor_monaco(root)
    except Exception as exc:
        print(f'WARNING: Could not vendor Monaco: {exc}', file=sys.stderr)

    if not args.force and not stale:
        if not args.quiet_ok:
            print('Frontend JS is up to date.')
        return 0

    try:
        print('Building frontend from TypeScript...')
        build_frontend(root)
    except subprocess.CalledProcessError as exc:
        print(f'ERROR: Frontend build failed (exit {exc.returncode})', file=sys.stderr)
        return exc.returncode or 1
    except RuntimeError as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1

    print('Frontend build complete.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
