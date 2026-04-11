import allure
import pytest
import pytest_check as check
from deepdiff import DeepDiff
from helpers.pokemon_helpers import get_achievements
from configs.constants import BASE_URL


@allure.suite("Тесты для эндпоинта /achievements")
class TestAchievementsApi:
    """Тесты для эндпоинта /achievements"""

    @allure.title("Проверка GET /achievements с DeepDiff")
    @pytest.mark.positive
    def test_get_achievements_deepdiff(self, api_session):
        """Проверка ответа GET /achievements с DeepDiff (исключая is_reached)"""

        print("\n🔍 Получаем список достижений...")
        with allure.step("Получаем данные из GET /achievements"):
            data = get_achievements(api_session)
            allure.attach(str(data), name="Ответ API", attachment_type=allure.attachment_type.TEXT)

        # Ожидаемая структура (без is_reached, так как оно может меняться)
        expected = {
            "data": [
                {"slug": "beginning"},
                {"slug": "out_of_battles"},
                {"slug": "self_knockout"},
                {"slug": "max_level"},
                {"slug": "one_vs_seven"},
                {"slug": "five_battles"},
                {"slug": "three_defends"}
            ]
        }

        with allure.step("Сравниваем ответ с ожидаемой структурой (DeepDiff)"):
            diff = DeepDiff(
                data,
                expected,
                exclude_regex_paths=r"root\['data']\[\d+\]\['is_reached']"
            )
            allure.attach(str(diff), name="Различия", attachment_type=allure.attachment_type.TEXT)
            assert not diff, f"Найдены различия: {diff}"

        print("✅ DeepDiff пройден")

    @allure.title("Негативный тест GET /achievements с некорректным is_reached")
    @pytest.mark.negative
    def test_get_achievements_invalid_is_reached(self, api_session):
        """Негативный тест: отправка строки вместо булева значения в is_reached"""

        params = {"is_reached": "not_a_boolean"}

        print(f"\n🔍 Отправляем GET-запрос с параметром is_reached='not_a_boolean'")
        with allure.step("Отправляем GET-запрос с некорректным параметром is_reached"):
            response = api_session.get(BASE_URL + "/achievements", params=params)

        with allure.step("Проверяем код ответа 422"):
            assert response.status_code == 422, \
                f"Ожидался статус 422, получен {response.status_code}"

        body = response.json()
        allure.attach(str(body), name="Ответ API", attachment_type=allure.attachment_type.TEXT)

        with allure.step("Мягко проверяем поле 'status'"):
            check.is_in("status", body, "В ответе нет поля 'status'")
            if "status" in body:
                check.equal(body["status"], "error",
                            f"Ожидалось 'error', получено '{body['status']}'")

        with allure.step("Мягко проверяем поле 'message'"):
            check.is_in("message", body, "В ответе нет поля 'message'")
            if "message" in body:
                check.is_true(
                    isinstance(body["message"], str) and len(body["message"]) > 0,
                    f"Сообщение об ошибке должно быть непустой строкой, получено: {body['message']}"
                )

        print(f"\n✅ Негативный тест пройден. Ответ: {body}")