import glob
from pathlib import Path
import os.path
import os
import Evtx
from Evtx.Evtx import Evtx
import xml.etree.ElementTree as ET
from email.message import EmailMessage
import ssl
import smtplib
import argparse


#original script for inputting evtx and outputting a xml file
#def evtx_to_xml(input_evtx,output_xml):
#	with Evtx(input_evtx) as evtx_file:
#		with open(output_xml, 'w') as xml_file:
#			xml_file.write('<?xml version="1.0" encoding="UTF-8"?>\n')
#			xml_file.write('\n<records>')
#
#			for record in evtx_file.records():
#				xml_file.write(record.xml())
#			xml_file.write('\n</records>')

#input_evtx = '/data/dataset/original_network_traffic_and_log_data/Friday-02-03-2018/logs/WIN-J6GMIG1DQE5-172.31.67.98.evtx'
#output_xml = 'test.xml'

#evtx_to_xml('/data/dataset/original_network_traffic_and_log_data/Friday-02-03-2018/logs/WIN-J6GMIG1DQE5-172.31.67.98.evtx','test.xml')



#automating script
def evtx_to_xml(directory,new_dir):
	for filename in glob.glob(directory + '/*.evtx'):
		#print("Processing: " + filename)
		with Evtx(filename) as evtx_file:
			output_xml = os.path.join(new_dir, os.path.basename(filename).replace('.evtx','.xml'))
			with open(output_xml, 'x') as xml_file:
                        	xml_file.write('<?xml version="1.0" encoding="UTF-8"?>\n')
                        	xml_file.write('\n<records>')

                        	for record in evtx_file.records():
                                	xml_file.write(record.xml())
                        	xml_file.write('\n</records>')


	email_sender = '@gmail.com'
	#email_password = os.environ.get('EMAIL_PASS')
	email_password = ''
	email_receiver = '@gmail.com'
	subject = 'EVTX_to_XML process is finished '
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
#evtx_to_xml('/data/dataset/original_network_traffic_and_log_data/Friday-23-02-2018/logs','/data/dataset/converted_data/xml_files/Friday-23-02-2018')
#evtx_to_xml('/dataset/original_network_traffic_and_log_data/Thursday-01-03-2018/logs','/dataset/converted_data/xml_files/Thursday-01-03-2018')

#automating script to start a certain index
def evtx_to_xml_index(directory,new_dir,ind):
	try:

		files = os.listdir(directory)
		while ind < (len(files)):
			filename = os.path.join(directory,files[ind])
			if filename.endswith('.evtx'):
				#print("Processing: "+filename)
				with Evtx(filename) as evtx_file:
					output_xml = os.path.join(new_dir, os.path.basename(filename).replace('.evtx','.xml'))
					with open(output_xml, 'x') as xml_file:
						xml_file.write('<?xml version="1.0" encoding="UTF-8"?>\n')
						xml_file.write('\n<records>')
						for record in evtx_file.records():
							xml_file.write(record.xml())
						xml_file.write('\n</records>')
			ind += 1

		email_sender = '@gmail.com'
		email_password = os.environ.get('EMAIL_PASS')
		email_receiver = '@gmail.com'

		subject = 'EVTX_to_XML process is finished '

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
		subject = 'An error in EVTX_to_XML has occured '
		body = "The process has been killed"
		em = EmailMessage()
		em['From'] = email_sender
		em['To'] = email_receiver
		em['Subject'] = subject
		em.set_content(body)
		context = ssl.create_default_context()
		with smtplib.SMTP_SSL('smtp.gmail.com',465,context = context) as smtp:
			smtp.login(email_sender,email_password)
			smtp.sendmail(email_sender,email_receiver,em.as_string())

evtx_to_xml_index('/data/dataset/original_network_traffic_and_log_data/Friday-23-02-2018/logs','/data/dataset/converted_data/xml_files/Friday-23-02-2018',105)


#This just prints the information in the evtx file

#log_67_98 = Evtx('/data/dataset/original_network_traffic_and_log_data/Friday-02-03-2018/logs/EC2AMAZ-O4EL3NG-172.31.64.100.evtx')
#log_67_98.__enter__()
#for record in log_67_98.records():
#	print(record.xml())
#log_67_98.__exit__()


