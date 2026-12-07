import pandas as pd
import numpy as np
from scipy.optimize import curve_fit


# 1. Define the Hill Equation
def hill_equation(x, top, bottom, ac50, hill_coeff):
    return bottom + (top - bottom) / (1 + (x / ac50) ** hill_coeff)


# 2. Load your data
df = pd.read_csv("Refined_Dish(for 02_06_2026) - Sheet1 (1).csv")


# 3. Create a function to process each row
def process_row(row):
    try:
        # Convert the string lists back into numerical arrays
        x_data = np.array([float(i) for i in str(row['concentrations']).split(',')])
        y_data = np.array([float(i) for i in str(row['responses_as_percent_of_control']).split(',')])

        # Fit the curve (popt = top, bottom, ac50, hill_coeff)
        # We set logical bounds (e.g., top can't be 1000%, AC50 must be positive)
        popt, _ = curve_fit(hill_equation, x_data, y_data,
                            bounds=([0, 0, 0, -np.inf], [200, 200, 15, np.inf]),
                            maxfev=2000)

        top, bottom, ac50, _ = popt
        eff = abs(top - bottom)
        s_prime = np.log10(eff / ac50) if ac50 > 0 else np.nan

        return pd.Series([top, bottom, ac50, s_prime])
    except:
        return pd.Series([np.nan, np.nan, np.nan, np.nan])


# 4. Apply to the empty columns
df[['UPPER', 'LOWER', 'AC50', "S'"]] = df.apply(process_row, axis=1)

# 5. Save the results
df.to_csv("Completed_NF2_Analysis.csv", index=False)