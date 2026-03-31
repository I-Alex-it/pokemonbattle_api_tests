# Pokemon Battle API Tests

Автоматизированные тесты для API Pokemon Battle (https://api.pokemonbattle.ru/v2)

## Структура проекта
```
pokemonbattle_api_tests/
├── .env # Секреты (токен) — НЕ в Git
├── .gitignore # Игнорируемые файлы
├── README.md # Описание проекта
├── requirements.txt # Зависимости
├── pytest.ini # Настройки pytest
├── conftest.py # Общие фикстуры (api_session)
│
├── configs/ # Настройки соединений
│ └── constants.py # BASE_URL, TRAINER_ID
│
├── data/ # Данные для подготовки тестов
│ └── pokemon_data.py # Данные для создания и переименования покемонов
│
├── helpers/ # Вспомогательные функции
│ └── pokemon_helpers.py # Функции для работы с API покемонов
│
└── tests/ # Тесты
├── test_trainers.py # Тесты для эндпоинта /trainers
└── test_pokemons.py # Тесты для эндпоинта /pokemons
```

## Зачем так сделано?

- **Безопасность**: токен хранится в `.env` и не попадает в Git
- **Разделение ответственности**: настройки, helpers и тесты в разных папках
- **Повторное использование**: вспомогательные функции вынесены в `helpers/`
