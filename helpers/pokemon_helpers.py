from configs.constants import BASE_URL
from helpers.file_helpers import load_yaml
from jsonschema import validate


def get_alive_pokemons(api_session, trainer_id):
    """Получает список живых покемонов тренера"""
    params = {"trainer_id": trainer_id, "status": 1}
    response = api_session.get(BASE_URL + "/pokemons", params=params)
    return response.json().get("data", [])


def knockout_pokemons(api_session, trainer_id):
    """Нокаутирует всех живых покемонов тренера"""
    alive_pokemons = get_alive_pokemons(api_session, trainer_id)
    if not alive_pokemons:
        print("Живых покемонов не найдено")
        return 0

    for pokemon in alive_pokemons:
        pokemon_id = pokemon["id"]
        response = api_session.post(
            BASE_URL + "/pokemons/knockout",
            json={"pokemon_id": str(pokemon_id)}
        )
        print(f"Статус: {response.status_code}")
        print(f"Тело ответа: {response.text}")
        assert response.status_code == 200

    pokemons_after = get_alive_pokemons(api_session, trainer_id)
    assert len(pokemons_after) == 0
    return len(alive_pokemons)


def create_pokemon(api_session):
    """Создаёт нового покемона и возвращает его ID"""
    response = api_session.post(
        BASE_URL + "/pokemons",
        json={"name": "generate", "photo_id": -1}
    )
    assert response.status_code == 201
    return response.json()["id"]


def rename_pokemon(api_session, pokemon_id, new_name):
    """Меняет имя покемона"""
    response = api_session.patch(
        BASE_URL + f"/pokemons/{pokemon_id}",
        json={"name": new_name, "photo_id": -1}
    )
    assert response.status_code == 200


def get_pokemon_name(api_session, pokemon_id):
    """Получает имя покемона по ID"""
    response = api_session.get(BASE_URL + f"/pokemons/{pokemon_id}")
    assert response.status_code == 200
    pokemon = response.json()
    assert "name" in pokemon
    return pokemon["name"]

def get_battle(api_session):
    """Получает информацию о битвах"""
    response = api_session.get(BASE_URL + "/battle")
    assert response.status_code == 200
    body = response.json()
    template = load_yaml("get_pokemon_battle.yml")
    validate(body, template)
    return body


def get_achievements(api_session):
    """Получает список достижений и проверяет схему"""
    response = api_session.get(BASE_URL + "/achievements")
    assert response.status_code == 200, f"Ожидался 200, получен {response.status_code}"
    body = response.json()
    template = load_yaml("get_achievements.yml")
    validate(body, template)
    return body