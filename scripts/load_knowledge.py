from __future__ import annotations

from app.knowledge.loader import load_text_file
from app.knowledge.splitter import split_text


def main(path: str) -> None:
    text = load_text_file(path)
    chunks = split_text(text)
    print(f"Loaded {len(chunks)} chunks from {path}")


if __name__ == "__main__":
    import sys

    main(sys.argv[1])

