import json
import time
from http import HTTPStatus

import allure
import requests


class ApiSession:
    """Обёртка над requests.Session с логированием в Allure и обработкой rate limiter."""

    def __init__(self, session: requests.Session = None):
        if session is None:
            session = requests.Session()
        self.session = session

    def _send(self, method: str, url: str, **kwargs):
        """Отправляет запрос с логированием и повтором при rate limiter."""
        timestamp = time.time() + 5  # 5 секунд на попытки

        while time.time() < timestamp:
            response = self.session.request(method=method, url=url, **kwargs)
            self._attach_to_allure(response, **kwargs)

            # Проверка на rate limiter
            if response.status_code == HTTPStatus.BAD_REQUEST:
                try:
                    body = response.json()
                    if body.get("message") == "Лимит запросов превышен":
                        time.sleep(1)
                        continue
                except:
                    pass

            return response

        raise AssertionError("Не удалось прорваться через rate limiter")

    def _attach_to_allure(self, response, **kwargs):
        """Прикрепляет информацию о запросе и ответе к Allure-отчёту."""
        body = kwargs.get('json')
        if body is None:
            body = kwargs.get('data')

        allure.attach(
            body=f"Request:\n"
                 f"URL: {response.request.url}\n"
                 f"Method: {response.request.method}\n"
                 f"Headers: {json.dumps(dict(response.request.headers), indent=4, ensure_ascii=False)}\n"
                 f"Body: {json.dumps(body, indent=4, ensure_ascii=False) if body else 'None'}\n\n"
                 f"Response:\n"
                 f"Status code: {response.status_code}\n"
                 f"Headers: {json.dumps(dict(response.headers), indent=4, ensure_ascii=False)}\n"
                 f"Body: {json.dumps(response.json(), indent=4, ensure_ascii=False)}\n",
            name=f"{response.request.method} {response.request.url}",
            attachment_type=allure.attachment_type.TEXT,
        )

    @allure.step("GET-запрос к {url}")
    def get(self, url: str, params: dict = None, **kwargs):
        """Выполняет GET-запрос с логированием."""
        return self._send("GET", url=url, params=params, **kwargs)

    @allure.step("POST-запрос к {url}")
    def post(self, url: str, json: dict = None, **kwargs):
        """Выполняет POST-запрос с логированием."""
        return self._send("POST", url=url, json=json, **kwargs)

    @allure.step("PATCH-запрос к {url}")
    def patch(self, url: str, json: dict = None, **kwargs):
        """Выполняет PATCH-запрос с логированием."""
        return self._send("PATCH", url=url, json=json, **kwargs)

    @allure.step("DELETE-запрос к {url}")
    def delete(self, url: str, **kwargs):
        """Выполняет DELETE-запрос с логированием."""
        return self._send("DELETE", url=url, **kwargs)