import pandas as pd
import matplotlib.pyplot as plt

from infl.functions import connect_infl

client, write_api = connect_infl()

query_api = client.query_api()
# Составляем запрос на получение из БД
# значений сенсора с ID = 10, по всем
# имеющимся временным меткам
query = """from(bucket: "Buckets")
 |> range(start: 0 )
 |> filter(fn: (r) => r["_measurement"] == "sensors_data_id10")
  """
tables = query_api.query(query, org="Revashol")
print(tables)
# При помощи цикла запишем возвращаемые строки
# в лист data
data = []
for table in tables:
  for record in table.records:
    # print(record)
    data.append({'time': record.get_time(),
                 'value': record.get_value()})

client.close()
# Преобразуем лист в датафрейм
df = pd.DataFrame(data)
print(df.head(100))

# На основе временных меток сформируем
# временные признаки
df['minute'] = df['time'].dt.minute.astype('int64')
df['hour'] = df['time'].dt.hour.astype('int64')
df['second'] = df['time'].dt.second.astype('int64')
# На основе целевой колонки сформируем
# дополнительный сдвиговый признак
df['shift_5'] = df['value'].shift(5)
df.index = pd.DatetimeIndex(df['time'])
df = df.drop(['time'], axis=1)

df.index.sort_values()
df['value'].plot()
plt.show()

df = df.dropna() # удаляем пустые значения
print(df.head(100))

df.to_pickle("df_sensorid10_from_influx_shift5.pkl")
