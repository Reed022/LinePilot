from PySide6.QtWidgets import QMainWindow, QStackedWidget
from screens.main_menu import MainMenuScreen
from screens.new_count import NewCountScreen
from screens.settings_menu import SettingsMenuScreen
from screens.history_menu import HistoryMenuScreen
from screens.invoicing_menu import InvoicingMenuScreen
from settings import load_settings

class MainWindow(QMainWindow):
    
    def __init__(self, settings):
        super().__init__()
        self.settings = settings

        self.setWindowTitle("LinePilot 0.1")
        self.resize(800, 600)

        # Stacked Widget
        self.setup_menu_bar()
        self.screen_stack = QStackedWidget()
        self.setCentralWidget(self.screen_stack)

        self.main_menu_screen = MainMenuScreen()
        self.new_count_screen = NewCountScreen(settings)
        self.settings_menu_screen = SettingsMenuScreen(settings)
        self.history_menu_screen = HistoryMenuScreen()
        self.invoicing_menu_screen = InvoicingMenuScreen()
        self.screen_stack.addWidget(self.main_menu_screen)
        self.screen_stack.addWidget(self.new_count_screen)
        self.screen_stack.addWidget(self.settings_menu_screen)
        self.screen_stack.addWidget(self.history_menu_screen)
        self.screen_stack.addWidget(self.invoicing_menu_screen)

        self.screen_stack.setCurrentWidget(self.main_menu_screen)  # Show main menu by default

        # Connect buttons to screen changes
        self.main_menu_screen.new_button.clicked.connect(self.open_new_count_screen)
        
        self.main_menu_screen.history_button.clicked.connect(self.open_history_menu_screen)
        self.main_menu_screen.invoicing_button.clicked.connect(self.open_invoicing_menu_screen)
        self.main_menu_screen.settings_button.clicked.connect(self.open_settings_menu_screen)

        # Connect buttons from other screens back to main menu
        self.new_count_screen.exit_button.clicked.connect(self.open_main_menu_screen) # TODO: Add confirmation dialog before exiting count... may include saving in future
        self.settings_menu_screen.exit_button.clicked.connect(self.open_main_menu_screen) # TODO: SAME^
        self.history_menu_screen.exit_button.clicked.connect(self.open_main_menu_screen) # TODO: SAME^
        self.invoicing_menu_screen.exit_button.clicked.connect(self.open_main_menu_screen) # TODO: SAME^

        # Other signals
        self.new_count_screen.count_completed.connect(self.open_main_menu_screen) # Sent when a count is completed and user clicks "Finish"
        self.settings_menu_screen.settings_saved.connect(self.reload_settings) # Reloads settings when settings saved

    def setup_menu_bar(self):
        
        # Menu Bar
        self.menu_bar = self.menuBar()
        file_menu = self.menu_bar.addMenu("File") 
        edit_menu = self.menu_bar.addMenu("Edit") 
        view_menu = self.menu_bar.addMenu("View") 
        settings_menu = self.menu_bar.addMenu("Settings") 
        help_menu = self.menu_bar.addMenu("Help") 
        self.menu_bar.hide()

    def set_menu_bar_visibility(self, visible):
        self.menu_bar.show() if visible else self.menu_bar.hide()

    def open_main_menu_screen(self):
        self.screen_stack.setCurrentWidget(self.main_menu_screen)
        self.set_menu_bar_visibility(False)

    def open_new_count_screen(self):
        self.new_count_screen.begin_new_count() # Ensures file selections and settings are reset
        self.screen_stack.setCurrentWidget(self.new_count_screen)
        self.set_menu_bar_visibility(True)

    def open_history_menu_screen(self):
        self.screen_stack.setCurrentWidget(self.history_menu_screen)
        self.set_menu_bar_visibility(True)

    def open_settings_menu_screen(self):
        self.screen_stack.setCurrentWidget(self.settings_menu_screen)
        self.set_menu_bar_visibility(True)
        self.settings_menu_screen.reset_settings()

    def open_invoicing_menu_screen(self):
        self.screen_stack.setCurrentWidget(self.invoicing_menu_screen)
        self.set_menu_bar_visibility(True)

    def reload_settings(self):
        self.settings.update_from(load_settings())
        self.new_count_screen.reload_settings(self.settings)