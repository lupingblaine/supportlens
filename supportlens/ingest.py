import argparse
from pathlib import Path

from .index import FORMATS, KB, Index


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=Path, default=KB)
    parser.add_argument("--size", type=int, default=600)
    parser.add_argument("--overlap", type=int, default=80)
    args = parser.parse_args()
    paths = sorted(p for p in args.path.rglob("*") if p.is_file() and p.suffix.lower() in FORMATS)
    docs, chunks, avg = Index().ingest(paths, args.size, args.overlap)
    print(f"Docs: {docs} | Chunks: {chunks} | Avg chunk length: {avg:.1f} characters")


if __name__ == "__main__":
    main()
