from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout, QPushButton, QButtonGroup, QMessageBox
from screens.settings_screens.count_settings import CountSettingsScreen
from screens.settings_screens.file_settings import FileSettingsScreen
from settings import Settings, load_settings, save_settings
from dataclasses import replace

class SettingsMenuScreen(QWidget):

    settings_saved = Signal()

    def __init__(self, settings):
        super().__init__()
        self.settings = settings

        layout = QVBoxLayout()

        # Settings menu control buttons
        buttons = QHBoxLayout()
        save_button = QPushButton("Save")
        save_button.clicked.connect(self.save_changes)
        self.exit_button = QPushButton("Exit to Main Menu")
        reset_button = QPushButton("Reset Changes")
        reset_button.setStatusTip("Reset to previously saved settings")
        reset_button.clicked.connect(self.reset_settings)

        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(self.exit_button)
        buttons.addWidget(reset_button)
        buttons.addStretch()

        ### Tabular settings menu
        #
        #       buttons
        #   tabs        screens
        #
        self.settings_screens = QStackedWidget() # settings screens
        settings_layout = QHBoxLayout() # settings tabs + screens
        self.tab_group = QButtonGroup() # group to control button press
        self.tab_group.setExclusive(True)
        settings_tabs = QVBoxLayout()

        # Settings tabs
        count_settings_button = QPushButton("Count Details")
        count_settings_button.setCheckable(True)
        file_mgmt_button = QPushButton("File Management")
        file_mgmt_button.setCheckable(True)

        self.tab_group.addButton(count_settings_button, 0)
        self.tab_group.addButton(file_mgmt_button, 1)
        self.tab_group.idClicked.connect(self.switch_settings_tab)
        settings_tabs.addWidget(count_settings_button)
        settings_tabs.addWidget(file_mgmt_button)
        settings_tabs.addStretch()

        # Full settings panel (tabs + screens)
        settings_layout.addStretch()
        settings_layout.addLayout(settings_tabs)
        settings_layout.addWidget(self.settings_screens)
        settings_layout.addStretch()

        # Configure tabs
        self.count_settings = CountSettingsScreen()
        self.count_settings.load_from(settings)
        self.settings_screens.addWidget(self.count_settings)
        self.file_settings = FileSettingsScreen()
        self.settings_screens.addWidget(self.file_settings)
        self.settings_screens.setCurrentWidget(self.count_settings)
        count_settings_button.setChecked(True)

        # Main screen layout
        layout.addLayout(buttons)
        layout.addLayout(settings_layout)

        self.setLayout(layout)

    def switch_settings_tab(self, index):
        self.settings_screens.setCurrentIndex(index)

        for button in self.tab_group.buttons():
            button.setChecked(self.tab_group.id(button) == index)

    def reset_settings(self):
        self.count_settings.load_from(self.settings)

    def save_changes(self):
        draft = replace(self.settings)
        try:
            self.count_settings.apply_to(draft) # add all future tab's settings too
        except ValueError:
            QMessageBox.warning(self, "Invalid settings", "Please check the values you entered.")
            return
        try:
            save_settings(draft)
        except OSError as e:
            QMessageBox.critical(self, "Couldn't save settings", str(e))
            return
        self.settings.update_from(draft)
        self.settings_saved.emit()