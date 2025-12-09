import pandas as pd
import psycopg2
import numpy as np
import time
from influxdb_client import InfluxDBClient, Point, WriteOptions  # Импортируем необходимые классы из библиотеки influxdb_client
from influxdb_client.client.exceptions import InfluxDBError

def connect(database='edu-pgsql-db'):
  try:
    conn = psycopg2.connect(
        database=database,  # Имя базы данных
        host='ep-withered-leaf-a2t7yple.eu-central-1.aws.neon.tech',  # Адрес сервера базы данных
        user='student',  # Имя пользователя базы данных
        password='strong_student_password'  # Пароль пользователя
    )
    print("Database connected successfully")  # Сообщение об успешном подключении
    return conn  # Возвращает объект соединения
  except (Exception, psycopg2.DatabaseError) as error:
    # Обработка ошибок подключения
    print("Database not connected successfully")  # Сообщение о неудачном подключении
    print(error)  # Вывод сообщения об ошибке
    return error  # Возвращает объект ошибки

def get_sensors_data():
  try:
    # Устанавливаем соединение с базой данных
    conn = connect()
    cur = conn.cursor()

    # Получаем названия колонок таблицы sensors_data
    cur.execute("""
    SELECT
        column_name
    FROM
        information_schema.columns
    WHERE
        table_name = 'sensors_data';
    """)

    rows = cur.fetchall()
    columns = list(map(lambda x: x[0], rows))
    print("Названия колонок:", columns)

    # Получаем данные из таблицы sensors_data
    cur.execute(f'SELECT {", ".join(columns)} from sensors_data LIMIT 5')

    rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=columns)

    # Печатаем первые 5 строк DataFrame
    print("\nПервые 5 строк данных:")
    print(df.head(5))

    print("Данные успешно получены")

    # Закрываем соединение с базой данных
    conn.close()

    return df

  except (Exception, psycopg2.DatabaseError) as error:
    print(f"Ошибка: {error}")
    return None

#Формирование DatetimeIndex с шагом 1 секунда и добавление к колонке
def create_datetime_index(dataframe, start_time='2025-11-11 00:01:00'):
    df_copy = dataframe.copy()

    time_index = pd.date_range(start=start_time, periods=len(df_copy), freq='T')

    df_copy.index = time_index
    df_copy.index.name = 'timestamp'

    return df_copy

def connect_infl():
    bucket = "Buckets"
    org = "Revashol"
    token = "QR9DdcM08B0dc23HzGjwZkFdKw3HWeGfGRXerjxkAlkNmEelAOo3_MGkhFXpPlFIXy1yRLX56zDejMnwD8mTYg=="
    url = "http://localhost:8086"

    # Создаем клиент для подключения к InfluxDB
    client = InfluxDBClient(url=url, token=token, org=org)

    # Создаем API для записи данных с заданными параметрами
    write_api = client.write_api(write_options=WriteOptions(batch_size=500, flush_interval=1000))

    return client, write_api


def get_sensors_data_by_id(sensor_ids):
    conn = None
    try:
        conn = connect()
        if conn is None:
            return None

        cur = conn.cursor()

        cur.execute("SET statement_timeout = 30000")  # 30 секунд

        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'sensors_data'
            ORDER BY ordinal_position;
        """)
        rows = cur.fetchall()
        columns = [x[0] for x in rows]

        print("Названия колонок:", columns)

        placeholders = ','.join(['%s' for _ in sensor_ids])

        # Безопасный параметризованный запрос
        query = f'SELECT {", ".join(columns)} FROM sensors_data WHERE sensorid IN ({placeholders})'
        print(f"Выполняется запрос для {len(sensor_ids)} сенсоров")

        cur.execute(query, sensor_ids)
        rows = cur.fetchall()

        df = pd.DataFrame(rows, columns=columns)
        print(f"Получено {len(df)} строк для sensor_ids {sensor_ids}")

        conn.close()
        return df

    except Exception as e:
        print(f"Ошибка при выполнении запроса: {e}")
        if conn:
            conn.close()
        return None