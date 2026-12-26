
import sys

from PySide6.QtWidgets import QApplication

from application.ui.result_window import ResultWindow
from application.capture.screen import ScreenCapture
from application.api.worker import AnalysisWorker
from application.shortcuts.hotkeys import GlobalHotkey


class Egeria:
    """Главный класс приложения Egeria."""

    def __init__(self):
        self.qt_app = QApplication(sys.argv)
        self.qt_app.setApplicationName("Egeria")
        self.qt_app.setQuitOnLastWindowClosed(False)

        self.window = ResultWindow()
        self.screen_capture = ScreenCapture()

        self.worker = None
        self.active_image_path = None

        self.hotkey = GlobalHotkey(self.qt_app)

        self.hotkey.capture_requested.connect(
            self.start_analysis
        )

        self.hotkey.medium_capture_requested.connect(
            lambda: self.start_analysis("INSTRUCTIONS_MEDIUM.md")
        )

        self.hotkey.toggle_requested.connect(
            self.window.toggle_visibility
        )

        self.qt_app.aboutToQuit.connect(
            self.cleanup
        )

    def start_analysis(self, instructions_file="INSTRUCTIONS.md"):
        if self.worker is not None:
            return

        try:
            self.window.set_loading(True)

            self.active_image_path = (
                self.screen_capture.capture()
            )

            self.worker = AnalysisWorker(
                self.active_image_path,
                instructions_file,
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
        QApplication.clipboard().setText(result)
        self.window.show_message(result)

    def on_analysis_error(self, message: str):
        self.window.set_error(message)

    def on_worker_finished(self):
        worker = self.worker
        self.worker = None

        self.cleanup_image()

        if worker is not None:
            worker.deleteLater()

    def cleanup_image(self):
        if self.active_image_path:
            self.screen_capture.delete_capture(
                self.active_image_path
            )

            self.active_image_path = None

    def cleanup(self):
        self.hotkey.unregister()
        self.cleanup_image()

    def run(self):
        try:
            self.hotkey.register()
        except RuntimeError as error:
            self.window.set_error(str(error))

        self.window.hide()

        return self.qt_app.exec()
