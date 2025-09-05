import json
import xmltodict
import xml.etree.ElementTree as E
from email.message import EmailMessage
import ssl
import smtplib
import glob
import os.path
import os

#converts xml to json format
#def xml_to_json(input_file,output_file):
#with open(input_file,"r") as f:
#	data = f.read()
#obj = xmltodict.parse(data)
#print(json.dumps(obj))
#json_data = json.dumps(obj,indent=2)
#with open(output_file,"w") as j:
#	j.write(json_data)


#automated conversion xml to json
def xml_to_json(directory,new_dir):
	try:

		for filename in glob.glob(directory + '/*.xml'):
			with open(filename,'r') as f:
        			data = f.read()
			obj = xmltodict.parse(data)
			#print(json.dumps(obj))
			json_data = json.dumps(obj,indent=2)
			output_json = os.path.join(new_dir,os.path.basename(filename).replace('.xml','.json'))
			with open(output_json,'x') as j:
        			j.write(json_data)

		email_sender = '@gmail.com'
		email_password = ''
		email_receiver = '@gmail.com'
		subject = 'xml_to_json process for Friday-02-03 finished '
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
		email_sender = '@gmail.com'
                email_password = ''
                email_receiver = '@gmail.com'
                subject = 'an error has ocurred for Friday-02-03 xml_to_json '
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

xml_to_json('/data/dataset/converted_data/xml_files/Friday-02-03-2018','/data/dataset/converted_data/json_files/Friday-02-03-2018')




#source: https://saturncloud.io/blog/converting-complex-xml-files-to-pandas-dataframecsv-in-python/
