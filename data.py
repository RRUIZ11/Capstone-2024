import pandas as pd
import os
import json
import Evtx
from Evtx.Evtx import Evtx
import xml.etree.ElementTree as ET
import xmlparser
import csv
import argparse

fri_02_67_98 = '/data/dataset/original_network_traffic_and_log_data/Friday-02-03-2018/logs/WIN-J6GMIG1DQE5-172.31.67.98.evtx'

#xmlparser.main('/data/dataset/original_network_traffic_and_log_data/Friday-02-03-2018/logs/WIN-J6GMIG1DQE5-172.31.67.98.evtx','test.csv')

def evtx_to_xml(input_evtx,ouput_xml):
	with Evtx(input_evtx) as evtx_file:
		with open(output_xml, 'w') as xml_file:
			xml_file.write('<?xml version="1.0" encoding="UTF-8"?>\n')

			for record in evtx_file.records():
				xml_file.write(record.xml())
				xml_file.write('/n')
			xml_file.write('\n</records>')


#evtx_to_xml('/data/dataset/original_network_traffic_and_log_data/Friday-02-03-2018/logs/WIN-J6GMIG1DQE5-172.31.67.98.evtx','test.xml')



#log_67_98 = Evtx(fri_02_67_98)
#log_67_98.__enter__()
#for record in log_67_98.records():
#	print(record.xml())
#log_67_98.__exit__()


