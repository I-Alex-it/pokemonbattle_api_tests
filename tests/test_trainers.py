import allure
import pytest
from configs.constants import BASE_URL, TRAINER_ID


@pytest.mark.api
@allure.suite("Тесты для эндпоинта /trainers")
class TestTrainersAPI:
    """Тесты для эндпоинта /trainers"""

    @allure.title("Получение тренеров по городу")
    @pytest.mark.positive
    def test_get_trainers_by_city(self, api_session):
        """Получение тренеров по городу"""
        city = "Москва"
        params = {"city": city}

        with allure.step(f"Отправляем GET-запрос /trainers с городом {city}"):
            response = api_session.get(BASE_URL + "/trainers", params=params)
        with allure.step("Проверяем код ответа 200"):
            assert response.status_code == 200
        with allure.step("Проверяем, что у всех тренеров город Москва"):
            body = response.json()
            assert "data" in body
            for trainer in body["data"]:
                assert trainer.get("city") == city

    @allure.title("Получение тренера по ID")
    @pytest.mark.positive
    def test_get_trainer_by_id(self, api_session):
        """Получение тренера по ID"""
        params = {"trainer_id": TRAINER_ID}
        with allure.step(f"Отправляем GET-запрос /trainers с TRAINER_ID {TRAINER_ID}"):
            response = api_session.get(BASE_URL + "/trainers", params=params)

        with allure.step("Проверяем код ответа 200"):
            assert response.status_code == 200
        with allure.step("Проверяем, что список в теле и он не пустой"):
            body = response.json()
            assert "data" in body
            assert len(body["data"]) > 0
        with allure.step(f"Проверяем, что ID тренера равен {TRAINER_ID}"):
            trainer = body["data"][0]
            assert trainer.get("id") == str(TRAINER_ID)

    @allure.title("Получение тренеров по городу с сортировкой по убыванию уровня")
    @pytest.mark.positive
    def test_get_trainers_by_city_sorted_desc(self, api_session):
        """Получение тренеров по городу с сортировкой по убыванию уровня"""
        city = "Москва"
        params = {"city": city, "sort": "desc_level"}
        with allure.step(f"Отправляем GET-запрос /trainers с городом {city} и сортировкой desc_level"):
            response = api_session.get(BASE_URL + "/trainers", params=params)

        with allure.step("Проверяем код ответа 200"):
            assert response.status_code == 200
        with allure.step("Проверяем, что у всех тренеров город Москва"):
            body = response.json()
            trainers = body.get("data", [])
            for trainer in trainers:
                assert trainer.get("city").lower() == city.lower()

        with allure.step("Проверяем сортировку по убыванию уровня"):
            if len(trainers) >= 2:
                for i in range(len(trainers) - 1):
                    level_1 = int(trainers[i].get("level", 0))
                    level_2 = int(trainers[i + 1].get("level", 0))
                    assert level_1 >= level_2, \
                        f"Сортировка нарушена: {level_1} < {level_2}"