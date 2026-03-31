import pytest
import requests
from configs.constants import TOKEN


@pytest.fixture(scope="session")
def api_session():
    """Создаёт сессию с токеном для всех тестов"""
    with requests.Session() as session:
        session.headers.update(TOKEN)
        yield session