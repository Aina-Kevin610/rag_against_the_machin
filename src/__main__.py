import argparse
from .model import Process
from pathlib import Path


def parse_arg() -> dict[str, int | str]:
    """
    parser function for all arguments.

    return:
        dict containing all result of the arguments.
    """
    parser = argparse.ArgumentParser(description="get all arguments")
    parser.add_argument(
        "--max-chunck-size",
        type=int,
        default=2000,
        help="the maximum chunck size (< 2000)"
    )

    parser.add_argument(
        "-s",
        "--search",
        action="store_true",
        help="searching only"
    )

    parser.add_argument(
        "-c",
        "--corpus",
        type=Path,
        default=Path("data/raw")
    )
    arguments = parser.parse_args()

    return {
        "max-chunk-size": arguments.max_chunck_size,
        "search": arguments.search,
        "corpus_path": arguments.corpus,
        "output": "data/processed"
    }


def main() -> None:
    """main function."""
    arg = parse_arg()
    process = Process(corpus_path=arg['corpus_path'])
    process.run()


if __name__ == "__main__":
    main()
