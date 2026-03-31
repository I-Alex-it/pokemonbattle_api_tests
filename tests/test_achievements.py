import pytest
import pytest_check as check
from deepdiff import DeepDiff
from helpers.pokemon_helpers import get_achievements
from configs.constants import BASE_URL


class TestAchievementsApi:
    """Тесты для эндпоинта /achievements"""

    @pytest.mark.positive
    def test_get_achievements_deepdiff(self, api_session):
        """Проверка ответа GET /achievements"""

        # Получаем данные (внутри есть проверка схемы)
        data = get_achievements(api_session)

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

        # Сравниваем с DeepDiff, исключая поле is_reached
        diff = DeepDiff(
            data,
            expected,
            exclude_regex_paths=r"root\['data']\[\d+\]\['is_reached']"
        )

        assert not diff, f"Найдены различия: {diff}"

    @pytest.mark.negative
    def test_get_achievements_invalid_is_reached(self, api_session):

        params = {"is_reached": "not_a_boolean"}
        response = api_session.get(BASE_URL + "/achievements", params=params)
        assert response.status_code == 422, \
            f"Ожидался статус 422, получен {response.status_code}"
        body = response.json()

        check.is_in("status", body, "В ответе нет поля 'status'")
        check.is_in("message", body, "В ответе нет поля 'message'")

        if "status" in body:
            check.equal(body["status"], "error",
                        f"Ожидалось 'error', получено '{body['status']}'")

        if "message" in body:
            check.is_true(
                isinstance(body["message"], str) and len(body["message"]) > 0,
                f"Сообщение об ошибке должно быть непустой строкой, получено: {body['message']}"
            )

        print(f"\n✅ Негативный тест пройден. Ответ: {body}")