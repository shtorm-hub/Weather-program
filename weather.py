import requests
from datetime import datetime
import json
import os
from dotenv import load_dotenv
import sqlite3
from database import create_database

load_dotenv()

API_KEY = os.getenv("TOKEN")

if not API_KEY:

    print("Ошибка: API-ключ не найден")
    exit()

create_database()


def print_history(histories):

    for count, history in enumerate(histories, start = 1):

        print(f"{count}.       {history['city']}")
        print(f"Температура:   {history['temperature']}°C")
        print(f"Описание:      {history['description']}")
        print(f"Время:         {history['datetime']}\n")


def add_history(info):

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()

    cursor.execute('''
        INSERT INTO history (city, temperature, description, datetime)
        VALUES (?, ?, ?, ?)
    ''', (
        info["name"],
        info["main"]["temp"],
        info["weather"][0]["description"],
        datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    ))

    connection.commit()
    connection.close()


def show_history():

    connection = sqlite3.connect("weather.db")
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute('''
        SELECT * FROM history
    ''')

    histories = cursor.fetchall()

    if not histories:
        print("Список запросов нету!")
        connection.close()
        return

    print_history(histories)

    connection.close()


def delete_history():

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()
    try:

        cursor.execute('''
            SELECT id, city FROM history
        ''')

        histories = cursor.fetchall()

        if not histories:
            print("Запросов еще нету!\n")
            return

        for number, history in enumerate(histories, start = 1):

            print(f"{number}.  {history[1]}")

        choiche = int(input("Введите номер записи для удаление: "))

        if not is_valid_index(histories, choiche):
            return

        exactly = input("Вы точно хотите удалить этот город?  (y/n):")

        if is_confirmed(exactly):

            selected = histories[choiche - 1]

            real_id = selected[0]


            cursor.execute('''
                DELETE FROM history WHERE id = ?
            ''', (real_id,))

            connection.commit()
            print(f"Город {selected[1]} был удален!\n")

        else:
            print("Операция отменено!")
            return

    except ValueError:
        print("Нужен номер города!!")

    finally:
        connection.close()


def clear_history():

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()

    cursor.execute('''
        SELECT id, city FROM history
    ''')

    histories = cursor.fetchall()

    if not histories:
        print("Историй еще нету!\n")
        return

    choiche = input("Вы точно хотите очистить историю? (y/n): ")

    if is_confirmed(choiche):
        cursor.execute('''
            DELETE FROM history
        ''')

        connection.commit()
        print("Истороя очисщена!\n")

    else:
        print("Операция отменено!\n")

    connection.close()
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

    name_city = input("Введите избранный город: ").strip()

    if not is_valid_city(name_city):               #this is function
        return

    info = get_weather_result(name_city)
  
    if info is None:
        return

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()
    try:
        cursor.execute('''
            SELECT id FROM favorites WHERE city = ? COLLATE NOCASE
        ''', (info["name"],))

        if cursor.fetchone():
            print("Город уже добавлен в избранные!")
            return

        cursor.execute('''
            INSERT INTO favorites (city)
            VALUES (?)
        ''', (info["name"],))

        connection.commit()
        print("Город добавлен в избранные!")

    except sqlite3.IntegrityError:
        print("Этот город уже добавлен в избранные!")

    finally:
        connection.close()

def show_favorite():

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()

    cursor.execute('''
        SELECT * FROM favorites
    ''')

    favorite_city = cursor.fetchall()

    if not favorite_city:
        print("Избранных городов нет!\n")
        connection.close()
        return

    for number, favorite in enumerate(favorite_city, start = 1):
        print(f"{number}.   {favorite[1]}")

    connection.close()

def delete_favorite():

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()

    cursor.execute('''
        SELECT id, city FROM favorites
    ''')

    cities = cursor.fetchall()

    for number, city in enumerate(cities, start = 1):
        print(f"{number}.  {city[1]}")
    
    try:

        delete_index = int(input("Выберите номер города для удаления: "))

        if not is_valid_index(cities, delete_index):
            return

        exactly = input("Вы точно хотите удалить этот город? (y/n): ").lower()

        if is_confirmed(exactly):

            selected = cities[delete_index - 1]
            real_id = selected[0]

            cursor.execute('''
                DELETE FROM favorites WHERE id = ?
            ''', (real_id,))

            connection.commit()
            print(f"Город {selected[1]} был удален из избранных!\n")

        else:
            print("Операция отменено!")
            return

    except ValueError:
        print("Нужен номер города!")

    finally:
        connection.close()


def get_favorite_weather():

    connection = sqlite3.connect("weather.db")
    cursor = connection.cursor()

    cursor.execute('''
        SELECT id, city FROM favorites
    ''')

    cities = cursor.fetchall()

    if not cities:
        print("Списко избранных городов пуст!")
        connection.close()
        return

    for num, city in enumerate(cities, start = 1):
        print(f"{num}. {city[1]}\n")

    try:
        favorite_city = int(input("Введите номер города для получения прогноза: "))

        if not is_valid_index(cities, favorite_city):
            return

        info = get_weather_result(cities[favorite_city - 1][1])

        if info is None:
            return

        print_weather(info)
        add_history(info)

        last_city = cities[favorite_city - 1][1]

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

    finally:
        connection.close()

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