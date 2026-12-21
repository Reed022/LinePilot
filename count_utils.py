from dataclasses import dataclass

from docx import Document
from PySide6.QtCore import QObject, Signal
from pathlib import Path
from settings import Settings
import time
from decimal import Decimal, ROUND_HALF_UP
from math import floor, ceil

basedir = Path(__file__).resolve().parent
docdir = basedir / "test"

@dataclass
class FileResult:
    file_path: Path
    count: int
    lines: float

@dataclass
class CountResult:
    count: int
    lines: float
    billable_amount: float

class CountWorker(QObject):
    file_completed = Signal(int)
    count_completed = Signal(list)

    def __init__(self, settings: Settings, paths: list):
        super().__init__()
        self.paths = [Path(p) for p in paths]
        self.settings = settings

    def count_file(self, file_path):
        doc = Document(file_path)

        count = 0

        for para in doc.paragraphs:
            count += self.count_text(para.text)

        for table in doc.tables:
            seen_cells = set() # handles merged cells writing only unique cells
            for row in table.rows:
                for cell in row.cells:
                    if cell._tc not in seen_cells:
                        seen_cells.add(cell._tc) # _tc is underlying XML element for cell, if another is merged _tc will match
                        count += self.count_text(cell.text)

        for section in doc.sections:
            header = section.header
            for para in header.paragraphs:
                count += self.count_text(para.text)

            footer = section.footer
            for para in footer.paragraphs:
                count += self.count_text(para.text)

        return count

    def count_text(self, text: str) -> int:
        if self.settings.count_method == "chars":
            return len(text) if self.settings.include_spaces else len("".join(text.strip().split()))
        else:
            return len(text.split())

    def round_lines(self, lines) -> float:
        match self.settings.line_rounding_scheme:
            case "none":
                return lines
            case "standard":
                return float(Decimal(str(lines)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
            case "down":
                return floor(lines)
            case "up":
                return ceil(lines)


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
        for i, doc_file in enumerate(self.paths, start=1): # TODO: add .doc support - NECESSARY FOR 1.0 LAUNCH. Use doc2txt-antiword
            if doc_file.name.startswith("~$"): continue # skip temporary files created by Word when a document is open
            count = self.count_file(doc_file)
            lines = self.round_lines(count / self.settings.items_per_line)
            results.append(FileResult(file_path=doc_file, count=count, lines=lines))
            self.file_completed.emit(i)
        self.count_completed.emit(results)

def get_total_results(results: list[FileResult], line_rate: float) -> CountResult:
        count = sum(r.count for r in results)
        lines = sum(r.lines for r in results)
        billable_amount = lines * line_rate

        return CountResult(count, lines, billable_amount)
