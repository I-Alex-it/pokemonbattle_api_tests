import allure
import pytest
from helpers.pokemon_helpers import get_battle


@allure.suite("Тесты для эндпоинта /battle")
class TestBattleAPI:
    """Тесты для эндпоинта /battle"""

    @allure.title("Проверка GET /battle по JSON-схеме")
    @pytest.mark.positive
    def test_get_battle_schema(self, api_session):
        """Проверка ответа GET /battle по JSON-схеме"""

        print("\n🔍 Получаем список битв...")
        with allure.step("Отправляем GET-запрос /battle"):
            battle_data = get_battle(api_session)
            allure.attach(str(battle_data), name="Ответ API", attachment_type=allure.attachment_type.TEXT)

        with allure.step("Проверяем наличие поля 'data'"):
            assert "data" in battle_data, "В ответе отсутствует поле 'data'"

        with allure.step("Проверяем наличие поля 'pagination'"):
            assert "pagination" in battle_data, "В ответе отсутствует поле 'pagination'"

        with allure.step("Проверяем, что 'data' является списком"):
            assert isinstance(battle_data["data"], list), "Поле 'data' должно быть списком"

        print(f"\n✅ Получено {len(battle_data['data'])} битв")
        allure.attach(str(len(battle_data["data"])), name="Количество битв", attachment_type=allure.attachment_type.TEXT)