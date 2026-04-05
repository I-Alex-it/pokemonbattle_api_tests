import allure
import pytest
from configs.constants import BASE_URL, TRAINER_ID


@allure.suite("Тесты прохождения битвы покемонов")
class TestPokemonBattle:

    @allure.title("E2E-тест битвы покемонов с проверкой состояния")
    def test_run_battle_successfully(self, api_session, prepare_and_clear_battle):
        """Проверяет состояние покемона после битвы (победил/проиграл)"""
        with allure.step("Находим соперника для битвы"):
            ready_for_battle_response = api_session.get(
                BASE_URL + "/pokemons",
                params={"in_pokeball": 1}
            )
            assert ready_for_battle_response.status_code == 200
            body = ready_for_battle_response.json()

            # Ищем покемонов других тренеров, исключая своего покемона
            suitable_pokemons = [
                x for x in body["data"]
                if x["trainer_id"] != TRAINER_ID and x["id"] != prepare_and_clear_battle
            ]
            assert suitable_pokemons, "Не найден соперник для битвы"
            enemy_pokemon_id = suitable_pokemons[0]["id"]
            allure.attach(str(enemy_pokemon_id), name="ID соперника", attachment_type=allure.attachment_type.TEXT)

        with allure.step("Проводим битву"):
            battle_response = api_session.post(
                BASE_URL + "/battle",
                json={
                    "attacking_pokemon": prepare_and_clear_battle,
                    "defending_pokemon": enemy_pokemon_id
                }
            )
            assert battle_response.status_code == 200
            body = battle_response.json()
            assert body["message"] == "Битва проведена"
            allure.attach(str(body), name="Ответ битвы", attachment_type=allure.attachment_type.TEXT)

        with allure.step("Проверяем состояние покемона после битвы"):
            pokemon_info = api_session.get(
                BASE_URL + "/pokemons",
                params={"pokemon_id": prepare_and_clear_battle}
            )
            assert pokemon_info.status_code == 200
            pokemon_data = pokemon_info.json()["data"][0]

            # Проверка состояния в зависимости от результата
            if pokemon_data.get("in_pokeball") == 0:
                assert pokemon_data.get("status") == 0, "Проигравший покемон должен быть в нокауте"
                allure.attach("Покемон проиграл битву", name="Результат", attachment_type=allure.attachment_type.TEXT)
            else:
                allure.attach("Покемон выиграл битву", name="Результат", attachment_type=allure.attachment_type.TEXT)

            allure.attach(
                f"in_pokeball: {pokemon_data.get('in_pokeball')}, status: {pokemon_data.get('status')}",
                name="Состояние покемона",
                attachment_type=allure.attachment_type.TEXT
            )