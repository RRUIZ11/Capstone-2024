#!/bin/python3
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from psutil import cpu_percent
from email.message import EmailMessage
import ssl
import smtplib
import os
import boto3
import pandas as pd
import io
from sklearn.impute import SimpleImputer
from boto3.s3.transfer import TransferConfig, S3Transfer

frame_len = 200
y =[]
fig = plt.figure(figsize=(6,2))
def animate(i):

	y.append(cpu_percent())

	if len(y) <= frame_len:
		plt.cla()
		plt.plot(y,'r',label='real-time cpu uses')
	else:
		plt.cla()
		plt.plot(y[-frame_len:], 'r', label = 'real-time cpu uses')
	plt.ylim(0,100)
	plt.xlabel('Time (s)')
	plt.ylabel('CPU uses (%)')
	plt.legend(loc='upper right')
#ani = FuncAnimation(plt.gcf(),animate,interval = 1000)

#plt.show()


def append_train_test(bucket_name,folders,output_bucket):
	#ani = FuncAnimation(plt.gcf(),animate,interval = 1000)
	#plt.tight_layout()
	#plt.show()
	try:
		FuncAnimation(fig,animate,interval = 1000,cache_frame_data=False,frames=None)
		plt.tight_layout()
		plt.show()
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
		comb_df['datetime'] = pd.to_datetime(comb_df['datetime'])
		print(comb_df.columns)
		print(comb_df.info())
		columns_to_hot_encode=['intru_folder']
	
		for column in columns_to_hot_encode:
			dummies = pd.get_dummies(comb_df[column], prefix=column, drop_first=False)
			dummies = dummies.astype(int)
			comb_df = pd.concat([comb_df, dummies], axis=1)

		print(comb_df.columns)


		imputer = SimpleImputer(strategy='constant', fill_value='0')
		comb_df = pd.DataFrame(imputer.fit_transform(comb_df), columns=comb_df.columns)
		relevant_columns = [col for col in comb_df.columns if 'missing' in col]
		comb_df.drop(columns=relevant_columns,axis=1,inplace=True)
		comb_df_sorted = comb_df.sort_values(by='time_since_folders_start')

		intrusion_types = comb_df_sorted['intru_folder'].unique()
		print('under sorting by intru_folder')
		train_data, val_data, test_data = [], [], []

		train_ratio = 0.8
		val_ratio = 0.1
		print('just starting the for loop intrusion_type')
		for intrusion_type in intrusion_types:
			df_type = comb_df_sorted[comb_df_sorted['intru_folder'] == intrusion_type]
			num_records = len(df_type)
			
			train_size = int(num_records * train_ratio)
			val_size = int(num_records * val_ratio)
			test_size = num_records - train_size - val_size

			train_data.append(df_type.iloc[:train_size])
			val_data.append(df_type.iloc[train_size:train_size + val_size])
			test_data.append(df_type.iloc[train_size + val_size:])

		train_df = pd.concat(train_data)
		val_df = pd.concat(val_data)
		test_df = pd.concat(test_data)
	
		train_df.drop(columns=['intru_folder'],axis=1,inplace=True)
		val_df.drop(columns=['intru_folder'],axis=1,inplace=True)
		test_df.drop(columns=['intru_folder'],axis=1,inplace=True)
		
		col_skip = ['datatime']

		X_train = train_df.drop('intrusion_status', axis=1) 
		y_train = train_df['intrusion_status'].astype('int64')
	
		X_val = val_df.drop('intrusion_status', axis=1) 
		y_val = val_df['intrusion_status'].astype('int64')

		X_test = test_df.drop('intrusion_status', axis=1)  
		y_test = test_df['intrusion_status'].astype('int64')

		X_train = pd.DataFrame(imputer.fit_transform(X_train), columns=X_train.columns)
		X_val = pd.DataFrame(imputer.fit_transform(X_val), columns=X_val.columns)
		X_test = pd.DataFrame(imputer.fit_transform(X_test), columns=X_test.columns)

		relevant_columns = [col for col in X_train.columns if 'missing' in col]
		X_train.drop(columns=relevant_columns,axis=1,inplace=True)
		relevant_columns = [col for col in X_val.columns if 'missing' in col]
		X_val.drop(columns=relevant_columns,axis=1,inplace=True)
		relevant_columns = [col for col in X_test.columns if 'missing' in col]
		X_test.drop(columns=relevant_columns,axis=1,inplace=True)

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
