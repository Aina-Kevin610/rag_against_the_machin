import argparse
import fire
from .model import *
from pathlib import Path


def main() -> None:
    """main function."""
    # process = Process(corpus_path=arg['corpus_path'])
    # process.run()


if __name__ == "__main__":
    fire.Fire(Cli)
    # print(a[0])
