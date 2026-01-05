import pandas as pd
import os

# Création du dossier input si nécessaire
if not os.path.exists('input'):
    os.makedirs('input')

# Données RH
data = {
    'Employe': ['Alice', 'Bob', 'Charlie', 'Alice', 'David'],
    'Salaire_Mensuel': [3000, 2500, 4000, 3200, 2800],
    'Mois_Travaillés': [12, 12, 6, 2, 12] 
    # Alice a eu une augmentation ou un bonus sur 2 mois sup, d'où la 2e ligne
}

df = pd.DataFrame(data)
df.to_csv('input/rh_data.csv', index=False)
print("✅ Fichier 'rh_data.csv' généré dans le dossier input.")