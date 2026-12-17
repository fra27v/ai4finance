import pandas as pd
import numpy as np
import sys
sys.path.append("..")
import config


def generateMQ5(targetHour,targetMin,orderFunction):
	#input file
	fin = open("MQL_collect_Template.txt", "rt")
	#output file to write the result to
	fout = open("autoCollect.mq5", "wt")
	#for each line in the input file
	for line in fin:
		#read replace the string and write to output file
		newline=line
		newline=newline.replace('##TARGETHOUR##', targetHour)
		newline=newline.replace('##TARGETMIN##', targetMin)
		newline=newline.replace('##ORDERFUNCTION##', orderFunction)
		fout.write(newline)
	#close input and output files
	fin.close()
	fout.close()

if __name__ == '__main__':
	#print(sys.argv[1])
	orderFunction=""
	if(config.simulationParameters['direction']=="BUY"):
		orderFunction="orderBuy"
	elif(config.simulationParameters['direction']=="SELL"):
		orderFunction="orderSell"
	generateMQ5(sys.argv[1],sys.argv[2],orderFunction)

