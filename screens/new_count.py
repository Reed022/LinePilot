from PySide6.QtWidgets import QMenu, QWidget, QGridLayout, QHBoxLayout, QVBoxLayout, QGroupBox, QLabel, QPushButton, QListWidget, QAbstractItemView, QDialog, QProgressBar, QFileDialog, QDialogButtonBox, QMessageBox
from PySide6.QtCore import Qt, QThread, Signal
import count_utils as cutils
from pathlib import Path
from dataclasses import replace

from settings import Settings
from screens.settings_screens.count_settings import CountSettingsScreen, COUNTING_SCHEMES, ROUNDING_SCHEMES

basedir = Path(__file__).resolve().parent
SUPPORTED_EXTS = {".docx"} # later add support for .txt, .pdf, etc.

class NewCountScreen(QWidget):

    count_completed = Signal()

    def __init__(self, defaults: Settings):
        super().__init__()
        layout = QGridLayout()
        self.selected_paths = [] # list[Path] of files to count
        self.defaults = defaults # shared, read-only from this screen... current saved settings
        self.count_settings = replace(defaults) # private, working copy for this count

        # Title
        title = QLabel("New Line Count")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        font = title.font()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)

        # Top left buttons
        options_widget = QWidget()
        options_layout = QVBoxLayout()
        perform_count_button = QPushButton("Perform Count")
        perform_count_button.clicked.connect(self.confirm_count)
        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self.open_count_settings)
        self.exit_button = QPushButton("Exit Count")

        options_layout.addWidget(perform_count_button)
        options_layout.addWidget(settings_button)
        options_layout.addWidget(self.exit_button)

        options_widget.setLayout(options_layout)

        # Settings display
        self.settings_display = SettingsSummary()

        # File selection
        file_selector = QGroupBox("File Selection")
        file_selector_layout = QVBoxLayout()
        file_selector_buttons = QWidget()
        file_selector_buttons_layout = QHBoxLayout()

        files_list = QListWidget()
        files_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.files_list = files_list

        ## File selection buttons
        add_button = QPushButton("Add...")
        add_menu = QMenu(add_button)
        add_menu.addAction("Add Files...", self.add_files)
        add_menu.addAction("Add Folder...", self.add_folder)
        add_button.setMenu(add_menu)
        add_button.setStatusTip("Select files or folders to add to count list")


        remove_button = QPushButton("Remove")
        remove_button.setStatusTip("Remove selected files from count list")
        remove_button.clicked.connect(self.remove_selected)

        # TODO: Sort feature

        clear_button = QPushButton("Clear all")
        clear_button.setStatusTip("Clear all files in count list")
        clear_button.clicked.connect(self.clear_selected)

        file_selector_buttons_layout.addWidget(add_button)
        file_selector_buttons_layout.addWidget(remove_button)
        file_selector_buttons_layout.addWidget(clear_button)
        file_selector_buttons.setLayout(file_selector_buttons_layout)

        # File selection layout
        file_selector_layout.addWidget(files_list)
        file_selector_layout.addWidget(file_selector_buttons)
        file_selector.setLayout(file_selector_layout)

        # Set up layout
        layout.addWidget(title, 0, 0, 1, 2) # Title spans both columns
        layout.addWidget(options_widget, 1, 0)
        layout.addWidget(self.settings_display, 1, 1)
        layout.addWidget(file_selector, 2, 0, 1, 2)

        self.setLayout(layout)

    def begin_new_count(self):
        self.count_settings = replace(self.defaults)
        self.selected_paths.clear()
        self.files_list.clear()
        self.settings_display.update_from(self.count_settings, self.selected_paths)

    def perform_count(self):
        # Instantiate progress screen
        self.progress_window = CountProgressScreen(self.count_worker.num_files())
        self.progress_window.setWindowModality(Qt.WindowModality.ApplicationModal)
        # Count worker already created from check_open_files, create count thread
        self.count_thread = QThread(self)

        # Make thread and signal connections
        self.count_worker.moveToThread(self.count_thread) # move to thread
        self.count_worker.file_completed.connect(self.progress_window.progress.setValue) # update progress bar
        self.count_worker.count_completed.connect(self.progress_window.accept) # close dialog when finished
        self.count_worker.count_completed.connect(self.on_count_finished) # opens completion dialog when finished
        self.count_worker.count_completed.connect(self.count_thread.quit) # quit thread when finished
        self.count_thread.started.connect(self.count_worker.count_list_files) # perform count when thread begins
        self.count_thread.finished.connect(self.count_worker.deleteLater) # delete worker and thread 
        self.count_thread.finished.connect(self.count_thread.deleteLater)

        # begin thread and open progress window
        self.count_thread.start()
        self.progress_window.open()

    def on_count_finished(self, results):
        self.last_results = results

        # process results # TODO: also save results into database # TODO: also button for displaying extended results (files with their individual counts)
        count = sum(r.count for r in results)
        lines = sum(r.lines for r in results)
        billable_amount = lines * self.count_settings.line_rate

        self.completion_window = CountCompletionScreen(self.selected_paths, count, lines, billable_amount)
        self.completion_window.finish_button.clicked.connect(self.exit_count)
        self.completion_window.exec()

    def exit_count(self):
        self.count_settings = replace(self.defaults)
        self.selected_paths.clear()
        self.files_list.clear()
        self.completion_window.accept()
        self.count_completed.emit()

    
    def check_open_files(self):
        self.count_worker = cutils.CountWorker(self.count_settings, self.selected_paths)
        if self.count_worker.sweep_open_files() != []:
            # display warning dialog
            self.warning_window = OpenFilesWarning()
            self.warning_window.cancel_button.clicked.connect(lambda: self.warning_window.reject())
            self.warning_window.proceed_button.clicked.connect(lambda: self.warning_window.accept())
            self.warning_window.accepted.connect(self.perform_count)
            self.warning_window.exec()

        else:
            self.perform_count()

    def confirm_count(self):
        self.confirm_window = CountConfirmationScreen(self.selected_paths)
        self.confirm_window.settings_display.update_from(self.count_settings, self.selected_paths)
        self.confirm_window.cancel_button.clicked.connect(lambda: self.confirm_window.reject())
        self.confirm_window.confirm_button.clicked.connect(lambda: self.confirm_window.accept())
        self.confirm_window.accepted.connect(self.check_open_files)
        self.confirm_window.exec()

    def add_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select Files to Count", "", "Word Documents (*.docx)")
        self._add_paths(Path(f) for f in files)

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Count")
        if folder:
            found = (p for p in Path(folder).rglob("*")
                     if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
                     and not p.name.startswith("~$")) # ignore temp files created by Word
            self._add_paths(found)

    def _add_paths(self, paths):
        existing = set(self.selected_paths)
        for p in paths:
            p = p.resolve()
            if p not in existing:
                existing.add(p)
                self.selected_paths.append(p)
                self.files_list.addItem(str(p))
        self.settings_display.update_from(self.count_settings, self.selected_paths)

    def remove_selected(self):
        for item in self.files_list.selectedItems():
            self.selected_paths.remove(Path(item.text()))
            self.files_list.takeItem(self.files_list.row(item))
            self.settings_display.update_from(self.count_settings, self.selected_paths)

    def clear_selected(self):
        self.selected_paths.clear()
        self.files_list.clear()
        self.settings_display.update_from(self.count_settings, self.selected_paths)

    def open_count_settings(self):
        self.settings_screen = TempSettingsScreen(self.count_settings, self)
        if self.settings_screen.exec(): self.settings_display.update_from(self.count_settings, self.selected_paths)
        # when settings screen closed, apply values to settings display


