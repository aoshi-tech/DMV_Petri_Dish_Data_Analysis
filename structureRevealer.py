import pandas as pd
import pubchempy as pcp
import time
from rdkit import Chem
from rdkit.Chem import AllChem
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error

# 1. Load Data
df = pd.read_csv('someSPrimes.csv')
names = df['name of compound'].tolist()
smiles_dict = {}

print(f"Starting optimized fetch for {len(names)} compounds...")

# 2. Batch Fetching (The "Turbo" Part)
# We process in batches of 10 to keep the API happy but fast
batch_size = 10
for i in range(0, len(names), batch_size):
    batch = names[i:i + batch_size]
    print(f"  -> Processing batch {i // batch_size + 1}: {batch[0]} ...")

    for name in batch:
        try:
            # Short timeout to prevent hanging
            results = pcp.get_compounds(name, 'name')
            if results:
                smiles_dict[name] = results[0].canonical_smiles
            else:
                smiles_dict[name] = None
        except Exception as e:
            print(f"     ! Error on {name}: {e}")
            smiles_dict[name] = None

    # Minimal sleep between batches instead of every drug
    time.sleep(0.5)

df['SMILES'] = df['name of compound'].map(smiles_dict)
df_clean = df.dropna(subset=['SMILES']).copy()
print(f"Finished fetching. Found {len(df_clean)} SMILES strings.")


# 3. Vectorization (Morgan Fingerprints)
def get_fp(smiles):
    mol = Chem.MolFromSmiles(smiles)
    return list(AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)) if mol else [0] * 1024


print("Generating molecular fingerprints...")
X = [get_fp(s) for s in df_clean['SMILES']]
y = df_clean['delta S mean']

# 4. Random Forest Model
print("Training Random Forest...")
rf = RandomForestRegressor(n_estimators=100, random_state=42)
rf.fit(X, y)

# 5. Extract Structural Features
importances = rf.feature_importances_
top_indices = importances.argsort()[-15:][::-1]

results = pd.DataFrame({
    'Structural_Bit_ID': top_indices,
    'Importance_Score': importances[top_indices]
})

print("\n--- TOP STRUCTURAL FEATURES FOR HIGH S' ---")
print(results)

# Save results
df_clean.to_csv('Processed_SMILES_Results.csv', index=False)
results.to_csv('Top_Structural_Features.csv', index=False)