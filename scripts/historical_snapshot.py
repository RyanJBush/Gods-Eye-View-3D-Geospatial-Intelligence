"""Acquire the frozen historical input, or verify the deterministic local outputs."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PIN = json.loads((ROOT / "docs/historical-pin.json").read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def publish_identical(path, content):
    """Publish a complete file without overwriting a different local copy."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(content)
    try:
        try:
            os.link(temp, path)
        except FileExistsError:
            if path.read_bytes() != content:
                raise ValueError(f"existing file differs: {path.name}")
    finally:
        temp.unlink()


def install_snapshot(data, folder):
    actual = digest(data)
    if len(data) != PIN["bytes"] or actual != PIN["raw_sha256"]:
        raise ValueError(f"snapshot differs from the pin: received {len(data)} bytes, SHA-256 {actual}")
    name = PIN["filename"]
    meta = folder / "provenance.local.json"
    # Compare semantic metadata to permit an equivalent user's own JSON formatting.
    expected = PIN["acquisition"]
    if meta.exists() and json.loads(meta.read_bytes()) != expected:
        raise ValueError("existing acquisition record differs")
    files = {folder / name: data, folder / (name + ".sha256"): (actual + "\n").encode()}
    for path, content in files.items():
        if path.exists():
            if path.suffix == ".sha256" and path.read_text(encoding="ascii").lower().split()[:1] == [actual]:
                continue
            if path.read_bytes() != content:
                raise ValueError(f"existing file differs: {path.name}")
    for path, content in files.items():
        if path.suffix == ".sha256" and path.exists():
            continue
        publish_identical(path, content)
    if not meta.exists():
        publish_identical(meta, (json.dumps(expected, indent=2) + "\n").encode())
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--source", type=Path, help="previously acquired original GeoJSON")
    mode.add_argument("--fetch", action="store_true", help="request the exact original USGS query")
    mode.add_argument("--verify-output", action="store_true", help="check outputs from quakeexplorer real")
    args = parser.parse_args()
    try:
        if args.verify_output:
            for name, expected in PIN["artifact_sha256"].items():
                actual = digest((ROOT / "data/derived" / name).read_bytes())
                if actual != expected:
                    raise ValueError(f"{name} differs from pin: {actual}")
                print(f"{name} {actual}")
        else:
            if args.fetch:
                with urlopen(PIN["query"], timeout=30) as response:
                    data = response.read(PIN["bytes"] + 1)
                if len(data) > PIN["bytes"]:
                    raise ValueError(f"download exceeds the pinned {PIN['bytes']} bytes")
            else:
                data = args.source.read_bytes()
            print("Verified original SHA-256", install_snapshot(data, ROOT / "data/raw"))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"historical snapshot: {exc}\n")


if __name__ == "__main__":
    main()
