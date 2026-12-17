"""
Input:
- generation number
- Ranked results of neural network training and test in file: (generation)+rankedTrainingResultSuffix
- MT5 simulationResults csv file
- current generation seed file (generation number+1-1)+"Gseed.csv"
Output:
- population file for next generation: (generation+1)+config.fileNames['populationFileSuffix']
- next generation seed file (generation number+1)+"Gseed.csv"
"""

import naturalSelection
import evolution
import sys

# Main execution
currentGenerationNumber=int(sys.argv[1])
naturalSelection.selection(currentGenerationNumber)
evolution.evolution(currentGenerationNumber)
print("\nExit nextGen.py")