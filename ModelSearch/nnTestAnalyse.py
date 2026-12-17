import os
import re
import config

resultFilesFolder=config.paths['terminalDir']

def getProfit(path):
	#print(filePath)
	profit=""
	with open(path, encoding="utf-16") as fp:
		rowFound=False
		for line in fp:
			if rowFound:
				result = re.search('<b>(.+)</b>', line)
				profit=result.group(1)
				break
			if "Profit Total Net:" in line:
				rowFound=True
	return(profit)


for file in os.listdir(resultFilesFolder):
	if file.endswith(".htm"):
		filePath=os.path.join(resultFilesFolder, file)
		profit=getProfit(filePath)
		print(file+";"+profit)