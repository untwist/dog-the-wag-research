"""Small helpers shared by the calculators in this folder."""

import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validated_brand():
    return json.loads(Path(__file__).with_name("brand.json").read_text("utf-8"))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(text):
    return sha256(text.encode()).hexdigest()


def encode_json(value):
    text = json.dumps(value, indent=2, sort_keys=True, allow_nan=False)
    return (text + "\n").encode("utf-8")


def display_name(path):
    path = path.resolve()
    return (path.relative_to(ROOT) if path.is_relative_to(ROOT) else path).as_posix()


def input_hashes(paths):
    return {display_name(p): sha256(p.read_bytes()).hexdigest() for p in paths}


def scratch_output(path):
    """Allow the ignored build folder, or anywhere outside the repository."""
    target = path.resolve()
    if target.is_relative_to(ROOT) and not target.is_relative_to(ROOT / "build"):
        raise ValueError("Write to the build folder, or to a path outside this project")
    return target
