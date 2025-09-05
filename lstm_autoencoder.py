import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, RepeatVector, TimeDistributed,Masking
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.optimizers import Adam

def datetime_distance(df,prefix):
    df['datetime'] = pd.to_datetime(df['datetime'])
    group_cols = [col for col in df.columns if col.startswith(prefix)]
    folder_start_times = df.groupby(group_cols)['datetime'].transform('min')
    df['time_since_folders_start'] = (df['datetime'] - folder_start_times).dt.total_seconds()
    df.drop(columns=['datetime'], inplace=True)

X_train = pd.read_csv('/data/X_train.csv')
datetime_distance(X_train,'intru_folder_')
print(X_train.info())


y_train = pd.read_csv('/data/y_train.csv')
y_train['intrusion_status'] = y_train['intrusion_status'].astype('int64')


X_val = pd.read_csv('/data/X_val.csv')
datetime_distance(X_val,'intru_folder_')
print(X_val.info())

y_val = pd.read_csv('/data/y_val.csv')
y_val['intrusion_status'] = y_val['intrusion_status'].astype('int64')

X_test = pd.read_csv('/data/X_test.csv')
datetime_distance(X_test,'intru_folder_')

y_test = pd.read_csv('/data/y_test.csv')
y_test['intrusion_status'] = y_test['intrusion_status'].astype('int64')

X_train_reshaped = X_train.values.reshape((X_train.shape[0], 1, X_train.shape[1]))

print(np.isnan(y_train['intrusion_status']).any())
print(np.isnan(X_train_reshaped).any())
X_train_reshaped = np.nan_to_num(X_train_reshaped, nan=0.0)

X_val_reshaped = X_val.values.reshape((X_val.shape[0], 1, X_val.shape[1]))
X_val_reshaped = np.nan_to_num(X_val_reshaped, nan=0.0)

X_test_reshaped = X_test.values.reshape((X_test.shape[0], 1, X_test.shape[1]))
X_test_reshaped = np.nan_to_num(X_test_reshaped, nan=0.0)


model_autoencoder = Sequential()
#model_autoencoder.add(Masking(mask_value=0.,input_shape=(1,X_train.shape[1])))
model_autoencoder.add(LSTM(128, activation='relu', input_shape=(1,X_train.shape[1]), return_sequences=True))
model_autoencoder.add(LSTM(64, activation='relu', return_sequences=False))
model_autoencoder.add(RepeatVector(X_train_reshaped.shape[1]))
model_autoencoder.add(LSTM(64, activation='relu', return_sequences=True))
model_autoencoder.add(LSTM(128, activation='relu', return_sequences=True))
model_autoencoder.add(TimeDistributed(Dense(X_train.shape[1])))

model_autoencoder.compile(optimizer='adam', loss='mse')
model_autoencoder.summary()

model_autoencoder.fit(X_train_reshaped, X_train_reshaped, epochs=5, batch_size=5, verbose=1)

reconstructed_sequences_autoencoder = model_autoencoder.predict(X_train_reshaped)
