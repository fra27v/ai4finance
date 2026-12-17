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
        
        preResultStringFR="Profit Total Net:"
        preRateStringFR="Positions gagnantes"
        preFallStringFR="Solde Drawdown Maximal:"
        transactionsListStringFR="<b>Transactions</b>"
        
        filedata = filedata.replace(preResultStringFR, preResultString)
        filedata = filedata.replace(preRateStringFR, preRateString)
        filedata = filedata.replace(preFallStringFR, preFallString)
        filedata = filedata.replace(transactionsListStringFR, transactionsListString)
        

        # Write the file out again
        fileW=open(simulationsDir+'\\'+filename, 'w',encoding='utf16')
        fileW.write(filedata)
        fileW.close()