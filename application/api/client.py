
import base64
import mimetypes
from pathlib import Path

import httpx

from build_config import API_KEY, API_BASE_URL, API_MODEL


class DeepSeekClient:
    """Клиент для анализа скриншотов через DeepSeek."""

    def __init__(self):
        if not API_KEY or API_KEY == "ВСТАВЬ_СВОЙ_DEEPSEEK_API_KEY":
            raise RuntimeError("Не настроен API-ключ DeepSeek.")

        self.api_url = f"{API_BASE_URL.rstrip('/')}/chat/completions"
        self.model = API_MODEL
        self.timeout = 120.0

    @staticmethod
    def encode_image(image_path: str) -> str:
        path = Path(image_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Изображение не найдено: {path}"
            )

        mime_type, _ = mimetypes.guess_type(path.name)

        if not mime_type or not mime_type.startswith("image/"):
            raise ValueError("Неподдерживаемый формат изображения.")

        image_data = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        return f"data:{mime_type};base64,{image_data}"

    def analyze_image(self, image_path: str) -> str:
        image_url = self.encode_image(image_path)

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Ты краткий и точный помощник. "
                        "Анализируй изображения, скриншоты, код и ошибки. "
                        "Отвечай на русском языке. "
                        "Пиши только самое важное, обычно 1–3 предложения. "
                        "Не используй вступления, повторы и лишние пояснения. "
                        "Если на скриншоте задача — сразу дай решение. "
                        "Если показана ошибка — назови причину и способ исправления. "
                        "Если изображён код — укажи главное замечание или исправление. "
                        "Используй более длинный ответ только тогда, "
                        "когда без него невозможно дать полезное решение."
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Кратко проанализируй этот скриншот.",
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

            content = choices[0].get("message", {}).get("content")

            if not isinstance(content, str) or not content.strip():
                raise RuntimeError(
                    "В ответе DeepSeek отсутствует текст."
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
