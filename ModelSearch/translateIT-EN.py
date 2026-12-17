import os
import config

simulationsDir=config.paths['simulationsDir']

for file in os.listdir(simulationsDir):
    if file.endswith(".htm"):
        filename=os.path.join(file)
        # Read in the file
        fileR=open(simulationsDir+'\\'+filename, 'r',encoding='utf16')
        filedata = fileR.read()
        fileR.close()

        # Replace the target string
        preResultString="Total Net Profit:"
        preRateString="Profit Trades"
        preFallString="Equity Drawdown Maximal:"
        transactionsListString="<b>Deals</b>"
        
        preResultStringIT="Profitto Totale Netto:"
        preRateStringIT="Operazioni di Trading in Profitto"
        preFallStringIT="Equità Drawdown Massima:"
        transactionsListStringIT="<b>Affari</b>"
        
        filedata = filedata.replace(preResultStringIT, preResultString)
        filedata = filedata.replace(preRateStringIT, preRateString)
        filedata = filedata.replace(preFallStringIT, preFallString)
        filedata = filedata.replace(transactionsListStringIT, transactionsListString)
        

        # Write the file out again
        fileW=open(simulationsDir+'\\'+filename, 'w',encoding='utf16')
        fileW.write(filedata)
        fileW.close()