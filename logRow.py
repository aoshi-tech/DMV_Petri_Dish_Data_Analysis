import pandas as pd
import math as m

df = pd.read_csv("Petri Dish.csv")

def logRow(row):
    retRow = ''
    while(row != ""):
        temp = row[0:row.find(',')]
        if(temp != ' ' and float(temp) != 0):
            retRow += str(m.log(float(temp), 10)) + ','
        else:
            retRow += 'null'
        if(',' in row):
            row = row[row.find(',')+1:]
        else:
            row = ''
    return retRow
twoDee = []
for index, row in df.iterrows():
    row_data = row['responses']
    new_data = logRow(row_data)
    twoDee.append([new_data])
print(twoDee)