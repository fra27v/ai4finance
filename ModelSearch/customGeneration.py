import nnEncoding
import gc
import pandas as pd
import numpy as np

gc.collect()

generationNum="55"

#function used for manual setup
def findIndex(aIndicators,sKey):
    sizeIndiators=aIndicators.size
    i=0
    while i < sizeIndiators :
        if aIndicators[i]==sKey:
            return(i)
        i += 1



indicators=nnEncoding.load_indicators()

nnList=pd.read_csv("customGeneration.csv", header=0,sep=";")
lenList=len(nnList)

i=0
while i<lenList:
    selectedInd=nnList['Indicators'][i]
    shape=nnList['Shape'][i]
    selectedInd = selectedInd.replace(" ", "" )
    selectedInd = selectedInd.replace("'", "" )
    selectedInd = selectedInd.replace("[", "" )
    selectedInd = selectedInd.replace("]", "" )
    aSelectedInd = selectedInd.split(",")
    nbSelectedInd=len(aSelectedInd)
    aSelection=nnEncoding.listToIndicatorsDict(indicators,aSelectedInd)
    hexCode=nnEncoding.encodeDna(indicators,aSelection)
    print(generationNum+"G"+str(i)+","+hexCode+","+shape)
    i+=1

