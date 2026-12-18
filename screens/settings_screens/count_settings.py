from PySide6.QtWidgets import QWidget, QGridLayout, QLabel, QComboBox, QSpinBox, QDoubleSpinBox
from PySide6.QtCore import Qt
from settings import Settings

# (combo text, count_method, include_spaces)
COUNTING_SCHEMES = [
    ("Characters with spaces",    "chars", True),
    ("Characters without spaces", "chars", False),
    ("Words",                     "words", False),
]

ROUNDING_SCHEMES = [
    ("No rounding",         "none",     "Line count will report to two decimal places."),
    ("Standard rounding",   "standard", "Round to nearest whole number. Down if less than 0.5, Up if 0.5+"),
    ("Round down",          "down",     "Always round down to whole number."),
    ("Round up",            "up",       "Always round up to whole number."),
]

class CountSettingsScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QGridLayout()
        
        # Counting procedure
        procedure_label = QLabel("Count procedure:")
        self.procedure_menu = QComboBox()
        for text, _, _ in COUNTING_SCHEMES:
            self.procedure_menu.addItem(text)
        self.procedure_menu.currentIndexChanged.connect(self._update_unit_label)

        # Set items per line
        self.items_per_line_label = QLabel()
        self.items_per_line_edit = QSpinBox()
        self.items_per_line_edit.setRange(1, 499)
        
        # Line rate
        line_rate_label = QLabel("Line rate:")
        self.line_rate_edit = QDoubleSpinBox()
        self.line_rate_edit.setPrefix("$")
        self.line_rate_edit.setDecimals(2)
        self.line_rate_edit.setSingleStep(0.01)
        self.line_rate_edit.setRange(0.00, 9999.99)

        # Rounding scheme
        self.line_rounding_label = QLabel("Line rounding scheme:")
        self.line_rounding_description = QLabel()
        self.line_rounding_menu = QComboBox()
        for text, _, _ in ROUNDING_SCHEMES:
            self.line_rounding_menu.addItem(text)
        self.line_rounding_menu.currentIndexChanged.connect(self._update_rounding_labels)


        layout.addWidget(procedure_label, 0, 0)
        layout.addWidget(self.procedure_menu, 0, 1)
        layout.addWidget(self.items_per_line_label, 1, 0)
        layout.addWidget(self.items_per_line_edit, 1, 1)
        layout.addWidget(line_rate_label, 2, 0)
        layout.addWidget(self.line_rate_edit, 2, 1)
        layout.addWidget(self.line_rounding_label, 3, 0)
        layout.addWidget(self.line_rounding_menu, 3, 1)
        layout.addWidget(self.line_rounding_description, 4, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter)
        layout.setRowStretch(5, 1)
        self.setLayout(layout)

    def _current_counting_scheme(self):
        _, method, spaces = COUNTING_SCHEMES[self.procedure_menu.currentIndex()]
        return method, spaces

    def _update_unit_label(self):
        method, _ = self._current_counting_scheme()
        unit = "Characters" if method == "chars" else "Words"
        self.items_per_line_label.setText(f"{unit} per line:")

    def _current_rounding_scheme(self):
        _, method, description = ROUNDING_SCHEMES[self.line_rounding_menu.currentIndex()]
        return method, description

    def _update_rounding_labels(self):
        _, description = self._current_rounding_scheme()
        self.line_rounding_description.setText(description)

    def load_from(self, s: Settings):
        c_index = next(
            (i for i, (_, m, sp) in enumerate(COUNTING_SCHEMES)
             if m == s.count_method and sp == s.include_spaces),
             0, # fall back to the first option if the saved values are unrecognized
        )
        self.procedure_menu.setCurrentIndex(c_index)
        self._update_unit_label() # in case index didn't change
        self.items_per_line_edit.setValue(s.items_per_line)
        self.line_rate_edit.setValue(s.line_rate)
        r_index = next(
            (i for i, (_, r, _) in enumerate(ROUNDING_SCHEMES)
             if r == s.line_rounding_scheme),
             0, # fall back to first option if saved values are unrecognized
        )
        self.line_rounding_menu.setCurrentIndex(r_index)
        self._update_rounding_labels() # in case index didn't change


    def apply_to(self, s: Settings):
        s.count_method, s.include_spaces = self._current_counting_scheme()
        s.items_per_line = self.items_per_line_edit.value()
        s.line_rate = self.line_rate_edit.value()
        s.line_rounding_scheme = self._current_rounding_scheme()[0]