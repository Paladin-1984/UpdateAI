
import os
import tempfile
from pathlib import Path

import mss
from PIL import Image


class ScreenCapture:
    """Захват всего рабочего стола в PNG."""

    def capture(self) -> str:
        """
        Создаёт снимок всех мониторов.

        Возвращает путь к временному PNG-файлу.
        """
        temp_file = tempfile.NamedTemporaryFile(
            suffix=".png",
            prefix="updateai_",
            delete=False
        )

        image_path = Path(temp_file.name)
        temp_file.close()

        try:
            with mss.mss() as screen:
                screenshot = screen.grab(screen.monitors[0])
                image = Image.frombytes(
                    "RGB",
                    screenshot.size,
                    screenshot.rgb
                )
                image.save(image_path, format="PNG")

            return str(image_path)

        except Exception:
            if image_path.exists():
                image_path.unlink()
            raise

    @staticmethod
    def delete_capture(image_path: str) -> None:
        """Удаляет временный файл снимка."""
        try:
            path = Path(image_path)
            if path.exists():
                path.unlink()
        except OSError:
            pass
