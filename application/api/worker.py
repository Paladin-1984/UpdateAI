
from PySide6.QtCore import QThread, Signal

from application.api.client import DeepSeekClient


class AnalysisWorker(QThread):
    """Выполняет анализ изображения в отдельном потоке."""

    finished_successfully = Signal(str)
    failed = Signal(str)

    def __init__(self, image_path: str):
        super().__init__()

        self.image_path = image_path
        self.client = DeepSeekClient()

    def run(self):
        try:
            result = self.client.analyze_image(
                self.image_path
            )

            self.finished_successfully.emit(result)

        except Exception as error:
            self.failed.emit(str(error))