class TempSettingsScreen(QDialog):

    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Count Settings")
        self.settings = settings
        layout = QVBoxLayout()
        label = QLabel("These changes will only apply to this count!\n" \
                        "To save changes for all future counts, use the Settings screen from the Main Menu.")

        self.panel = CountSettingsScreen()
        self.panel.load_from(settings)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(label)
        layout.addWidget(self.panel)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def accept(self):
        self.panel.apply_to(self.settings)
        super().accept()

class SettingsSummary(QGroupBox):
    def __init__(self, title = "Current Count Settings"):
        super().__init__(title)

        settings_layout = QVBoxLayout()
        self.files_selected_label = QLabel()
        self.count_method_label = QLabel()
        self.items_per_line_label = QLabel()
        self.line_rate_label = QLabel()
        self.line_rounding_scheme = QLabel()
        settings_layout.addWidget(self.files_selected_label)
        settings_layout.addWidget(self.count_method_label)
        settings_layout.addWidget(self.items_per_line_label)
        settings_layout.addWidget(self.line_rate_label)
        settings_layout.addWidget(self.line_rounding_scheme)
        self.setLayout(settings_layout)

    # Settings population & updating

    def update_from(self, settings: Settings, paths):
        counting_scheme = "none"
        for text, m, sp in COUNTING_SCHEMES:
            if m == settings.count_method and sp == settings.include_spaces:
                counting_scheme = text

        self.files_selected_label.setText(f"Files Selected: {len(paths)}")
        self.count_method_label.setText(f"Count Method: {counting_scheme}")
        self.items_per_line_label.setText(f"{"Characters" if settings.count_method == "chars" else "Words"} per line: {str(settings.items_per_line)}")
        self.line_rate_label.setText(f"Line Rate: ${settings.line_rate:.2f}")

        for text, r, _ in ROUNDING_SCHEMES:
            if r == settings.line_rounding_scheme:
                rounding_scheme = text
            else:
                rounding_scheme = "none"

        self.line_rounding_scheme.setText(f"Line Rounding Scheme: {rounding_scheme}")

