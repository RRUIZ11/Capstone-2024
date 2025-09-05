import pandas as pd
import json
import pprint
import csv
from email.message import EmailMessage
import ssl
import smtplib
import os
import os.path
import glob

def json_to_csv(directory,new_dir):
	try:
		for filename in glob.glob(directory + '/*.json'):
			with open(filename, encoding='utf-8') as f:

				datas = json.loads(f.read())
				df = pd.json_normalize(datas['records'],['Event'])
				df = df.explode('EventData.Data')
				df = pd.concat([df,df['EventData.Data'].apply(pd.Series)],axis=1).drop(columns=['EventData.Data'])
				output_csv = os.path.join(new_dir,os.path.basename(filename).replace('.json','.csv'))
				with open(output_csv,'x') as j:
					df.to_csv(j)


		email_sender = '@gmail.com'
		email_password = ''
		email_receiver = '@gmail.com'
		subject = 'json_to_csv process has been completed'
		body = "The process has finished"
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
		email_sender = '@gmail.com'
		email_password = ''
		email_receiver = '@gmail.com'
		subject = 'an error has ocurred for Friday-02-03 json_to_csv '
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

json_to_csv('/data/dataset/converted_data/json_files/Friday-02-03-2018','/data/dataset/converted_data/csv_files/Friday-02-03-2018')
