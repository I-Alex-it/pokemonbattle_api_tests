import requests
import pytest


BASE_URL = "https://api.pokemonbattle.ru/v2"
TOKEN = {"trainer_token": "d0009277fb1d00e7a358a99c1cb306e3"}

@pytest.fixture(scope="session")
def api_session():
    with requests.Session() as pokemon_session:
        pokemon_session.headers.update(TOKEN)
        yield pokemon_session

class TestTrainersAPI:

    def test_get_trainers_by_city(self, api_session):
        city = "Москва"
        params = {"city": city}
        response = api_session.get(
            BASE_URL + "/trainers",
            params=params
        )
        assert response.status_code == 200
        body = response.json()
        assert "data" in body, "В ответе нет поля 'data'"
        for trainer in body["data"]:
            assert trainer.get("city") == city, \
                f"Ожидался город {city}, получен {trainer.get('city')}"

    def test_get_trainer_by_id(self, api_session):
        trainer_id = 60020
        params={"trainer_id": trainer_id}
        response = api_session.get(
            BASE_URL + "/trainers",
            params=params
        )
        assert response.status_code == 200
        body = response.json()
        assert "data" in body, "В ответе нет поля 'data'"
        assert len(body["data"]) > 0, f"Тренер с ID {trainer_id} не найден"

        trainer = body["data"][0]
        assert trainer.get("id") == str(trainer_id), \
            f"Ожидался ID {trainer_id}, получен {trainer.get('id')}"

    def test_get_trainers_by_city_sorted_desc(self, api_session):
        city = "Москва"
        params = {
            "city": city,
            "sort": "desc_level"
        }

        response = api_session.get(
            BASE_URL + "/trainers",
            params=params
        )
        assert response.status_code == 200
        body = response.json()
        trainers = body.get("data", [])

        for trainer in trainers:
            assert trainer.get("city") == city, \
                f"Ожидался город {city}, получен {trainer.get('city')}"

        if len(trainers) >= 2:
            for i in range(len(trainers) - 1):
                level_1 = int(trainers[i].get("level", 0))
                level_2 = int(trainers[i + 1].get("level", 0))

                if level_1 < level_2:
                    assert False, f"Сортировка нарушена: {level_1} < {level_2}"


def get_alive_pokemons(api_session, trainer_id):
    params = {"trainer_id": trainer_id,
              "status": 1}

    response = api_session.get(
        BASE_URL + "/pokemons",
        params=params
    )
    return response.json().get("data", [])

def knockout_pokemons(api_session, trainer_id):
    alive_pokemons = get_alive_pokemons(api_session, trainer_id)
    if not alive_pokemons:
        print("Живых покемонов не найдено")
        return 0

    for pokemon in alive_pokemons:
        pokemon_id = pokemon["id"]
        response = api_session.post(
            BASE_URL + f"/pokemons/knockout",
            json={"pokemon_id": str(pokemon_id)}
        )
        assert response.status_code == 200

    pokemons_after = get_alive_pokemons(api_session, trainer_id)
    assert len(pokemons_after) == 0

    return len(alive_pokemons)

def create_pokemon(api_session):
    response = api_session.post(
        BASE_URL + "/pokemons",
        json={
            "name": "generate",
            "photo_id": -1
        }
    )
    assert response.status_code == 201, "Не удалось создать покемона"
    return response.json()["id"]

def rename_pokemon(api_session, pokemon_id, new_name):
    response = api_session.patch(
        BASE_URL + f"/pokemons/{pokemon_id}",
        json={
            "name": new_name,
            "photo_id": -1
        }
    )
    assert response.status_code == 200
    return response.json()

def get_pokemon_by_id(api_session, pokemon_id):
    response = api_session.get(
        BASE_URL + f"/pokemons/{pokemon_id}"
    )
    assert response.status_code == 200, f"Не удалось получить покемона {pokemon_id}"

    pokemon_name = response.json()
    assert "name" in pokemon_name, "В ответе нет поля 'name'"

    return pokemon_name["name"]

class TestPokemonNameChange:

    def test_change_pokemon_name(self, api_session):
        trainer_id = 60020

        print("\n🔨 Нокаутируем всех живых покемонов...")
        knocked_count = knockout_pokemons(api_session, trainer_id)
        print(f"✅ Нокаутировано: {knocked_count}")

        print("🐣 Создаём нового покемона...")
        pokemon_id = create_pokemon(api_session)
        print(f"✅ ID покемона: {pokemon_id}")

        new_name = "namer"
        print(f"✏️ Меняем имя на '{new_name}'...")
        rename_pokemon(api_session, pokemon_id, new_name)

        print("🔍 Проверяем изменение имени...")
        actual_name = get_pokemon_by_id(api_session, pokemon_id)
        assert  actual_name == new_name, \
            f"Ожидалось '{new_name}', получено '{actual_name}'"

        print(f"✅ Имя успешно изменено на '{actual_name}'")