import argparse


def parse_arg() -> dict[str, int]:
    parser = argparse.ArgumentParser(description="get all arguments")
    parser.add_argument(
        "--max-chunck-size",
        type=int,
        default=2000,
        help="enter the maximum chunck size (< 2000)"
    )

    # parser.add_argument(
    #     "--search",
    #     type=str,

    # )
    arguments = parser.parse_args()

    return {
        "max-chunk-size": arguments.max_chunck_size
    }


def main() -> None:
    arg = parse_arg()
    print(arg)


if __name__ == "__main__":
    main()
