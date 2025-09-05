from email.message import EmailMessage
import ssl
import smtplib
import os
import boto3
import pandas as pd
import io
from sklearn.impute import SimpleImputer
from boto3.s3.transfer import TransferConfig, S3Transfer



def append_train_test(bucket_name,folders,output_bucket):
    try:
        s3 = boto3.client('s3')
        all_df = []
        for folder in folders:
            pages = s3.list_objects_v2(Bucket=bucket_name, Prefix=folder)
            for file in pages.get('Contents',[]):
                if file['Key'].endswith('/'):
                    continue
                file_name = file['Key'].split('/')[-1]
                obj = s3.get_object(Bucket=bucket_name, Key=file['Key'])
                obj_data = obj['Body'].read()
                df = pd.read_csv(io.BytesIO(obj_data))
                if 'UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.CommitCharge' in df.columns:
                    df.drop(columns='UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.CommitCharge', inplace=True)
                all_df.append(df)

        comb_df = pd.concat(all_df)
        #print(comb_df.columns)

        #print(comb_df['datetime'])
        comb_df['datetime'] = pd.to_datetime(comb_df['datetime'])
        #print(comb_df['datetime'])
        folder_start_times = comb_df.groupby('intru_folder')['datetime'].transform('min')

        comb_df['time_since_folders_start'] = (comb_df['datetime'] - folder_start_times).dt.total_seconds()

        columns_to_hot_encode=['intru_folder']

        #print(comb_df['time_since_folders_start'])
        for column in columns_to_hot_encode:
            dummies = pd.get_dummies(comb_df[column], prefix=column, drop_first=False)
            dummies = dummies.astype(int)
            comb_df = pd.concat([comb_df, dummies], axis=1)

        #print(comb_df.columns)
        print(comb_df.info())
        numeric_columns = comb_df.select_dtypes(include=['int64', 'float64']).columns
        print('numeric column')
        imputer = SimpleImputer(strategy='constant', fill_value='0')
        print('imputer established')
        try:
            comb_df[numeric_columns] = imputer.fit_transform(comb_df[numeric_columns])
        except Exception as e:
            print(f"Error during imputation: {e}")
        print('imputed')
        print(comb_df.info())
        print(comb_df.head())
        relevant_columns = [col for col in comb_df.columns if 'missing' in col]
        comb_df.drop(columns=relevant_columns,axis=1,inplace=True)
        comb_df_sorted = comb_df.sort_values(by=['intru_folder','time_since_folders_start'])

        intrusion_types = comb_df_sorted['intru_folder'].unique()
        print('under sorting by intru_folder')
        train_data, val_data, test_data = [], [], []

        train_ratio = 0.8
        val_ratio = 0.1
        print('just starting the for loop intrusion_type')
        for intrusion_type in intrusion_types:
            print('inside the loop')
            df_type = comb_df_sorted[comb_df_sorted['intru_folder'] == intrusion_type]
            num_records = len(df_type)

            train_size = int(num_records * train_ratio)
            val_size = int(num_records * val_ratio)
            test_size = num_records - train_size - val_size

            train_data.append(df_type.iloc[:train_size])
            val_data.append(df_type.iloc[train_size:train_size + val_size])
            test_data.append(df_type.iloc[train_size + val_size:])
        print('outside the loop')

        train_df = pd.concat(train_data)
        val_df = pd.concat(val_data)
        test_df = pd.concat(test_data)

        train_df.drop(columns=['intru_folder'],axis=1,inplace=True)
        val_df.drop(columns=['intru_folder'],axis=1,inplace=True)
        test_df.drop(columns=['intru_folder'],axis=1,inplace=True)
        print('finished  concat and dropping')
        col_skip = ['time_since_folders_start']

        train_copy = train_df.copy()
        val_copy = val_df.copy()
        test_copy = test_df.copy()

        X_train = train__copy.drop('intrusion_status', axis=1)
		
        y_train = train_df['intrusion_status'].astype('int64')

        X_val = val_copy.drop('intrusion_status', axis=1)
        y_val = val_df['intrusion_status'].astype('int64')

        X_test = test_copy.drop('intrusion_status', axis=1)
        y_test = test_df['intrusion_status'].astype('int64')
        print('finished dropping intrusion_satus')
        try:
            X_train_imputed = pd.DataFrame(imputer.fit_transform(X_train), columns=X_train.columns)
            X_val_imputed = pd.DataFrame(imputer.fit_transform(X_val), columns=X_val.columns)
            X_test_imputed = pd.DataFrame(imputer.fit_transform(X_test), columns=X_test.columns)
        except Exception as e:
            print(f"Error during imputation: {e}")
        print('finsihed imputed train,test,val')
        relevant_columns = [col for col in X_train.columns if 'missing' in col]
        X_train.drop(columns=relevant_columns,axis=1,inplace=True)
        relevant_columns = [col for col in X_val.columns if 'missing' in col]
        X_val.drop(columns=relevant_columns,axis=1,inplace=True)
        relevant_columns = [col for col in X_test.columns if 'missing' in col]
        X_test.drop(columns=relevant_columns,axis=1,inplace=True)
        print('finished dropping mssing')

        for column in X_train.columns:
            if column != col_skip:
                try:
                    X_train[column] = pd.to_numeric(X_train[column], downcast='integer', errors='coerce')
                except ValueError:
                    print(f"Warning: Unable to convert column '{column}' to integer.")

        for column in X_val.columns:
            if column != col_skip:
                try:
                    X_val[column] = pd.to_numeric(X_val[column], downcast='integer', errors='coerce')
                except ValueError:
                    print(f"Warning: Unable to convert column '{column}' to integer.")
        for column in X_test.columns:
            if column != col_skip:
                try:
                    X_test[column] = pd.to_numeric(X_test[column], downcast='integer', errors='coerce')
                except ValueError:
                    print(f"Warning: Unable to convert column '{column}' to integer.")
        float_columns = X_train.select_dtypes(include=['float64']).columns
        print("these are floats",float_columns)

        upload_data_to_s3(save_csv(X_train, 'X_train.csv'),output_bucket)
        upload_data_to_s3(save_csv(X_val, 'X_val.csv'), output_bucket)
        upload_data_to_s3(save_csv(X_test, 'X_test.csv'), output_bucket)
        upload_data_to_s3(save_csv(y_train, 'y_train.csv'), output_bucket)
        upload_data_to_s3(save_csv(y_val, 'y_val.csv'), output_bucket)
        upload_data_to_s3(save_csv(y_test, 'y_test.csv'), output_bucket)

        email_sender = 'essential832@gmail.com'
        email_password = 'dwbrudlejnmoxarx'
        email_receiver = 'essential713@gmail.com'
        subject = 'train, test,split is done '
        body = "The process is done"
        em = EmailMessage()
        em['From'] = email_sender
        em['To'] = email_receiver
        em['Subject'] = subject
        em.set_content(body)

        context = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com',465,context = context) as smtp:
            smtp.login(email_sender,email_password)
            smtp.sendmail(email_sender,email_receiver,em.as_string())

    except Exception as e:
        email_sender = 'essential832@gmail.com'
        email_password = 'dwbrudlejnmoxarx'
        email_receiver = 'essential713@gmail.com'
        subject = 'an error has ocurred for train,test,val '
        body = "The process has been stopped"
        em = EmailMessage()
        em['From'] = email_sender
        em['To'] = email_receiver
        em['Subject'] = subject
        em.set_content(body)
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com',465,context = context) as smtp:
            smtp.login(email_sender,email_password)
            smtp.sendmail(email_sender,email_receiver,em.as_string())




def save_csv(df,file_name):
    file_path = os.path.join('/data',file_name)
    df.to_csv(file_path,index=False)
    return file_path
def upload_data_to_s3(file_path, bucket_name):
    s3_client = boto3.client('s3')

    config = TransferConfig(
        multipart_threshold=8 * 1024,
        max_concurrency=10,
        multipart_chunksize=25 * 1024,
        use_threads=True
    )
    try:
        s3_client.upload_file(file_path,bucket_name,os.path.basename(file_path),Config=config)
        print(f'uploaded {file_path}')
    except Exception as e:
        print('error occured')
bucket = 'csv-evtx-only'
#folder = ['Friday-02-03-2018/']

folder = ['Wednesday-28-02-2018/','Thursday-01-03-2018/','Friday-02-03-2018/']
output = 'train-test'

append_train_test(bucket,folder,output)
