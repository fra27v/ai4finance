import config

def generateIniFile(networkID, agentNumber, fromDate, toDate):
	agentNumber=str(agentNumber)
	iniTemplateFile=config.fileNames['IniTemplateTesterFile']
	fin = open(iniTemplateFile, "rt")
	#output file to write the result to
	fout = open("NAS_MQL_Test"+agentNumber+".ini", "wt", encoding="utf-8")
	#for each line in the input file
	for line in fin:
		#read replace the string and write to output file
		newline=line
		newline=newline.replace('#NETWORKID#', networkID)
		newline=newline.replace('#AGENTID#', agentNumber)
		newline=newline.replace('#SYMBOL#', config.simulationParameters['symbol'])
		newline=newline.replace('#FROMDATE#', fromDate)
		newline=newline.replace('#TODATE#', toDate)
		#print(newline)
		fout.write(newline)
	#close input and output files
	fin.close()
	fout.close()