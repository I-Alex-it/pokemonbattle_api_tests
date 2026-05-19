import allure
import pytest
from configs.constants import LAVKA_BASE_URL


@pytest.fixture
def cleanup_premium(api_session):
    """Фикстура для отмены премиума после теста"""
    yield
    # Отменяем премиум после теста
    api_session.post(LAVKA_BASE_URL + "/cancel_premium")

@pytest.mark.api
@allure.suite("Тесты покупки Premium")
class TestPremiumPurchase:

    @allure.title("Happy path: успешная покупка Premium")
    def test_buy_premium_success(self, api_session, cleanup_premium):
        """Успешная покупка премиума (cvv = 125)"""
        with allure.step("Отправляем запрос на покупку премиума"):
            response = api_session.post(
                LAVKA_BASE_URL + "/payments",
                json={
                    "order_type": "premium",
                    "details": {
                        "days": 12,
                        "card_number": "5555555544444442",
                        "card_name": "Test User",
                        "card_actual": "12/28",
                        "card_cvv": "125",
                        "secure_code": "56456"
                    }
                }
            )

        with allure.step("Проверяем статус ответа"):
            assert response.status_code == 200

        with allure.step("Проверяем тело ответа"):
            body = response.json()
            assert body["message"] == "Транзакция успешна"
            assert "days" in body
            assert body["days"] == 12
            allure.attach(str(body), name="Ответ", attachment_type=allure.attachment_type.TEXT)

    @allure.title("Негативный тест: недостаточно средств (cvv = 300)")
    def test_buy_premium_insufficient_funds(self, api_session):
        """Ошибка: недостаточно средств на карте (cvv = 300)"""
        with allure.step("Отправляем запрос на покупку премиума с cvv=300"):
            response = api_session.post(
                LAVKA_BASE_URL + "/payments",
                json={
                    "order_type": "premium",
                    "details": {
                        "days": 12,
                        "card_number": "5555555544444442",
                        "card_name": "Test User",
                        "card_actual": "12/28",
                        "card_cvv": "300",
                        "secure_code": "56456"
                    }
                }
            )

        with allure.step("Проверяем статус ответа (ожидается 400)"):
            assert response.status_code == 400

        with allure.step("Проверяем сообщение об ошибке"):
            body = response.json()
            assert body["status"] == "error"
            allure.attach(str(body), name="Ответ", attachment_type=allure.attachment_type.TEXT)

    @allure.title("Негативный тест: неверный cvv (параметризованный)")
    @pytest.mark.parametrize("cvv", [123, 999, 0])
    def test_buy_premium_invalid_cvv(self, api_session, cvv):
        """Параметризованный тест: разные неверные cvv"""
        with allure.step(f"Отправляем запрос с cvv={cvv}"):
            response = api_session.post(
                LAVKA_BASE_URL + "/payments",
                json={
                    "order_type": "premium",
                    "details": {
                        "days": 12,
                        "card_number": "5555555544444442",
                        "card_name": "Test User",
                        "card_actual": "12/28",
                        "card_cvv": cvv,
                        "secure_code": "56456"
                    }
                }
            )

        with allure.step("Проверяем статус ответа"):
            assert response.status_code == 422

        with allure.step("Проверяем сообщение об ошибке"):
            body = response.json()
            assert body["status"] == "error"
            allure.attach(str(body), name="Ответ", attachment_type=allure.attachment_type.TEXT)