import pandas as pd


dataset = pd.read_csv("./nn-data.csv")
print(dataset.head())

cols = dataset.columns

i=1
for col in cols:
    print(str(i)+" "+col)
    print(dataset[col].describe())
    #print(dataset[col].value_counts())
    i+=1

print("\n\n")
print(dataset["Res"].value_counts())