import pytest
import allure
import requests
from helpers.api_session import ApiSession
from configs.constants import TOKEN


@pytest.fixture(scope="session")
def api_session():
    """Создаёт API-сессию с логированием в Allure и токеном в заголовках."""
    with allure.step("Создаём API-сессию"):
        # Создаём обычную сессию requests с токеном
        session = requests.Session()
        session.headers.update(TOKEN)  # TOKEN = {"trainer_token": "..."}

        # Оборачиваем в ApiSession
        api = ApiSession(session)
        yield api