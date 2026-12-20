
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QApplication,
)


class ResultWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.Tool
            | Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
        )

        self.setWindowTitle("UpdateAI")
        self.resize(380, 180)
        self.setMinimumSize(300, 120)
        self.setMaximumSize(500, 350)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #20232b;
                border: 1px solid #414653;
                border-radius: 12px;
            }

            QWidget {
                color: #e8eaf0;
                font-family: Segoe UI;
                font-size: 10pt;
            }

            QLabel#title {
                font-size: 12pt;
                font-weight: bold;
                color: white;
            }

            QLabel#time {
                color: #9299a8;
                font-size: 9pt;
            }

            QTextEdit {
                background-color: transparent;
                border: none;
                padding: 2px;
                color: #f0f2f7;
                font-size: 10pt;
                selection-background-color: #526ee8;
            }

            QScrollBar:vertical {
                background: transparent;
                width: 5px;
            }

            QScrollBar::handle:vertical {
                background: #596174;
                border-radius: 2px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()

        title = QLabel("UpdateAI")
        title.setObjectName("title")

        self.time_label = QLabel("Ответ")
        self.time_label.setObjectName("time")

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.time_label)

        layout.addLayout(header)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText(
            "Здесь появится краткий ответ..."
        )

        layout.addWidget(self.result_text)

        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.setInterval(15000)
        self.hide_timer.timeout.connect(self.hide)

    def position_window(self):
        """Размещает окно в правом нижнем углу экрана."""

        screen = QApplication.primaryScreen()

        if screen is None:
            return

        area = screen.availableGeometry()

        x = area.right() - self.width() - 15
        y = area.bottom() - self.height() - 15

        self.move(x, y)

    def show_message(self, text: str):
        """Показывает сообщение на 15 секунд."""

        self.result_text.setPlainText(text)
        self.time_label.setText("Только что")

        self.position_window()
        self.show()
        self.raise_()

        self.hide_timer.start()

    def set_result(self, text: str):
        self.show_message(text)

    def set_error(self, message: str):
        self.show_message(f"Ошибка: {message}")

    def set_loading(self, loading: bool):
        if loading:
            self.time_label.setText("Обработка...")
        else:
            self.time_label.setText("Ответ")

    def toggle_visibility(self):
        """Показывает или скрывает окно по Alt + B."""

        if self.isVisible():
            self.hide_timer.stop()
            self.hide()
        else:
            self.position_window()
            self.show()
            self.raise_()
            self.hide_timer.start()

    def hideEvent(self, event):
        self.hide_timer.stop()
        super().hideEvent(event)
