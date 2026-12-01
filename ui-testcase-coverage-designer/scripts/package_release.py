from __future__ import annotations

import argparse
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXCLUDED_NAMES = {
    "__pycache__",
    ".DS_Store",
    "Thumbs.db",
}


def read_version() -> str:
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(
        r'(?ms)^metadata:\s*\n(?:(?:[ \t]+[^\n]*)\n?)*?'
        r'[ \t]+version:\s*"([^"]+)"',
        text,
    )
    if not match:
        raise SystemExit("SKILL.md metadata 中找不到 version")
    return match.group(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Agent release zip.")
    parser.add_argument("--version", help="Release version; defaults to SKILL.md version")
    parser.add_argument(
        "--output",
        type=Path,
        help="Output zip path; defaults to dist/test-case-design-skill-v<version>.zip",
    )
    args = parser.parse_args()

    version = args.version or read_version()
    output = args.output or REPO / "dist" / f"test-case-design-skill-v{version}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ui-testcase-coverage-designer-") as temp:
        staged = Path(temp) / "ui-testcase-coverage-designer"
        shutil.copytree(
            ROOT,
            staged,
            ignore=shutil.ignore_patterns(*EXCLUDED_NAMES),
        )
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(staged.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(staged.parent))

    print(f"Built {output} ({output.stat().st_size} bytes)")
    print("Excluded: __pycache__/, .DS_Store, Thumbs.db")


if __name__ == "__main__":
    main()
