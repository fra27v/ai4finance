import pandas as pd

filename="nn-data.csv"
csv_data = pd.read_csv(filename, header=0)

print("replace column")
fixed_value=1
columns_to_update = [col for col in csv_data.columns if (col.startswith("iBears_") or col.startswith("iBulls_")) ]
csv_data[columns_to_update] = fixed_value

print("save to csv")
csv_data.to_csv("new-"+filename, index=False, sep=',')