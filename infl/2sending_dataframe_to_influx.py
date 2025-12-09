import pandas as pd
from influxdb_client import InfluxDBClient, Point, WriteOptions
from influxdb_client.client.exceptions import InfluxDBError
import time

df_filtered = pd.read_pickle("df_sensor_id(10).pkl") # читаем раннее сохраненный dataframe

df = df_filtered.drop(columns=['timestamp']) # удаляем колонку timestamp

bucket = "Buckets"
org = "Revashol"
token = "QR9DdcM08B0dc23HzGjwZkFdKw3HWeGfGRXerjxkAlkNmEelAOo3_MGkhFXpPlFIXy1yRLX56zDejMnwD8mTYg=="
url = "http://localhost:8086"

# Создаем клиент для подключения к InfluxDB
client = InfluxDBClient(url=url, token=token, org=org)

# Создаем API для записи данных с заданными параметрами
write_api = client.write_api(write_options=WriteOptions(batch_size=500, flush_interval=1000))

try:
    points = []
    for index, row in df.iterrows():
        point = (
            Point("sensors_data_id10")  # Указываем название измерения
            .tag("tag_key", '0')  # Задаем тег с идентификатором типа сенсора
            .time(index)  # Указываем время события
            .field("sensordata", row['sensordata'])  # Указываем значение сенсора
        )
        points.append(point)



    write_api.write(bucket=bucket, record=points)
    write_api.flush()

except InfluxDBError as e:
    print(e)

finally:
    time.sleep(10)
    client.close()
