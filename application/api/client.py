
import base64
import mimetypes
import sys
from pathlib import Path

import httpx

from build_config import API_KEY, API_BASE_URL, API_MODEL


class DeepSeekClient:
    """Клиент для анализа скриншотов через DeepSeek."""

    def __init__(self):
        if not API_KEY or "DEEPSEEK_API_KEY" in API_KEY:
            raise RuntimeError("Не настроен API-ключ DeepSeek.")

        self.api_url = f"{API_BASE_URL.rstrip('/')}/chat/completions"
        self.model = API_MODEL
        self.timeout = 120.0

    @staticmethod
    def load_instructions(filename: str = "INSTRUCTIONS.md") -> str:
        """Загружает выбранный файл системных инструкций."""

        allowed_files = {
            "INSTRUCTIONS.md",
            "INSTRUCTIONS_MEDIUM.md",
        }

        if filename not in allowed_files:
            raise ValueError("Недопустимый файл инструкций.")

        possible_paths = []

        if hasattr(sys, "_MEIPASS"):
            possible_paths.append(
                Path(sys._MEIPASS) / filename
            )

        project_root = Path(__file__).resolve().parents[2]
        possible_paths.append(project_root / filename)

        for path in possible_paths:
            if path.is_file():
                instructions = path.read_text(
                    encoding="utf-8-sig"
                ).strip()

                if instructions:
                    return instructions

                raise RuntimeError(
                    f"Файл {filename} пуст."
                )

        raise FileNotFoundError(
            f"Не найден файл {filename}."
        )

    @staticmethod
    def encode_image(image_path: str) -> str:
        path = Path(image_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Изображение не найдено: {path}"
            )

        mime_type, _ = mimetypes.guess_type(path.name)

        if not mime_type or not mime_type.startswith("image/"):
            raise ValueError(
                "Неподдерживаемый формат изображения."
            )

        image_data = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        return f"data:{mime_type};base64,{image_data}"

    def analyze_image(
        self,
        image_path: str,
        instructions_file: str = "INSTRUCTIONS.md",
    ) -> str:
        """Анализирует изображение с выбранными инструкциями."""

        image_url = self.encode_image(image_path)
        instructions = self.load_instructions(instructions_file)

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": instructions,
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Проанализируй этот скриншот и предоставь ответ согласно системным инструкциям.",
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            },
                        },
                    ],
                },
            ],
            "thinking": {
                "type": "enabled"
            },
            "reasoning_effort": "max",
            "stream": False,
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                )

                response.raise_for_status()
                result = response.json()

            choices = result.get("choices", [])

            if not choices:
                raise RuntimeError(
                    "DeepSeek API вернул пустой ответ."
                )

            message = choices[0].get("message", {})
            content = message.get("content")

            if not isinstance(content, str) or not content.strip():
                raise RuntimeError(
                    "В ответе DeepSeek отсутствует итоговый текст."
                )

            return content.strip()

        except httpx.TimeoutException as error:
            raise RuntimeError(
                "Превышено время ожидания ответа DeepSeek."
            ) from error

        except httpx.HTTPStatusError as error:
            details = error.response.text[:1000]
            raise RuntimeError(
                f"Ошибка DeepSeek API "
                f"({error.response.status_code}): {details}"
            ) from error

        except httpx.RequestError as error:
            raise RuntimeError(
                f"Ошибка соединения с DeepSeek: {error}"
            ) from error
