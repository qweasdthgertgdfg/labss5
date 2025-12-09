import pandas as pd

# train_test_split - функция для разделения данных на тренировочный и тестовый
# наборы, используется для проверки моделей машинного обучения
# Импортируем функцию для разделения данных на обучающую и тестовую выборки
from sklearn.model_selection import train_test_split

# Импортируем библиотеку для построения графиков
import matplotlib.pyplot as plt

# Импортируем метрики для оценки качества модели
from sklearn.metrics import r2_score, mean_absolute_error

# Импортируем функцию для создания пайплайнов
from sklearn.pipeline import make_pipeline

# Импортируем регрессоры: стохастический градиентный спуск и многослойный перцептрон
from sklearn.linear_model import SGDRegressor
from sklearn.neural_network import MLPRegressor

# Импортируем библиотеку XGBoost для градиентного бустинга
import xgboost as xgb

# Импортируем стандартный скейлер для нормализации данных
from sklearn.preprocessing import StandardScaler

# Создаем экземпляр StandardScaler для масштабирования данных
scaler = StandardScaler()

def train_test_split_fnc(data, aim_col, train_size=0.001, test_size=0.41, shuffle=False):

    X, y = data.drop([aim_col], axis=1), data[aim_col]

    X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=train_size, test_size=test_size, shuffle=shuffle)

    return X_train, X_test, y_train, y_test


def split_by_count(data, aim_col, test_count=10):
    if test_count >= len(data):
        raise ValueError("test_count не может быть больше или равен общему количеству данных")

    split_index = len(data) - test_count

    train_data = data.iloc[:split_index]
    test_data = data.iloc[split_index:]

    X_train = train_data.drop(aim_col, axis=1)
    y_train = train_data[aim_col]

    X_test = test_data.drop(aim_col, axis=1)
    y_test = test_data[aim_col]

    print(f"Обучающая выборка: {len(X_train)} записей")
    print(f"Тестовая выборка: {len(X_test)} записей")

    return X_train, X_test, y_train, y_test

"""
# данные:
X = [['shift_1', 'minute', 'hour', 'second']]  # матрица признаков
y = ['value']  # целевая переменная
"""

def count_metrics(y_train, y_pred):

    mae = mean_absolute_error(y_train, y_pred)
    r2 = r2_score(y_train, y_pred)

    print(f"MAE: {mae}, r2: {r2}")

    return mae, r2

df = pd.read_pickle('df_sensorid10_from_influx_shift5.pkl')

aim_col = 'value'
X_train, X_test, y_train, y_test = split_by_count(df, aim_col, test_count=10)



# Создаем пайплайн, который сначала стандартизирует данные, а затем обучает регрессионную модель
reg = make_pipeline(StandardScaler(), SGDRegressor(max_iter=1000))

# Обучаем модель на обучающей выборке (X_train и y_train)
sgd = reg.fit(X_train, y_train)

# Предсказываем значения для тестовой выборки (X_test) с помощью обученной модели
y_regr_pred = sgd.predict(X_test)

# Вызываем функцию для оценки качества модели, передавая истинные значения y_test и предсказанные y_regr_pred
count_metrics(y_test, y_regr_pred)



mlp = make_pipeline(StandardScaler(),
                    MLPRegressor(hidden_layer_sizes=(150, 100, 150), max_iter=100))
mlp.fit(X_train, y_train)
y_reg_mlp_pred = mlp.predict(X_test)
count_metrics(y_test, y_reg_mlp_pred)



xgb_reg = make_pipeline(StandardScaler(), xgb.XGBRFRegressor())
# xgb_reg = xgb.XGBRFRegressor()
xgb_reg.fit(X_train, y_train)
y_xgb_pred = xgb_reg.predict(X_test)
count_metrics(y_test, y_xgb_pred)



# Импортируем необходимые библиотеки
import matplotlib.pyplot as plt

# Строим график результата обучения различных моделей
plt.plot(y_train.index, xgb_reg.predict(X_train), label='xgb_reg_train_result')    # Прогноз модели XGBoost
plt.plot(y_train.index, sgd.predict(X_train), label='sgd_train_result')            # Прогноз модели SGDRegressor
plt.plot(y_train.index, mlp.predict(X_train), label='mlp_train_result')            # Прогноз модели MLP (Multi-Layer Perceptron)
plt.plot(y_train.index, y_train, label='y_train')                                  # Истинные значения y_train

# Добавляем легенду для различения линий на графике
plt.legend()

# Отображаем график
#plt.show()




# Строим график для прогноза различных моделей на тестовой выборке
plt.plot(y_test.index, y_reg_mlp_pred, label='y_reg_mlp_pred')    # Прогноз модели MLP на тестовой выборке
plt.plot(y_test.index, y_xgb_pred, label='y_xgb_pred')            # Прогноз модели XGBoost на тестовой выборке
plt.plot(y_test.index, y_regr_pred, label='y_regr_pred')          # Прогноз модели SGDRegressor на тестовой выборке
plt.plot(y_test.index, y_test, label='y_test')                    # Истинные значения y_test

# Добавляем легенду для различения линий на графике
plt.legend()

# Отображаем график
#plt.show()



def get_metrics(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    return mae, r2

# Словарь для метрик
metrics = {}

# SGD
mae, r2 = get_metrics(y_test, y_regr_pred)
metrics['sgd'] = {'MAE': mae, 'R2': r2}

# MLP
mae, r2 = get_metrics(y_test, y_reg_mlp_pred)
metrics['mlp'] = {'MAE': mae, 'R2': r2}

# XGB
mae, r2 = get_metrics(y_test, y_xgb_pred)
metrics['xgb'] = {'MAE': mae, 'R2': r2}

# Преобразуем в DataFrame
df_metrics = pd.DataFrame(metrics).T.reset_index().rename(columns={'index': 'Model'})
df_metrics = df_metrics.set_index('Model')
print(df_metrics)




df_predictions = pd.DataFrame({
    'sgd': y_regr_pred,
    'mlp': y_reg_mlp_pred,
    'xgb': y_xgb_pred,
    'timestamp': y_test.index  # если y_test индексированный по времени
})

# Сделаем timestamp индексом (по желанию)
# df_predictions.set_index('timestamp', inplace=True)

print(df_predictions.head(15))



# запишем результаты в файлы
df_metrics.to_pickle("df_metrics_sensorid10_shift5.pkl")
df_predictions.to_pickle("df_predictions_sensorid10_shift5.pkl")


