import requests
from datetime import datetime
import json
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("TOKEN")

if not API_KEY:

    print("Ошибка: API-ключ не найден")
    exit()


def load_json(filename):
    try:
        with open(filename, "r", encoding = "utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_json(filename, data):

    with open(filename, "w", encoding = "utf-8") as file:
        json.dump(data, file, indent = 2, ensure_ascii = False)


def print_history(histories):

    for count, history in enumerate(histories, start = 1):

        print(f"{count}.  {history['city']}")
        print(f"        {history['temperature']}°C")
        print(f"        {history['description']}")
        print(f"        {history['datetime']}\n")


def add_history(info):

    histories = load_json("history.json")

    history = {
        "city": info["name"],
        "temperature": info["main"]["temp"],
        "description": info["weather"][0]["description"],
        "datetime": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    }

    histories.append(history)

    save_json("history.json", histories)


def show_history():

    histories = load_json("history.json")

    if not histories:
        print("История пустая")
        return

    print_history(histories)


def delete_history():

    histories = load_json("history.json")

    if not histories:
        print("История пуста")
        return

    print_history(histories)        #this is function

    try:
        history_index = int(input("Введите номер историй которую хотите удалить: "))

        if not is_valid_index(histories, history_index):
            return

        exactly = input("Вы точно хотите удалить запрос? (y/n): ").lower()

        if is_confirmed(exactly):

            delete = histories.pop(history_index - 1)
            print(f"Запрос {delete['city']} был удален!")
            save_json("history.json", histories)

        else:
            print("Операция отменено!")
            return

    except ValueError:
        print("Нужен номер историй будь по внимательнее!")
        return


def clear_history():

    histories = load_json("history.json")

    if not histories:
        print("ИСтория и так то пусть!!")
        return

    exactly = input("Вы точно хотите очистить историю запросов? (y/n): ").lower()

    if exactly in ["y", "yes", "д", "да"]:

        histories.clear()
        print("История запросов очисщено!")
        save_json("history.json", histories)
        return 

    else:
        print("Операция отменено!")
        return


def get_weather(city):

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={API_KEY}&units=metric&lang=ru"
    )
    try:
        response = requests.get(url, timeout = 10)

    except requests.exceptions.Timeout:
        print("Сервер слишком долго не отвечает!")
        return
    except requests.exceptions.ConnectionError:
        print("Не удалось установить связь с сервером")
        return
    except requests.exceptions.RequestException as error:
        print(f"Ошибка запроса: {error}")
        return
    
    info = response.json()
    return response, info


def print_weather(info):
    sunrise = datetime.fromtimestamp(info["sys"]["sunrise"])
    sunset = datetime.fromtimestamp(info["sys"]["sunset"])

    print("=======================")
    print(f"Страна: {info['sys']['country']}")
    print(f"Погода в {info['name']}!\n")
    print(f"Температура: {info['main']['temp']}°C")
    print(f"Ощущается как: {info['main']['feels_like']}°C")
    print(f"Описание: {info['weather'][0]['description']}")
    print(f"Влажность: {info['main']['humidity']}%")
    print(f"Давления: {info['main']['pressure']}гПа")
    print(f"Ветер: {info['wind']['speed']} м/с")
    print(f"Восход: {sunrise.strftime('%H:%M')}")
    print(f"Закат: {sunset.strftime('%H:%M')}")
    print(f"Текущее дата и время: {datetime.now().strftime('%d/%m/%Y  %H:%M:%S')}")
    print("=======================\n")


def check_response(response, info):

    if response.status_code == 400:

        print("Неправильный запрос\n")
        return False

    if response.status_code == 401:

        print("Ошибка: API-ключ не работает\n")
        return False

    if response.status_code == 404:

        print("Ошибка: Неправильный ввод города/Город не найден\n")
        return False

    if response.status_code == 429:

        print("Ошибка: Слишком частые запросы!!\n")
        return False

    if response.status_code != 200:

        message = info.get("message", "Неизвестная ошибка!\n")
        print(f"Ошибка: {message}")
        return False

    return True


def get_weather_result(city):
    result = get_weather(city)

    if result is None:
        return None

    response, info = result

    if not check_response(response, info):
        return None

    return info


