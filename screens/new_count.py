from PySide6.QtWidgets import QWidget, QGridLayout, QHBoxLayout, QVBoxLayout, QGroupBox, QLabel, QPushButton, QListWidget, QAbstractItemView, QDialog, QProgressBar
from PySide6.QtCore import Qt, QThread, QTimer
import count_utils as cutils
from pathlib import Path

basedir = Path(__file__).resolve().parent

class NewCountScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QGridLayout()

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
        self.exit_button = QPushButton("Exit Count")

        options_layout.addWidget(perform_count_button)
        options_layout.addWidget(settings_button)
        options_layout.addWidget(self.exit_button)

        options_widget.setLayout(options_layout)

        # Settings display
        settings_display = QGroupBox("Current Count Settings")
        settings_layout = QVBoxLayout()
        files_selected_label = QLabel("Files Selected: 0")
        chars_per_line_label = QLabel("Characters per line: 0")
        line_rate_label = QLabel("Line Rate: $0.00/line")
        settings_layout.addWidget(files_selected_label)
        settings_layout.addWidget(chars_per_line_label)
        settings_layout.addWidget(line_rate_label)
        settings_display.setLayout(settings_layout)

        # File selection
        file_selector = QGroupBox("File Selection")
        file_selector_layout = QVBoxLayout()
        file_selector_buttons = QWidget()
        file_selector_buttons_layout = QHBoxLayout()

        files_list = QListWidget()
        files_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        files_list.addItem("Pretend this is a file")
        # TODO: When file selection implemented, update list with new files

        ## File selection buttons
        add_button = QPushButton("Add...")
        add_button.setStatusTip("Select files to add to count list")
        remove_button = QPushButton("Remove")
        remove_button.setStatusTip("Remove selected files from count list")
        # TODO: Sort feature
        clear_button = QPushButton("Clear all")
        clear_button.setStatusTip("Clear all files in count list")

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
        layout.addWidget(settings_display, 1, 1)
        layout.addWidget(file_selector, 2, 0, 1, 2)

        self.setLayout(layout)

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
        self.count_worker.count_completed.connect(self.count_thread.quit) # quit thread when finished
        self.count_thread.started.connect(self.count_worker.count_list_files) # perform count when thread begins
        self.count_thread.finished.connect(self.count_worker.deleteLater) # delete worker and thread 
        self.count_thread.finished.connect(self.count_thread.deleteLater)

        # begin thread and open progress window
        self.count_thread.start()
        self.progress_window.open()

    
    def check_open_files(self):
        self.count_worker = cutils.CountWorker(basedir.parent / "test")
        if self.count_worker.sweep_dir() != []:
            # display warning dialog
            self.warning_window = OpenFilesWarning()
            self.warning_window.cancel_button.clicked.connect(lambda: self.warning_window.reject())
            self.warning_window.proceed_button.clicked.connect(lambda: self.warning_window.accept())
            self.warning_window.accepted.connect(self.perform_count)
            self.warning_window.exec()

        else:
            self.perform_count()

    def confirm_count(self):
        self.confirm_window = CountConfirmationScreen()
        self.confirm_window.cancel_button.clicked.connect(lambda: self.confirm_window.reject())
        self.confirm_window.confirm_button.clicked.connect(lambda: self.confirm_window.accept())
        self.confirm_window.accepted.connect(self.check_open_files)
        self.confirm_window.exec()

class CountReportScreen(QDialog):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        label = QLabel("Count complete!")

        

        layout.addWidget(label)
        self.setLayout(layout)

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
        self.proceed_button = QPushButton("Proceed Anyway")
        buttons_layout.addWidget(self.cancel_button)
        buttons_layout.addWidget(self.proceed_button)
        
        layout.addWidget(warning_label)
        layout.addLayout(buttons_layout)
        self.setLayout(layout)

class CountConfirmationScreen(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Confirm Count")
        layout = QVBoxLayout()

        settings_display = QGroupBox("Current Count Settings")
        settings_layout = QVBoxLayout()
        files_selected_label = QLabel("Files Selected: 0")
        chars_per_line_label = QLabel("Characters per line: 0")
        line_rate_label = QLabel("Line Rate: $0.00/line")
        settings_layout.addWidget(files_selected_label)
        settings_layout.addWidget(chars_per_line_label)
        settings_layout.addWidget(line_rate_label)
        settings_display.setLayout(settings_layout)

        # File list
        files_list_box = QGroupBox("Selected Files")
        files_list_layout = QVBoxLayout()
        files_list = QListWidget()
        files_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        files_list.addItem("Pretend this is a file")
        # TODO: When file selection implemented, update list with new files
        files_list_layout.addWidget(files_list)
        files_list_box.setLayout(files_list_layout)

        verification_label = QLabel("Press 'Confirm' to begin the line count with the above settings.")
        changes_label = QLabel("Press 'Cancel' to return to the previous screen and make changes.")
        # font?

        buttons_layout = QHBoxLayout()
        self.cancel_button = QPushButton("Cancel")
        self.confirm_button = QPushButton("Confirm")
        buttons_layout.addWidget(self.cancel_button)
        buttons_layout.addWidget(self.confirm_button)

        layout.addWidget(settings_display)
        layout.addWidget(files_list_box)
        layout.addWidget(verification_label)
        layout.addWidget(changes_label)
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
