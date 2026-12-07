import pandas as pd
import numpy as np
import math

df = pd.read_csv("Raw_PetriDish_data.csv", dtype={'final compound concentration uM': np.float64})

bigArray = []
tempArray = [df.iloc[0]['compound'], df.iloc[0]['target(s)'], str(float(df.iloc[0]['final compound concentration uM'])), df.iloc[0]['cell type'],
             df.iloc[0]['time point'], df.iloc[0]['media wt cells'], float(df.iloc[0]['wt lot nb']), math.log10(df.iloc[0]['IC50 [uM]']), float(df.iloc[0]['IC50 [uM]']), str(float(df.iloc[0]['0']))]
i = 0
f = 0
for name, row in df.iterrows():
    if f == 0:
        f = 1
        lastrow = row
        continue
    if lastrow['final compound concentration uM'] < row['final compound concentration uM']:
        tempArray[2]+= f", {str(float(row['final compound concentration uM']))}"
        tempArray[9]+= f", {str(float(row['0']))}"
        i = i + 1
    else:
        i = 0
        bigArray.append(tempArray)
        tempArray = [row['compound'], row['target(s)'],
                     str(float(row['final compound concentration uM'])), row['cell type'],
                     row['time point'], df.iloc[0]['media wt cells'], float(row['wt lot nb']),
                     math.log10(row['IC50 [uM]']), float(row['IC50 [uM]']), str(float(row['0']))]
    lastrow = row
bigArray.append(tempArray)
print(bigArray)
newDataFrame = pd.DataFrame(bigArray)
newDataFrame.to_csv("Processed_PetriDish_data.csv", index=False)