
import matplotlib.pyplot as plt
import sqlite3
from datetime import datetime
from AirPollutionAPI import AirPollutionAPI

API_KEY = ""

CITIES = {
    "1": {"name": "London", "lat": 51.5074, "lon": -0.1278},
    "2": {"name": "Warszawa", "lat": 52.2297, "lon": 21.0122},
    "3": {"name": "Kraków", "lat": 50.0647, "lon": 19.9450},
}

def date_to_unix(date_string):
    date = datetime.strptime(date_string, "%d-%m-%Y")
    return int(date.timestamp())


def choose_location():
    print("Оберіть місто:")
    print("1 - Лондон")
    print("2 - Варшава")
    print("3 - Краків")
    print("4 - Ручне введення координат")

    choice = input("Ваш вибір: ")

    if choice in CITIES:
        city = CITIES[choice]
        return city["name"], city["lat"], city["lon"]

    elif choice == "4":
        name = "Custom location"

        while True:
            try:
                lat = float(input("Введіть широту lat: "))
                lon = float(input("Введіть довготу lon: "))

                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    return name, lat, lon
                else:
                    print("Некоректні координати. Широта від -90 до 90, довгота від -180 до 180.")
            except ValueError:
                print("Координати мають бути числами.")

    else:
        print("Невірний вибір. За замовчуванням обрано Варшаву.")
        city = CITIES["2"]
        return city["name"], city["lat"], city["lon"]


def save_to_database(df, city_name, lat, lon):
    connection = sqlite3.connect("air_pollution.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS air_pollution (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            latitude REAL,
            longitude REAL,
            datetime TEXT,
            aqi INTEGER,
            co REAL,
            no REAL,
            no2 REAL,
            o3 REAL,
            so2 REAL,
            pm2_5 REAL,
            pm10 REAL,
            nh3 REAL
        )
    """)

    df_for_db = df.copy()
    df_for_db["city"] = city_name
    df_for_db["latitude"] = lat
    df_for_db["longitude"] = lon
    df_for_db["datetime"] = df_for_db["datetime"].astype(str)

    df_for_db = df_for_db[
        [
            "city",
            "latitude",
            "longitude",
            "datetime",
            "aqi",
            "co",
            "no",
            "no2",
            "o3",
            "so2",
            "pm2_5",
            "pm10",
            "nh3"
        ]
    ]

    df_for_db.to_sql(
        "air_pollution",
        connection,
        if_exists="append",
        index=False
    )

    connection.commit()
    connection.close()

    print("Дані збережено у базу даних air_pollution.db")


def export_to_csv(df):
    df.to_csv("report.csv", index=False, encoding="utf-8-sig")
    print("Файл report.csv успішно створено.")


def plot_data(df):
    columns = ["co", "no", "no2", "o3", "so2", "pm2_5", "pm10", "nh3"]

    plt.figure(figsize=(14, 7))

    for col in columns:
        if col in df.columns:
            plt.plot(df["datetime"], df[col], label=col)

    plt.title("Зміна концентрації забруднювачів повітря")
    plt.xlabel("Дата")
    plt.ylabel("Концентрація")
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def main():
    print("Моніторинг якості атмосферного повітря")

    city_name, lat, lon = choose_location()

    start_date = input("Введіть дату початку у форматі DD-MM-YYYY: ")
    end_date = input("Введіть дату кінця у форматі DD-MM-YYYY: ")

    try:
        start_unix = date_to_unix(start_date)
        end_unix = date_to_unix(end_date)
    except ValueError:
        print("Помилка формату дати. Використовуйте формат DD-MM-YYYY.")
        return

    api = AirPollutionAPI(API_KEY)
    data = api.get_data(lat, lon, start_unix, end_unix)

    if data is None:
        return

    df = api.to_dataframe(data)

    if df.empty:
        print("Дані за обраний період не знайдено.")
        return

    print(f"\nДані для локації: {city_name}")
    print(df.head())

    print("\nОберіть спосіб збереження даних:")
    print("1 - Зберегти у CSV")
    print("2 - Зберегти у базу даних SQLite")
    print("3 - Зберегти у CSV та базу даних")

    save_choice = input("Ваш вибір: ")

    if save_choice == "1":
        export_to_csv(df)
    elif save_choice == "2":
        save_to_database(df, city_name, lat, lon)
    elif save_choice == "3":
        export_to_csv(df)
        save_to_database(df, city_name, lat, lon)
    else:
        print("Невірний вибір. Дані буде збережено у CSV та базу даних.")
        export_to_csv(df)
        save_to_database(df, city_name, lat, lon)

    plot_choice = input("\nПобудувати графік? y/n: ")

    if plot_choice.lower() == "y":
        plot_data(df)


if __name__ == "__main__":
    main()