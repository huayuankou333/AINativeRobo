"""Verify archived T03.03 files and optionally export only the frozen Agent inputs."""
import argparse
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFESTS = {
    'public': '4ff5e6679d69ee1c3b238c20652ceeed70141c4b01636ac0ec7a16a9836b53af',
    'reference': '62f2693f0e0518db1d7f21f60227908046c6c4af53f2d0ef508b87fb79f56c17',
    'joint': '5e988dc6d68670e8de53a25d62314f9265e4faa751a6031eb2cd0c6addac0151',
}


def checked(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f'Checksum mismatch: {path.relative_to(ROOT)}')
    return data


def verify() -> dict[str, bytes]:
    public = {}
    for name, digest in MANIFESTS.items():
        folder = ROOT / name
        manifest = checked(folder / 'manifest.sha256', digest)
        records = manifest.decode('utf-8').splitlines()
        if name == 'public':
            public['manifest.sha256'] = manifest
        for row in records:
            expected, relative = row.split('  ', 1)
            data = checked(folder / relative, expected)
            if name == 'public':
                public[relative] = data
        print(f'{name}: verified manifest and {len(records)} files')
    return public


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-public', type=Path, metavar='OUTPUT.zip',
                        help='Create a new ZIP of verified inputs only. Never overwrite an existing file.')
    args = parser.parse_args()
    public = verify()
    if args.export_public:
        # Use exactly the bytes checked above, never recursively copy a working tree.
        with zipfile.ZipFile(args.export_public, 'x', zipfile.ZIP_DEFLATED) as archive:
            for relative, data in sorted(public.items()):
                archive.writestr(zipfile.ZipInfo(relative), data, compress_type=zipfile.ZIP_DEFLATED)
        print(f'Exported {len(public)} files to {args.export_public}')


if __name__ == '__main__':
    main()
