import os
import re
from datetime import datetime
import config


simulationsDir=config.paths['simulationsDir']

language=config.simulationParameters['mt5Language']
transactionsListString="<b>Deals</b>"
if language==1:
    transactionsListString="<b>Transactions</b>"
if language==2:
    transactionsListString="<b>Affari</b>"

globalYearsMins={}

print("Network,Result,Accuracy,Fall,GainVsRisk,NewPeriodBalance")
for file in os.listdir(simulationsDir):
	if file.endswith(".htm"):
		yearsMins={}
		filename=os.path.join(file)
		nnId=filename.replace(".htm", "")
		#print(nnId)
		
		transactionsListFound=False
		transactionsListPassed=False
		transactionFound=False
		fp = open(simulationsDir+'\\'+filename, 'r',encoding='utf16')
		for line in fp:
			transactionsListFound = transactionsListString in line 
			if transactionsListFound:
				transactionsListPassed=True
				
			if transactionsListPassed:
				resultSearch = re.search('<tr[^>]+><td>([0-9]{4}\\.[0-9]{2}\\.[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2})</td>.+<td>([0-9\\.\\s-]+)</td><td>[^>]*</td></tr>', line)
				if resultSearch:
					dateStr = resultSearch.group(1)
					balanceStr = resultSearch.group(2)
					lineDate = datetime.strptime(dateStr, '%Y.%m.%d %H:%M:%S')
					year=lineDate.year
					balance=float(balanceStr.replace(" ", ""))
					if year in yearsMins:
						currentMin=yearsMins[year]
						if(balance<currentMin):
							yearsMins[year]=balance
					else:
						yearsMins[year]=balance
						
					if year in globalYearsMins:
						currentMin=globalYearsMins[year]
						if(balance<currentMin):
							globalYearsMins[year]=balance
					else:
						globalYearsMins[year]=balance					

		print(nnId+": "+str(yearsMins))
		fp.close()
		
print("\n\n\nGLOBAL MINIMUMS")
print(globalYearsMins)
print("\n\n")

fout = open(config.fileNames['minPerformCode'], "wt", encoding="utf-8")

margin = 0.99  # accept balances x% below previous year's min
for key in globalYearsMins:
	fout.write(f"if(year=={key} && balance<{round(globalYearsMins[key] * margin)})\n")
	fout.write("{\n")
	fout.write("	skipSimulation=true;\n")
	fout.write("	return 0;\n")
	fout.write("}\n")

fout.close()
