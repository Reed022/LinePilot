from dataclasses import dataclass

from docx import Document
from PySide6.QtCore import QObject, Signal
from pathlib import Path
import time

basedir = Path(__file__).resolve().parent
docdir = basedir / "test"

@dataclass
class FileResult:
    file_path: Path
    count: int
    lines: float

class CountWorker(QObject):
    file_completed = Signal(int)
    count_completed = Signal(list)

    def __init__(self, paths, count_method="chars"):
        super().__init__()
        self.paths = [Path(p) for p in paths]
        self.count_method = count_method # "chars" or "words" TODO: retrieve from settings JSON file

    def count_file(self, file_path):
        doc = Document(file_path)

        count = 0

        for para in doc.paragraphs:
            if self.count_method == "chars":
                count += len(para.text)
            elif self.count_method == "words":
                count += len(para.text.split())

        for table in doc.tables:
            seen_cells = set() # handles merged cells writing only unique cells
            for row in table.rows:
                for cell in row.cells:
                    if cell._tc not in seen_cells:
                        seen_cells.add(cell._tc) # _tc is underlying XML element for cell, if another is merged _tc will match
                        if self.count_method == "chars":
                            count += len(cell.text)
                        elif self.count_method == "words":
                            count += len(cell.text.split())

        for section in doc.sections:
            header = section.header
            for para in header.paragraphs:
                if self.count_method == "chars":
                    count += len(para.text)
                elif self.count_method == "words":
                    count += len(para.text.split())

            footer = section.footer
            for para in footer.paragraphs:
                if self.count_method == "chars":
                    count += len(para.text)
                elif self.count_method == "words":
                    count += len(para.text.split())

        return count

    def sweep_open_files(self):
        open_files = []
        for doc_file in self.paths:
            if doc_file.name.startswith("~$"): 
                open_files.append(doc_file.name)
        return open_files

    def num_files(self):
        count = 0
        for doc_file in self.paths:
            if not doc_file.name.startswith("~$"): count += 1
        print(f"{count}")
        return count

    def count_list_files(self):
        results = []
        for i, doc_file in enumerate(self.paths, start=1):
            if doc_file.name.startswith("~$"): continue # skip temporary files created by Word when a document is open
            count = self.count_file(doc_file)
            lines = count / 63 if self.count_method == "chars" else count / 11
            results.append(FileResult(file_path=doc_file, count=count, lines=lines))
            self.file_completed.emit(i)
            time.sleep(1) # TODO: remove this sleep, just for visualizing progress bar
        self.count_completed.emit(results)

#print(f"Character count: {char_count}")
#print(f"Line count based on characters: {(char_count / 63):.1f}")
#print(f"Word count: {word_count}")
#print(f"Line count based on words: {(word_count / 11):.1f}")
