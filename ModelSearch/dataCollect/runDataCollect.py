import os
import sys
import time

sys.path.append("..")

import config


def create_ini_file(from_date, to_date, output_file):
    """
    Creates MT5 tester INI file with specified date range.
    """
    template = f"""[Tester]
Expert=autoCollect.ex5
Symbol={config.simulationParameters['symbol']}
Period=M1
Optimization=0
Model=0
FromDate={from_date}
ToDate={to_date}
ForwardMode=0
Deposit=100000
Currency=EUR
ProfitInPips=0
Leverage=100
ExecutionMode=0
OptimizationCriterion=0
Visual=0
ShutdownTerminal=1
[TesterInputs]
"""
    with open(output_file, 'w') as f:
        f.write(template)
    print(f"Created INI file: {output_file}")
    print(f"  Date range: {from_date} to {to_date}")

def collectData(loopStartHour,loopEndHour,minutes,destinationMT5File,statsFileLocation,datasetPrefix):
	i=loopStartHour
	while i<=loopEndHour:
		for minute in minutes:
			output_file = f".\\{datasetPrefix}-data{i}_{minute}.csv"
			if os.path.exists(output_file):
				print(f"Skipping {output_file} (already exists).")
				continue
			
			print("Run data collect at "+str(i)+" hour "+str(minute)+" minutes")
			os.system('cmd /c "python generateMQL.py '+str(i)+' '+str(minute))
			copyCmd='cmd /c "copy /Y autoCollect.mq5 '+destinationMT5File+'"'
			print(copyCmd)
			os.system(copyCmd)
			print("Compile")
			os.system('cmd /c "MQL_collect_compile.bat"')
			print("Start simulation")
			os.system('cmd /c "MT5_exec.bat"')
			print("Copy the input")
			os.system(f'cmd /c "copy /Y {statsFileLocation}nn-data.csv {output_file}"')
		i+=1

startHour=4
endBy=21

destinationFile=config.paths['expertsDir']+"\\autoCollect.mq5"

statsFileLocation=config.paths['testerDir']+"\\Agent-127.0.0.1-3000\\MQL5\\Files\\"

minutes=[0,5,10,15,20,25,30,35,40,45,50,55]

print("Collect training data")
create_ini_file(config.dataCollection['trainFromDate'],config.dataCollection['trainToDate'], "MQL_collect.ini")
time.sleep(2) #give time to the file system to write the file
collectData(startHour, endBy, minutes, destinationFile, statsFileLocation, "train")

print("Collect test data")
create_ini_file(config.dataCollection['testFromDate'],config.dataCollection['testToDate'], "MQL_collect.ini")
time.sleep(2) #give time to the file system to write the file
collectData(startHour, endBy, minutes, destinationFile, statsFileLocation, "test")

print("Done")
