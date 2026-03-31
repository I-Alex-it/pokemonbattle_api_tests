import pytest
from configs.constants import TRAINER_ID
from data.pokemon_data import NEW_POKEMON_NAME
from helpers.pokemon_helpers import (
    knockout_pokemons,
    create_pokemon,
    rename_pokemon,
    get_pokemon_name
)


class TestPokemonNameChange:
    """Тесты для изменения имени покемона"""

    @pytest.mark.positive
    def test_change_pokemon_name(self, api_session):
        """Комплексный тест изменения имени покемона"""
        print("\n🔨 Нокаутируем всех живых покемонов...")
        knocked_count = knockout_pokemons(api_session, TRAINER_ID)
        print(f"✅ Нокаутировано: {knocked_count}")

        print("🐣 Создаём нового покемона...")
        pokemon_id = create_pokemon(api_session)
        print(f"✅ ID покемона: {pokemon_id}")

        print(f"✏️ Меняем имя на '{NEW_POKEMON_NAME}'...")
        rename_pokemon(api_session, pokemon_id, NEW_POKEMON_NAME)

        print("🔍 Проверяем изменение имени...")
        actual_name = get_pokemon_name(api_session, pokemon_id)
        assert actual_name == NEW_POKEMON_NAME

        print(f"✅ Имя успешно изменено на '{actual_name}'")