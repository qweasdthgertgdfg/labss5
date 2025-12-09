from infl.functions import get_sensors_data_by_id, create_datetime_index

df_filtered = get_sensors_data_by_id(10) # сортируем sens_data по id

df = create_datetime_index(df_filtered) # Формирование DatetimeIndex с шагом 1 минута и добавление к колонке
print(df.head(100))
df.to_pickle("df_sensor_id(10).pkl") # сохраняем dataframe отдельным файлом






