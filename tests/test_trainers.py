import pytest
from configs.constants import BASE_URL, TRAINER_ID


class TestTrainersAPI:
    """Тесты для эндпоинта /trainers"""

    @pytest.mark.positive
    def test_get_trainers_by_city(self, api_session):
        """Получение тренеров по городу"""
        city = "Москва"
        params = {"city": city}
        response = api_session.get(BASE_URL + "/trainers", params=params)

        assert response.status_code == 200
        body = response.json()
        assert "data" in body

        for trainer in body["data"]:
            assert trainer.get("city") == city

    @pytest.mark.positive
    def test_get_trainer_by_id(self, api_session):
        """Получение тренера по ID"""
        params = {"trainer_id": TRAINER_ID}
        response = api_session.get(BASE_URL + "/trainers", params=params)

        assert response.status_code == 200
        body = response.json()
        assert "data" in body
        assert len(body["data"]) > 0

        trainer = body["data"][0]
        assert trainer.get("id") == str(TRAINER_ID)

    @pytest.mark.positive
    def test_get_trainers_by_city_sorted_desc(self, api_session):
        """Получение тренеров по городу с сортировкой по убыванию уровня"""
        city = "Москва"
        params = {"city": city, "sort": "desc_level"}
        response = api_session.get(BASE_URL + "/trainers", params=params)

        assert response.status_code == 200
        body = response.json()
        trainers = body.get("data", [])

        for trainer in trainers:
            assert trainer.get("city") == city

        if len(trainers) >= 2:
            for i in range(len(trainers) - 1):
                level_1 = int(trainers[i].get("level", 0))
                level_2 = int(trainers[i + 1].get("level", 0))
                assert level_1 >= level_2