from pathlib import Path


class CommandeError(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class Cli:
    def index(self, max_chunk_size: int = 2000) -> None:
        if max_chunk_size > 2000:
            raise CommandeError("max chunck size must be <= 2000")
        print("Ingestion complete! Indices saved under data/processed/")

    def search_dataset(
            self,
            dataset_path: str,
            k: int,
            save_directory: str
            ) -> None:
        print(
            f"Saved student_search_results to {save_directory}"
              )
