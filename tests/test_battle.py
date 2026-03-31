import pytest
from helpers.pokemon_helpers import get_battle


class TestBattleAPI:
    """Тесты для эндпоинта /battle"""

    @pytest.mark.positive
    def test_get_battle_schema(self, api_session):
        """Проверка ответа GET /battle по JSON-схеме"""
        battle_data = get_battle(api_session)

        print(f"\n✅ Получено {len(battle_data['data'])} битв")