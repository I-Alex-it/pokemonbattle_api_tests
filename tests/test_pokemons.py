import allure
import pytest
from configs.constants import TRAINER_ID
from data.pokemon_data import NEW_POKEMON_NAME
from helpers.pokemon_helpers import (
    knockout_pokemons,
    create_pokemon,
    rename_pokemon,
    get_pokemon_name
)

@pytest.mark.api
@allure.suite("Тесты для эндпоинта /pokemons")
class TestPokemonNameChange:
    """Тесты для изменения имени покемона"""

    @allure.title("Комплексный тест изменения имени покемона")
    @pytest.mark.positive
    def test_change_pokemon_name(self, api_session):
        """Комплексный тест: нокаут → создание → изменение имени → проверка"""

        print("\n🔨 Нокаутируем всех живых покемонов...")
        with allure.step("Нокаутируем всех живых покемонов"):
            knocked_count = knockout_pokemons(api_session, TRAINER_ID)
            print(f"✅ Нокаутировано: {knocked_count}")
            allure.attach(str(knocked_count), name="Количество нокаутированных",
                          attachment_type=allure.attachment_type.TEXT)

        print("🐣 Создаём нового покемона...")
        with allure.step("Создаём нового покемона"):
            pokemon_id = create_pokemon(api_session)
            print(f"✅ ID покемона: {pokemon_id}")
            allure.attach(str(pokemon_id), name="ID созданного покемона", attachment_type=allure.attachment_type.TEXT)

        print(f"✏️ Меняем имя на '{NEW_POKEMON_NAME}'...")
        with allure.step(f"Меняем имя покемона на '{NEW_POKEMON_NAME}'"):
            rename_pokemon(api_session, pokemon_id, NEW_POKEMON_NAME)

        print("🔍 Проверяем изменение имени...")
        with allure.step("Проверяем, что имя изменилось"):
            actual_name = get_pokemon_name(api_session, pokemon_id)
            assert actual_name == NEW_POKEMON_NAME
            print(f"✅ Имя успешно изменено на '{actual_name}'")
            allure.attach(actual_name, name="Новое имя покемона", attachment_type=allure.attachment_type.TEXT)