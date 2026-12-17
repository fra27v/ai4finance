import config

import nnEncoding

indicators=nnEncoding.load_indicators()

def _risk_placeholders():
    # defaults
    rm = config.simulationParameters.get('riskModel', {})
    rm_type = (rm.get('type') or 'fixed').lower()

    if rm_type not in ('fixed', 'atr'):
        rm_type = 'fixed'

    # map to integers for the template
    risk_type_num = 0 if rm_type == 'fixed' else 1

    fixed = rm.get('fixed', {}) if isinstance(rm, dict) else {}
    atr   = rm.get('atr',   {}) if isinstance(rm, dict) else {}

    # ensure all fields exist
    ph = {
        '##RISK_TYPE##': str(risk_type_num),
        '##FIXED_TP##': str(fixed.get('tp_points', 350)),
        '##FIXED_SL##': str(fixed.get('sl_points', 300)),
        '##ATR_PERIOD##': str(atr.get('atr_period', 14)),
        # ATR_TF must be a literal MQL enum, so we inject as-is, not quoted
        '##ATR_TF##': atr.get('atr_tf', 'PERIOD_M15'),
        '##ATR_TP_MULT##': str(atr.get('tp_mult', 1.8)),
        '##ATR_SL_MULT##': str(atr.get('sl_mult', 1.2)),
        '##ATR_MIN_POINTS##': str(atr.get('min_atr_points', 80)),
        '##ATR_MAX_POINTS##': str(atr.get('max_atr_points', 400)),
    }
    return ph

def generateMQ5(netId,nbIndicators,sFunctionCases,sPeriodShiftArray,agentNumber,minPerfCode):
	#input file
	templateFilename=config.fileNames['MqlTemplate']
	fin = open(templateFilename, "rt")
	#output file to write the result to
	fout = open("NAS-scalp-NN"+agentNumber+".mq5", "wt")
	algoName=config.expertName
	risk_ph = _risk_placeholders()
	#for each line in the input file
	for line in fin:
		#read replace the string and write to output file
		newline=line
		newline=newline.replace('##NETID##', netId)
		newline=newline.replace('##CASEFUNCTIONS##', sFunctionCases)
		newline=newline.replace('##NBIND##', str(nbIndicators))
		newline=newline.replace('##INDPERIODSHIFT##', sPeriodShiftArray)
		newline=newline.replace('##SYMBOL##', config.simulationParameters['symbol'])
		newline=newline.replace('##PORT##', str(config.socket['testAgentBasePort']))
		newline=newline.replace('##AGENTID##', str(agentNumber))
		newline=newline.replace('##MINPERFORMANCE##', minPerfCode)
		newline=newline.replace('##DIRECTION##', config.simulationParameters['direction'].upper())

		# inject risk model placeholders
		for key, val in risk_ph.items():
			newline = newline.replace(key, val)

		#change the name at the end
		newline=newline.replace('XXXALGNAMEXXX', algoName)
		fout.write(newline)
	#close input and output files
	fin.close()
	fout.close()


##decode
def decodeIndicators(indicatorsCode,indicators):
	selection=nnEncoding.decodeDna(indicatorsCode)
	i=0
	sizeSelection=len(selection)
	result=[]
	while i < sizeSelection :
		result.append(indicators[selection[i]])
		i += 1
	return(result)
	
def buildFunctionCaseRow(indicatorCode,index):
	[indName,tmp] = indicatorCode.split("_")
	[period,shift] = tmp.split("-")
	sIndex=str(index)
	returnStr="			"
	returnStr+="case "+sIndex+": return m_tracer.get"+indName+"(period,shift);\n"
	return(returnStr)

def buildPeriodShiftRow(indicatorCode,index):
	[indName,tmp] = indicatorCode.split("_")
	[period,shift] = tmp.split("-")
	sIndex=str(index)
	tabIndent="		"
	returnStr=tabIndent
	returnStr+="m_indicatorPeriods["+sIndex+"]="+period+";\n"
	returnStr+=tabIndent
	returnStr+="m_indicatorShifts["+sIndex+"]="+shift+";\n"
	return(returnStr)

def createExpert(networkCode,netId,agentNumber):
	agentNumber=str(agentNumber)
	indSelection=decodeIndicators(networkCode,indicators)
	print("\nNetwork:")
	print(indSelection)
	#print("\n")
	nbIndicators=len(indSelection)
	sFunctionCases=""
	sPeriodShiftArray=""
	i=0
	while i<nbIndicators:
		sFunctionCases+=buildFunctionCaseRow(indSelection[i],i)
		sPeriodShiftArray+=buildPeriodShiftRow(indSelection[i],i)
		i+=1

	minPerfCode=""
	with open(config.fileNames['minPerformCode'], 'r') as file:
		minPerfCode = file.read()
			
	generateMQ5(netId,nbIndicators,sFunctionCases,sPeriodShiftArray,agentNumber,minPerfCode)
	


