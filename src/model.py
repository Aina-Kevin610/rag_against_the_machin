from pathlib import Path
from pprint import pprint
from pydantic import BaseModel


class Process(BaseModel):
    corpus_path: Path
    result_md: list = []
    result_py: list = []


    def _get_important_file(self, corpus: Path) -> dict[str, list[Path]] | None:
        all_files = []
        current_content = [Path(file) for file in corpus.iterdir()]
        for file in current_content:
            if file.is_dir():
                self._get_important_file(file)
            elif file.is_file():
                all_files.append(file)

        self.result_md = [f for f in all_files if f.suffix in (".md", ".txt")]
        self.result_py = [f for f in all_files if f.suffix == '.py']


    def run(self) -> int:
        self._get_important_file(self.corpus_path)
        pprint(self.result_py)
        pprint(self.result_md)

        return 0
