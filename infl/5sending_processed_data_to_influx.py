import pandas as pd
from influxdb_client import InfluxDBClient, Point, WriteOptions  # Импортируем необходимые классы из библиотеки influxdb_client
from influxdb_client.client.exceptions import InfluxDBError
import time
from infl.functions import connect_infl

df_predictions = pd.read_pickle("df_predictions_sensorid10_shift5.pkl")
df_metrics = pd.read_pickle("df_metrics_sensorid10_shift5.pkl")
# Устанавливаем целевую модель для записи
aim_model = 'sgd'

client, write_api = connect_infl()

models = ['sgd', 'xgb', 'mlp']

# Проходим по каждой модели
for aim_model in models:
    print(f"Обрабатываем модель: {aim_model}")

    # Проходим по каждой строке в DataFrame с предсказаниями
    for index, row in df_predictions.iterrows():
        try:
            # Создаем точку данных для записи
            point = (
                Point("sensor_data_id10_shift5_new")  # Название измерения
                .tag('mae', df_metrics['MAE'][f'{aim_model}'])  # Добавляем метку MAE
                .tag('r2', df_metrics['R2'][f'{aim_model}'])  # Добавляем метку R²
                .tag("SensorID", 10)  # Добавляем метку SensorID
                .time(row['timestamp'])  # Устанавливаем время записи
                .field(f'{aim_model}', row[f'{aim_model}'])  # Устанавливаем поле с предсказанным значением
            )
            # Записываем точку в указанную корзину
            write_api.write(bucket='Buckets', record=point)

        except InfluxDBError as e:
            # Если произошла ошибка, выводим её
            print(f"Ошибка для модели {aim_model}: {e}")

    print(f"Модель {aim_model} обработана успешно")

print("Все модели обработаны!")

# Закрываем соединение с клиентом
time.sleep(10)
client.close()