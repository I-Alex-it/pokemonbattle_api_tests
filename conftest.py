import pytest
import allure
import requests
from helpers.api_session import ApiSession
from configs.constants import TOKEN
from configs.constants import BASE_URL, TRAINER_ID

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


@pytest.fixture()
def prepare_and_clear_battle(api_session):
    """
    Фикстура для подготовки покемона к битве и очистки после неё.
    Возвращает ID покемона, который участвует в битве.
    """
    with allure.step("Получаем информацию о тренере"):
        response = api_session.get(BASE_URL + "/me")
        assert response.status_code == 200
        body = response.json()["data"][0]

    # Проверяем, есть ли покемоны в покеболе
    pokemon_list = body.get("pokemons_in_pokeballs", [])

    if pokemon_list:
        # Берём первого покемона из покебола
        pokemon_id = pokemon_list[0]["id"]
        allure.attach(str(pokemon_id), name="Покемон из покебола", attachment_type=allure.attachment_type.TEXT)
    else:
        # Если нет покемонов в покеболе, берём живого покемона
        pokemon_list = body.get("pokemons_alive", [])
        if pokemon_list:
            pokemon_id = pokemon_list[0]
            allure.attach(str(pokemon_id), name="Живой покемон", attachment_type=allure.attachment_type.TEXT)
        else:
            # Если нет ни одного покемона — создаём нового
            with allure.step("Создаём нового покемона"):
                response = api_session.post(
                    BASE_URL + "/pokemons",
                    json={
                        "name": "generate",
                        "photo_id": -1
                    }
                )
                assert response.status_code == 201
                pokemon_id = response.json()["id"]
                allure.attach(str(pokemon_id), name="Создан новый покемон", attachment_type=allure.attachment_type.TEXT)

        # Помещаем покемона в покебол
        with allure.step("Помещаем покемона в покебол"):
            response = api_session.post(
                BASE_URL + "/trainers/add_pokeball",
                json={"pokemon_id": pokemon_id}
            )
            assert response.status_code == 200

    # Возвращаем ID покемона для битвы
    yield pokemon_id

    # Очистка: нокаутируем покемона после битвы
    with allure.step("Очистка: нокаутируем покемона"):
        api_session.post(
            BASE_URL + "/pokemons/knockout",
            json={"pokemon_id": pokemon_id}
        )
        assert response.status_code == 200