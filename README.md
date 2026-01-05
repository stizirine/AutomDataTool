# AutomDataTool - Analyseur Universel de Données

Un outil d'analyse et d'automatisation de données avec interface graphique moderne, supportant les fichiers CSV et Excel. AutomDataTool permet de traiter, analyser et visualiser vos données avec un mapping dynamique de colonnes et des calculs personnalisables.

## 🚀 Fonctionnalités

- **Interface Graphique Moderne** : Interface intuitive avec onglets pour la configuration et la visualisation des résultats
- **Mapping Dynamique de Colonnes** : Sélection automatique ou manuelle des colonnes avec détection intelligente par mots-clés
- **Calculs Personnalisables** : Configuration flexible des calculs via fichier JSON
- **Génération de Graphiques** : Création automatique de visualisations (graphiques en barres)
- **Support Multi-Formats** : Compatible avec les fichiers CSV et Excel (.xlsx)
- **Logs en Temps Réel** : Suivi des opérations avec logs intégrés dans l'interface
- **Mode Batch** : Traitement en ligne de commande pour automatisation
- **Rapports Détaillés** : Génération de rapports textuels et export CSV des données nettoyées

## 📋 Prérequis

- Python 3.12 ou supérieur
- macOS, Linux ou Windows
- Tkinter (généralement inclus avec Python, mais peut nécessiter une installation séparée sur certains systèmes)

### Installation de Tkinter sur macOS (Homebrew)

Si vous utilisez Python via Homebrew et rencontrez une erreur `ModuleNotFoundError: No module named '_tkinter'` :

```bash
brew install python-tk@3.12
```

## 🔧 Installation

1. **Cloner ou télécharger le projet**

2. **Créer un environnement virtuel** (recommandé) :

```bash
python3 -m venv venv
```

3. **Activer l'environnement virtuel** :

   - Sur macOS/Linux :
   ```bash
   source venv/bin/activate
   ```

   - Sur Windows :
   ```bash
   venv\Scripts\activate
   ```

4. **Installer les dépendances** :

```bash
pip install -r requirements.txt
```

## 📁 Structure du Projet

```
autom-data-tool/
├── src/
│   ├── __init__.py
│   ├── main.py              # Mode batch (ligne de commande)
│   ├── gui.py                # Interface graphique
│   └── data_processor.py     # Moteur de traitement des données
├── input/                    # Dossier pour les fichiers à traiter
├── output/                   # Dossier pour les résultats
├── logs/                     # Fichiers de logs
├── config.json               # Configuration des calculs et mapping
├── requirements.txt          # Dépendances Python
└── README.md                 # Ce fichier
```

## ⚙️ Configuration

Le fichier `config.json` permet de personnaliser le comportement de l'outil :

### Structure de Configuration

```json
{
    "app_name": "Generic Data Analyzer",
    
    "inputs": [
        {
            "id": "group_col",
            "label": "Axe de Regroupement (ex: Produit, Employé)",
            "keywords": ["prod", "nom", "item", "article", "employe", "client"]
        },
        {
            "id": "var_a",
            "label": "Variable A (ex: Quantité, Mois)",
            "keywords": ["qt", "nb", "nombre", "quant", "mois", "duree"]
        },
        {
            "id": "var_b",
            "label": "Variable B (ex: Prix, Salaire)",
            "keywords": ["prix", "montant", "salaire", "cout", "unit"]
        }
    ],
    
    "calculations": [
        {
            "target": "Total_Result",
            "formula": "var_a * var_b"
        }
    ],
    
    "chart": {
        "x_axis": "group_col",
        "y_axis": "Total_Result",
        "title": "Analyse de la Valeur Totale",
        "color": "#e74c3c"
    }
}
```

### Explication des Sections

- **`inputs`** : Définit les colonnes à mapper avec leurs labels et mots-clés pour la détection automatique
- **`calculations`** : Définit les calculs à effectuer (actuellement : multiplication de var_a par var_b)
- **`chart`** : Configuration du graphique généré (axe X, axe Y, titre, couleur)

## 🎯 Utilisation

### Mode Interface Graphique (Recommandé)

Lancer l'application avec l'interface graphique :

```bash
python src/gui.py
```

**Étapes d'utilisation :**

1. **Onglet "Configuration & Lancement"** :
   - Cliquez sur "📂 Parcourir" pour sélectionner un fichier CSV ou Excel
   - L'outil détecte automatiquement les colonnes et propose un mapping
   - Vérifiez et ajustez le mapping si nécessaire
   - Cliquez sur "▶ LANCER L'ANALYSE"

2. **Onglet "Résultats"** :
   - Visualisez le rapport synthétique
   - Consultez le graphique généré
   - Ouvrez le dossier de sortie pour accéder aux fichiers complets

### Mode Batch (Ligne de Commande)

Pour traiter automatiquement tous les fichiers du dossier `input/` :

```bash
python src/main.py
```

Les fichiers CSV et Excel dans le dossier `input/` seront traités automatiquement et les résultats seront générés dans `output/`.

## 📊 Format des Données

### Fichiers Supportés

- **CSV** : Fichiers séparés par virgules avec en-têtes
- **Excel** : Fichiers .xlsx avec en-têtes

### Exemple de Fichier CSV

```csv
Product,Quantity,Unit_Price
Apple,10,1.5
Orange,5,2.0
Banana,8,0.5
```

## 📤 Résultats Générés

Pour chaque fichier traité, l'outil génère dans `output/[nom_du_fichier]/` :

- **`cleaned_data.csv`** : Données nettoyées avec colonnes calculées
- **`chart.png`** : Graphique de visualisation
- **`summary_report.txt`** : Rapport synthétique avec statistiques

## 🔍 Logs

Les logs sont disponibles à deux endroits :

- **Dans l'interface graphique** : Zone de logs en temps réel dans l'onglet "Configuration & Lancement"
- **Fichier de logs** : `logs/activity.log` (mode batch uniquement)

## 🛠️ Développement

### Structure du Code

- **`data_processor.py`** : Classe principale `DataProcessor` gérant le chargement, nettoyage, calculs et génération de rapports
- **`gui.py`** : Interface graphique avec classe `App` et gestion des threads
- **`main.py`** : Script batch pour traitement automatique

### Ajout de Nouvelles Fonctionnalités

Pour étendre les calculs, modifiez la méthode `clean_data()` dans `data_processor.py` et ajoutez les formules correspondantes dans `config.json`.

## 🐛 Dépannage

### Erreur : "ModuleNotFoundError: No module named '_tkinter'"

**Solution macOS (Homebrew)** :
```bash
brew install python-tk@3.12
```

**Solution Linux (Ubuntu/Debian)** :
```bash
sudo apt-get install python3-tk
```

**Solution Windows** : Réinstallez Python avec l'option "tcl/tk" activée.

### Erreur : "No module named 'pandas'"

Activez votre environnement virtuel et installez les dépendances :
```bash
source venv/bin/activate  # ou venv\Scripts\activate sur Windows
pip install -r requirements.txt
```

### Les graphiques ne s'affichent pas

Vérifiez que le backend Matplotlib est correctement configuré (déjà fait dans le code avec `matplotlib.use('Agg')`). Si le problème persiste, vérifiez les permissions d'écriture dans le dossier `output/`.

## 📝 Licence

Ce projet est fourni tel quel pour usage personnel et éducatif.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

## 📧 Support

Pour toute question ou problème, consultez les logs dans `logs/activity.log` ou dans l'interface graphique.

---

**Développé avec ❤️ en Python**


