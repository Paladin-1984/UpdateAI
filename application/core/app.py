
import sys

from PySide6.QtWidgets import QApplication

from application.ui.result_window import ResultWindow
from application.capture.screen import ScreenCapture
from application.api.worker import AnalysisWorker
from application.shortcuts.hotkeys import GlobalHotkey


class UpdateAI:
    """Главный класс приложения UpdateAI."""

    def __init__(self):
        self.qt_app = QApplication(sys.argv)
        self.qt_app.setApplicationName("UpdateAI")
        self.qt_app.setQuitOnLastWindowClosed(False)

        self.window = ResultWindow()
        self.screen_capture = ScreenCapture()

        self.worker = None
        self.active_image_path = None

        self.hotkey = GlobalHotkey(self.qt_app)

        # Alt + M — захват экрана.
        self.hotkey.capture_requested.connect(
            self.start_analysis
        )

        # Alt + B — показать или скрыть окно.
        self.hotkey.toggle_requested.connect(
            self.window.toggle_visibility
        )

        # Закрытие приложения освобождает ресурсы.
        self.qt_app.aboutToQuit.connect(
            self.cleanup
        )

    def start_analysis(self):
        """Создаёт скриншот и запускает анализ."""

        if self.worker is not None:
            return

        try:
            self.window.set_loading(True)

            self.active_image_path = (
                self.screen_capture.capture()
            )

            self.worker = AnalysisWorker(
                self.active_image_path
            )

            self.worker.finished_successfully.connect(
                self.on_analysis_success
            )

            self.worker.failed.connect(
                self.on_analysis_error
            )

            self.worker.finished.connect(
                self.on_worker_finished
            )

            self.worker.start()

        except Exception as error:
            self.window.set_error(str(error))
            self.cleanup_image()

    def on_analysis_success(self, result: str):
        """Показывает ответ и копирует его."""

        QApplication.clipboard().setText(result)
        self.window.show_message(result)

    def on_analysis_error(self, message: str):
        """Показывает ошибку."""

        self.window.set_error(message)

    def on_worker_finished(self):
        """Освобождает ресурсы после завершения потока."""

        worker = self.worker
        self.worker = None

        self.cleanup_image()

        if worker is not None:
            worker.deleteLater()

    def cleanup_image(self):
        """Удаляет временный скриншот."""

        if self.active_image_path:
            self.screen_capture.delete_capture(
                self.active_image_path
            )

            self.active_image_path = None

    def cleanup(self):
        """Освобождает ресурсы приложения."""

        self.hotkey.unregister()
        self.cleanup_image()

    def run(self):
        """Запускает UpdateAI."""

        try:
            self.hotkey.register()
        except RuntimeError as error:
            self.window.set_error(str(error))

        # Окно изначально скрыто.
        self.window.hide()

        return self.qt_app.exec()
