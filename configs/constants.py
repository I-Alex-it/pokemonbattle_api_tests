import os

# Константы из кода (не секретные)
BASE_URL = "https://api.pokemonbattle.ru/v2"
TRAINER_ID = 60020

# Токен из .env (секретный)
TOKEN = {"trainer_token": os.getenv("TRAINER_TOKEN")}

# API Лавки (покупки)
LAVKA_BASE_URL = "https://lavka.pokemonbattle.ru"