"""Read-only checks of named local PDF copies and their Markdown index."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urlsplit


def index_entries(markdown: str) -> set[str]:
    """Accept literal code paths and simple relative Markdown link targets."""
    visible = re.sub(r"<!--.*?(?:-->|\Z)", "", markdown, flags=re.DOTALL)
    links = re.compile(r"\[[^\[\]\r\n]*\]\(([^)\r\n]+)\)")
    # A filename in a link label can disagree with the actual destination.
    paths = set(re.findall(r"`([^`\r\n]+)`", links.sub("", visible)))
    for target in links.findall(visible):
        try:
            url = urlsplit(target.strip().removeprefix("<").removesuffix(">"))
        except ValueError:
            continue
        if not url.scheme and not url.netloc and not url.path.startswith("/"):
            paths.add(unquote(url.path))
    return {unicodedata.normalize("NFC", p.removeprefix("./")) for p in paths}


def inspect_pdf(path: Path) -> tuple[str, int, bool]:
    if not path.is_file():
        raise ValueError(f"not a regular file: {path.name}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        header = stream.read(5)
        digest.update(header)
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
        size = stream.tell()
        stream.seek(max(0, size - 2048))
        markers = header == b"%PDF-" and stream.read().rstrip().endswith(b"%%EOF")
    return digest.hexdigest(), size, markers


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True, type=Path, help="Local Markdown index")
    parser.add_argument("--originals", type=Path, help="Separate source directory with the same filenames")
    parser.add_argument("copies", nargs="+", type=Path, help="PDF copies read back from the target")
    args = parser.parse_args()
    try:
        index = args.index.resolve(strict=True)
        if not index.is_file():
            raise ValueError("index is not a regular file")
        paths = index_entries(index.read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError) as error:
        print(json.dumps({"index_error": str(error)}, ensure_ascii=False))
        return 1

    results = []
    seen = {}
    for copy in args.copies:
        errors = []
        record = {"file": copy.name, "errors": errors}
        results.append(record)
        try:
            path = copy.resolve(strict=True)
            relative = path.relative_to(index.parent).as_posix()
            record["file"] = relative
            if unicodedata.normalize("NFC", relative) not in paths:
                errors.append("missing_index_entry")
            digest, size, markers = inspect_pdf(path)
            record.update(sha256=digest, bytes=size)
            if not markers:
                errors.append("invalid_pdf_markers")
            if digest in seen:
                errors.append("duplicate_bytes")
                record["duplicate_of"] = seen[digest]
            else:
                seen[digest] = relative
            if args.originals is not None:
                source = args.originals / copy.name
                if path.samefile(source):
                    errors.append("same_file_as_original")
                elif inspect_pdf(source)[0] != digest:
                    errors.append("sha256_mismatch")
        except (OSError, ValueError, RuntimeError) as error:
            errors.append(str(error))
    ok = not any(item["errors"] for item in results)
    print(json.dumps({"ok": ok, "originals_requested": args.originals is not None,
                      "files": results}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