class CountProgressScreen(QDialog):
    def __init__(self, total_files):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("Counting lines...")
        self.progress = QProgressBar()
        self.progress.resize(100, 20)
        self.progress.setRange(0, total_files)
        self.progress.setValue(0)
        


        layout.addWidget(label)
        layout.addWidget(self.progress)
        self.setLayout(layout)

class OpenFilesWarning(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Warning: Open Files Detected")
        layout = QVBoxLayout()
        warning_label = QLabel("Warning: One or more files in the count list are currently open. Unsaved changes will not be counted. For best accuracy, save and close all files before proceeding.")
        warning_label.setWordWrap(True)
        # TODO: display open files in list
        buttons_layout = QHBoxLayout()
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setDefault(True)
        self.proceed_button = QPushButton("Proceed Anyway")
        buttons_layout.addWidget(self.cancel_button)
        buttons_layout.addWidget(self.proceed_button)
        
        layout.addWidget(warning_label)
        layout.addLayout(buttons_layout)
        self.setLayout(layout)

class CountConfirmationScreen(QDialog):
    def __init__(self, selected_paths):
        super().__init__()
        self.setWindowTitle("Confirm Count")
        layout = QVBoxLayout()

        self.settings_display = SettingsSummary()

        # File list
        files_list_box = QGroupBox("Selected Files")
        files_list_layout = QVBoxLayout()
        files_list = QListWidget()
        files_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        for path in selected_paths:
            files_list.addItem(str(path))
        files_list_layout.addWidget(files_list)
        files_list_box.setLayout(files_list_layout)

        verification_label = QLabel("Press 'Confirm' to begin the line count with the above settings.")
        changes_label = QLabel("Press 'Cancel' to return to the previous screen and make changes.")
        # font?

        buttons_layout = QHBoxLayout()
        self.cancel_button = QPushButton("Cancel")
        self.confirm_button = QPushButton("Confirm")
        self.confirm_button.setDefault(True)
        buttons_layout.addWidget(self.cancel_button)
        buttons_layout.addWidget(self.confirm_button)

        layout.addWidget(self.settings_display)
        layout.addWidget(files_list_box)
        layout.addWidget(verification_label)
        layout.addWidget(changes_label)
        layout.addLayout(buttons_layout)
        self.setLayout(layout)


class CountCompletionScreen(QDialog):
    def __init__(self, selected_paths, count, lines, billable_amount):
        super().__init__()
        self.setWindowTitle("Count Complete")
        layout = QVBoxLayout()

        # Redisplay settings

        settings_display = QGroupBox("Current Count Settings")
        settings_layout = QVBoxLayout()
        files_selected_label = QLabel(f"Files Selected: {len(selected_paths)}")
        chars_per_line_label = QLabel("Characters per line: 0")
        line_rate_label = QLabel("Line Rate: $0.00/line")
        settings_layout.addWidget(files_selected_label)
        settings_layout.addWidget(chars_per_line_label)
        settings_layout.addWidget(line_rate_label)
        settings_display.setLayout(settings_layout)

        completion_label = QLabel("Line count complete!")

        # Results display

        results_display = QGroupBox("Count Results")
        results_layout = QVBoxLayout()

        count_label = QLabel(f"Total Characters: {count}")
        lines_label = QLabel(f"Total Lines: {lines:.1f}")
        billable_label = QLabel(f"Billable Amount: ${billable_amount:.2f}")

        results_layout.addWidget(count_label)
        results_layout.addWidget(lines_label)
        results_layout.addWidget(billable_label)
        results_display.setLayout(results_layout)

        # Dialog options

        buttons_layout = QHBoxLayout()
        self.extended_results_button = QPushButton("View Extended Results")
        self.extended_results_button.setStatusTip("View a detailed list of all files counted and their individual counts")
        self.finish_button = QPushButton("Finish")
        self.finish_button.setDefault(True)
        buttons_layout.addWidget(self.extended_results_button)
        buttons_layout.addWidget(self.finish_button)

        layout.addWidget(settings_display)
        layout.addWidget(completion_label)
        layout.addWidget(results_display)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)
