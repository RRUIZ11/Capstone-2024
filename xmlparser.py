import json
import xmltodict
import xml.etree.ElementTree as E
from bs4 import BeautifulSoup as b

with open("sample.xml","r") as f:
	data = f.read()
obj = xmltodict.parse(data)
print(json.dumps(obj))
json_data = json.dumps(obj,indent=2)
with open("log.json","w") as j:
	j.write(json_data)

#b_data = b(data,"xml")

#print(b_data)


#source: https://saturncloud.io/blog/converting-complex-xml-files-to-pandas-dataframecsv-in-python/
