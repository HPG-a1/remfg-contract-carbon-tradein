"""Reproducibility gate: rebuild every artefact in a scratch copy and compare bytes.

Compares the regenerated tables, figure source data and figures with the copies that
are committed in ``output/``. CSV and PNG files must match byte for byte. PDFs are
checked for presence only: the PDF device embeds a creation timestamp and re-subsets the
font program, so their bytes are not stable across runs even though the drawing is; the
PNG of the same drawing is the byte-level check of the figure content.

    python verify_outputs.py              # tables, figure data and figures
    python verify_outputs.py --no-figures # skip R, compare CSV files only
    python verify_outputs.py --keep       # keep the scratch directory for inspection

Exit code 0 means every artefact reproduced.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IGNORE = shutil.ignore_patterns('output', '__pycache__', '.git', '*.pyc', '.venv',
                                '_verify_*', '.Rhistory', '.RData')


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def run(cwd, *args):
    print('  $ python ' + ' '.join(args))
    done = subprocess.run([sys.executable, *args], cwd=str(cwd))
    if done.returncode != 0:
        sys.exit(f'reproduce.py {" ".join(args)} failed with exit code {done.returncode}')


def make_scratch():
    """A writable scratch directory: system temp first, then beside the package."""
    stamp = f'{os.getpid()}-{uuid.uuid4().hex[:8]}'
    for parent in (Path(tempfile.gettempdir()), ROOT.parent):
        base = parent / f'remfg-verify-{stamp}'
        try:
            base.mkdir()
            (base / 'pkg').mkdir()
            return base
        except OSError:
            shutil.rmtree(base, ignore_errors=True)
    sys.exit('cannot create a scratch directory in the system temp area or beside the package')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--no-figures', action='store_true', help='compare CSV files only; no R needed')
    parser.add_argument('--keep', action='store_true', help='keep the scratch directory')
    args = parser.parse_args(argv)

    committed = ROOT / 'output'
    if not committed.is_dir():
        sys.exit('output/ is missing: run "python reproduce.py all" first, then compare against a backup.')

    base = make_scratch()
    scratch = base / 'pkg'
    try:
        shutil.copytree(ROOT, scratch, ignore=IGNORE, dirs_exist_ok=True)
    except OSError as error:
        shutil.rmtree(base, ignore_errors=True)
        sys.exit(f'cannot copy the package into the scratch directory: {error}')
    print(f'scratch copy: {scratch}\n')
    fresh_dir = scratch / 'output'
    fresh_dir.mkdir(exist_ok=True)

    if args.no_figures:
        run(scratch, 'reproduce.py', 'scan')
        for number in range(1, 7):
            run(scratch, 'reproduce.py', 'table', str(number))
    else:
        run(scratch, 'reproduce.py', 'all')

    print('\ncomparing with the committed output/ ...')
    suffixes = ('.csv',) if args.no_figures else ('.csv', '.png', '.pdf')
    ok = True
    for target in sorted(committed.iterdir()):
        if target.suffix not in suffixes:
            continue
        fresh = fresh_dir / target.name
        if not fresh.exists():
            print(f'  MISSING      {target.name}')
            ok = False
            continue
        if target.suffix == '.pdf':
            same = True
            note = 'regenerated (PDF is not byte-stable; see the PNG of the same drawing)'
        else:
            same = sha256(fresh) == sha256(target)
            note = 'identical' if same else 'MISMATCH'
        ok &= same
        print(f'  {mark(same)} {target.name:<38} {note}')

    counts = {}
    for target in committed.iterdir():
        if target.suffix in suffixes:
            counts[target.suffix] = counts.get(target.suffix, 0) + 1
    if args.no_figures:
        print(f"\nartefacts compared: {counts.get('.csv', 0)} CSV "
              "(figures skipped: --no-figures)")
    else:
        print(f"\nartefacts compared: {counts.get('.csv', 0)} CSV, "
              f"{counts.get('.png', 0)} PNG, {counts.get('.pdf', 0)} PDF")
    print('RESULT:', 'PASS - every artefact reproduced' if ok else 'FAIL - see the lines above')

    if args.keep:
        print(f'scratch directory kept at {scratch}')
    else:
        shutil.rmtree(scratch.parent, ignore_errors=True)
    return 0 if ok else 1


def mark(same):
    return 'OK  ' if same else 'FAIL'


if __name__ == '__main__':
    sys.exit(main())