def is_valid_city(city):
    if not city:
        print("Город не может быть пустым!!")
        return False

    return True


def is_valid_index(data, delete_index):

    if delete_index < 1 or delete_index > len(data):
        print("Неправилный выбор попробуйте занова")
        return False

    return True


def is_confirmed(answer):

    if answer in ["y", "yes", "д", "да"]:
        return True

    return False


def one_city():

    city = input("Введите свой город: ").strip()
    
    if not is_valid_city(city):              #this is function
        return

    info = get_weather_result(city)

    if info is None:
        return      

    print_weather(info)
    add_history(info)        #this is function


def many_cities():

    cities = input("Введите города через запятую(','): ").split(",")

    for city in cities:

        city = city.strip()

        if not city:
            continue

        info = get_weather_result(city)
        
        if info is None:
            continue

        print_weather(info)
        print()
        add_history(info)


def add_favorite():

    favorits = load_json("favorite_city.json")

    name_city = input("Введите избранный город: ").strip()

    if not is_valid_city(name_city):               #this is function
        return

    info = get_weather_result(name_city)
  
    if info is None:
        return

    for city in favorits:
        if city["city"].lower() == name_city.lower():
            print("Этот город уже добавлен в избранные")
            return

    favorite = {
        "city": name_city
    }

    favorits.append(favorite)

    save_json("favorite_city.json", favorits)
    print("Город добавлен в избранные!")


def show_favorite():

    favorits = load_json("favorite_city.json")

    if not favorits:
        print("Список избранных городов отсутсвует")
        return

    for count, city in enumerate(favorits, start = 1):

        print(f"{count}.  {city['city']}\n")


def delete_favorite():

    cities = load_json("favorite_city.json")

    if not cities:
        print("Список избранных городов отсутсвует!")
        return
    

    for count, city in enumerate(cities, start = 1):

        print(f"{count}. {city['city']}\n")
    try:
        delete_index = int(input("Выберите номер города для удаления: "))


        if not is_valid_index(cities, delete_index):
            return

        exactly = input("Вы точно хотите удалить этот город? (y/n): ").lower()

        if is_confirmed(exactly):

            del_city = cities.pop(delete_index - 1)
            print(f"Город {del_city['city']} был удалён успешно!")
            save_json("favorite_city.json", cities)

        else:
            print("Операция отменено!")
            return

    except ValueError:
        print("Нужен номер города!")


def get_favorite_weather():

    cities = load_json("favorite_city.json")

    if not cities:
        print("Списко избранных городов пуст!")
        return

    for num, city in enumerate(cities, start = 1):
        print(f"{num}. {city['city']}\n")

    try:
        favorite_city = int(input("Введите номер города для получения прогноза: "))

        if not is_valid_index(cities, favorite_city):
            return

        info = get_weather_result(cities[favorite_city - 1]['city'])

        if info is None:
            return

        print_weather(info)
        add_history(info)

        last_city = cities[favorite_city - 1]["city"]

        while True:

            last_choiche = input("Нажмите Enter-для обновление текущего города: "
                                "(Для выхода напишите всё что угодно): ")

            if not last_choiche:
                info = get_weather_result(last_city)

                if info is None:
                    return

                print_weather(info)
                add_history(info)
                continue 

            else:
                print("Выберите новую операцию в меню!")
                break
        return
        

    except ValueError:
        print("Нужен номер города!")

menu = {
    1: one_city,
    2: many_cities,
    3: add_favorite,
    4: show_favorite,
    5: delete_favorite,
    6: get_favorite_weather,
    7: show_history,
    8: delete_history,
    9: clear_history
}

while True:

    print("1. Получить прогноз для 1-го города")
    print("2. Получить прогноз для нескольких городов")
    print("3. Добавить город в избранные")
    print("4. Показать избранные города")
    print("5. Удалить город из избранных")
    print("6. Получить прогноз погоды для избранных городов")
    print("7. Показать историю запросов")
    print("8. Удалить историю")
    print("9. Очистить историю")
    print("10. Выход")

    try:
        choiche = int(input("Введите номер операций: "))

    except ValueError:
        print("Ошибка! Нужен номер операций")
        continue
    
    if choiche == 10:
        break

    if choiche in menu:
            menu[choiche]()
    
    else:
        print("Такой операций нету")