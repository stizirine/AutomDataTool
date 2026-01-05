import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import logging
import json

class DataProcessor:
    def __init__(self, input_dir, output_dir, config_path):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.config = {}
        self.df = None
        self.filename = None
        self.mapping = {} # Dictionnaire {id_config : nom_colonne_reelle}
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except Exception as e:
            logging.error(f"Config Error: {e}")
            self.config = {"inputs": [], "calculations": []}

    def _prepare_output_folder(self):
        folder_name = os.path.splitext(self.filename)[0]
        self.current_output_folder = os.path.join(self.output_dir, folder_name)
        if not os.path.exists(self.current_output_folder):
            os.makedirs(self.current_output_folder)

    def get_file_headers(self, filename):
        if os.path.isabs(filename): path = filename
        else: path = os.path.join(self.input_dir, filename)
        try:
            if path.endswith('.csv'): df = pd.read_csv(path, nrows=0)
            elif path.endswith('.xlsx'): df = pd.read_excel(path, nrows=0)
            else: return []
            return list(df.columns)
        except: return []

    def set_mapping(self, mapping_dict):
        """Reçoit un dico { 'var_a': 'Salaire', 'group_col': 'Employe' ... }"""
        self.mapping = mapping_dict

    def load_data(self, filename):
        self.filename = os.path.basename(filename)
        path = filename if os.path.isabs(filename) else os.path.join(self.input_dir, filename)
        
        try:
            if path.endswith('.csv'): self.df = pd.read_csv(path)
            elif path.endswith('.xlsx'): self.df = pd.read_excel(path)
            else: return False
            
            self._prepare_output_folder()
            return True
        except Exception as e:
            logging.error(f"Load Error: {e}")
            return False

    def clean_data(self):
        if self.df is None: return
        self.df = self.df.drop_duplicates()

        # 1. Nettoyage des colonnes mappées (Remplacer les vides par 0)
        for input_def in self.config.get('inputs', []):
            role_id = input_def['id']
            real_col = self.mapping.get(role_id)
            
            if real_col and real_col in self.df.columns:
                if pd.api.types.is_numeric_dtype(self.df[real_col]):
                    self.df[real_col] = self.df[real_col].fillna(0)
                else:
                    self.df[real_col] = self.df[real_col].fillna("Unknown")

        # 2. Calculs Dynamiques
        for calc in self.config.get('calculations', []):
            # On récupère les vrais noms de colonnes via le mapping
            # Formule supportée simple : "var_a * var_b"
            # On va faire un truc simple : multiplier les variables définies
            
            target = calc['target']
            
            # Pour cet exemple simple, on suppose qu'on multiplie var_a par var_b
            # Dans un vrai moteur de formule, on parserait le string "formula"
            try:
                col_a = self.mapping.get('var_a')
                col_b = self.mapping.get('var_b')
                
                if col_a and col_b and col_a in self.df.columns and col_b in self.df.columns:
                    self.df[target] = self.df[col_a] * self.df[col_b]
                    logging.info(f"Calculated {target}")
            except Exception as e:
                logging.error(f"Calc error: {e}")

    def generate_chart(self):
        if self.df is None: return
        
        chart_conf = self.config.get('chart', {})
        
        # On récupère les IDs configurés (group_col) et on trouve le vrai nom (ex: Employe)
        x_id = chart_conf.get('x_axis') # "group_col"
        y_real = chart_conf.get('y_axis') # "Total_Result" (calculé)
        
        x_real = self.mapping.get(x_id) # "Employe"
        
        if not x_real or x_real not in self.df.columns or y_real not in self.df.columns:
            return

        data = self.df.groupby(x_real)[y_real].sum()

        plt.figure(figsize=(10, 6))
        data.plot(kind='bar', color=chart_conf.get('color', 'blue'))
        plt.title(f"{chart_conf.get('title')} - {self.filename}")
        plt.xlabel(x_real)
        plt.ylabel(y_real)
        plt.tight_layout()

        path = os.path.join(self.current_output_folder, "chart.png")
        plt.savefig(path)
        plt.close()

    def generate_report(self):
        if self.df is None: return
        
        self.df.to_csv(os.path.join(self.current_output_folder, "cleaned_data.csv"), index=False)
        report_path = os.path.join(self.current_output_folder, "summary_report.txt")
        
        total_col = self.config.get('calculations', [{}])[0].get('target')
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"Rapport pour : {self.filename}\n")
            f.write(f"Lignes : {len(self.df)}\n")
            if total_col and total_col in self.df.columns:
                f.write(f"Total Global ({total_col}) : {self.df[total_col].sum():,.2f}\n")