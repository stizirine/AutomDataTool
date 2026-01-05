import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, ttk
from PIL import Image, ImageTk
import os
import threading
import subprocess
import sys
import logging # Nécessaire pour connecter les logs
from data_processor import DataProcessor

# PATHS
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INPUT = os.path.join(BASE_DIR, 'input')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
CONFIG_FILE = os.path.join(BASE_DIR, 'config.json')

# --- CLASSE UTILITAIRE : LE PONT ENTRE LOGGING ET TKINTER ---
class TextHandler(logging.Handler):
    """Cette classe capture les logs Python et les envoie dans le widget Texte."""
    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget

    def emit(self, record):
        msg = self.format(record)
        def append():
            self.text_widget.config(state='normal')
            self.text_widget.insert(tk.END, msg + '\n')
            self.text_widget.see(tk.END)
            self.text_widget.config(state='disabled')
        # On utilise .after pour être thread-safe (éviter les crashs)
        self.text_widget.after(0, append)

# --- APPLICATION PRINCIPALE ---
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("AutomDataTool - Universal Edition")
        self.root.geometry("1000x850")
        
        self.selected_file_path = None
        self.last_output_folder = None
        
        # Init helper
        self.processor_helper = DataProcessor(DEFAULT_INPUT, OUTPUT_DIR, CONFIG_FILE)
        self.dynamic_widgets = {} 

        # --- UI SETUP ---
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TButton', font=('Arial', 10, 'bold'))
        style.configure('TNotebook.Tab', font=('Arial', 11, 'bold'), padding=[10, 5])
        
        # Header
        tk.Label(root, text="ANALYSEUR UNIVERSEL DE DONNÉES", font=("Segoe UI", 16, "bold"), bg="#333", fg="white", pady=15).pack(fill="x")

        # Tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(pady=10, expand=True, fill="both")
        
        self.tab_run = tk.Frame(self.notebook, bg="#f0f0f0")
        self.tab_report = tk.Frame(self.notebook, bg="white")
        
        self.notebook.add(self.tab_run, text="  ⚙️ Configuration & Lancement  ")
        self.notebook.add(self.tab_report, text="  📊 Résultats  ")

        self.setup_run_tab()
        self.setup_report_tab()

        # --- CONNECTION DES LOGS (LA PARTIE IMPORTANTE) ---
        # 1. On configure le logger racine
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        
        # 2. On crée notre "Pont" vers la zone de texte
        text_handler = TextHandler(self.log_area)
        
        # 3. On définit un format (ex: [INFO] Message)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')
        text_handler.setFormatter(formatter)
        
        # 4. On ajoute le pont au logger
        logger.addHandler(text_handler)

    def setup_run_tab(self):
        # 1. Sélection
        frame_file = tk.LabelFrame(self.tab_run, text="1. Fichier Source", padx=15, pady=15, font=("Arial", 10, "bold"), bg="#f0f0f0")
        frame_file.pack(padx=20, pady=15, fill="x")
        
        ttk.Button(frame_file, text="📂 Parcourir", command=self.choose_file).pack(side=tk.LEFT)
        self.lbl_file = tk.Label(frame_file, text="Aucun fichier sélectionné", bg="#f0f0f0", fg="gray", font=("Arial", 10))
        self.lbl_file.pack(side=tk.LEFT, padx=15)

        # 2. MAPPING
        self.frame_mapping = tk.LabelFrame(self.tab_run, text="2. Correspondance des Colonnes", padx=15, pady=15, font=("Arial", 10, "bold"), bg="#f0f0f0")
        self.frame_mapping.pack(padx=20, pady=10, fill="x")
        tk.Label(self.frame_mapping, text="Sélectionnez un fichier pour voir les options.", bg="#f0f0f0", fg="gray").pack()

        # 3. Action
        frame_act = tk.Frame(self.tab_run, pady=10, bg="#f0f0f0")
        frame_act.pack(fill="x", padx=20)
        self.progress = ttk.Progressbar(frame_act, length=400, mode='determinate')
        self.progress.pack(pady=5)
        self.lbl_status = tk.Label(frame_act, text="Prêt", bg="#f0f0f0", fg="#555")
        self.lbl_status.pack()
        self.btn_run = ttk.Button(frame_act, text="▶ LANCER L'ANALYSE", state="disabled", command=self.start_thread)
        self.btn_run.pack(pady=10)

        # LOGS
        tk.Label(self.tab_run, text="Logs techniques (Live) :", bg="#f0f0f0").pack(anchor="w", padx=20)
        # Note: On garde self.log_area accessible pour le TextHandler
        self.log_area = scrolledtext.ScrolledText(self.tab_run, height=10, state='disabled', font=("Consolas", 9))
        self.log_area.pack(padx=20, pady=5, fill="both", expand=True)

    def setup_report_tab(self):
        paned = tk.PanedWindow(self.tab_report, orient=tk.HORIZONTAL, sashwidth=4, bg="#ddd")
        paned.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Gauche
        frame_left = tk.Frame(paned, bg="white", padx=10)
        paned.add(frame_left, minsize=400)
        tk.Label(frame_left, text="Rapport Synthétique", font=("Arial", 12, "bold"), bg="white").pack(anchor="w", pady=10)
        self.res_text = tk.Text(frame_left, font=("Consolas", 10), bg="#f9f9f9", relief="flat")
        self.res_text.pack(fill="both", expand=True)
        ttk.Button(frame_left, text="📂 Ouvrir le dossier", command=self.open_folder).pack(pady=15, fill="x")

        # Droite
        frame_right = tk.Frame(paned, bg="white")
        paned.add(frame_right, minsize=400)
        tk.Label(frame_right, text="Visualisation", font=("Arial", 12, "bold"), bg="white").pack(pady=10)
        self.res_img = tk.Label(frame_right, text="Graphique ici", bg="#eee")
        self.res_img.pack(expand=True, fill="both", padx=10, pady=10)

    # --- LOGIQUE ---

    def create_dynamic_inputs(self):
        inputs_config = self.processor_helper.config.get('inputs', [])
        for widget in self.frame_mapping.winfo_children(): widget.destroy()
        self.dynamic_widgets = {}

        if not inputs_config:
            tk.Label(self.frame_mapping, text="Erreur config inputs.", fg="red").pack()
            return

        for i, field in enumerate(inputs_config):
            tk.Label(self.frame_mapping, text=field['label'] + " :", anchor="e", bg="#f0f0f0").grid(row=i, column=0, sticky="e", padx=10, pady=8)
            combo = ttk.Combobox(self.frame_mapping, state="disabled", width=35)
            combo.grid(row=i, column=1, sticky="w", padx=10, pady=8)
            self.dynamic_widgets[field['id']] = combo

    def choose_file(self):
        path = filedialog.askopenfilename(filetypes=[("Fichiers", "*.csv *.xlsx")])
        if path:
            self.selected_file_path = path
            self.lbl_file.config(text=os.path.basename(path), fg="black")
            logging.info(f"Fichier sélectionné : {path}") # Ceci apparaîtra maintenant dans les logs !
            
            self.create_dynamic_inputs()
            headers = self.processor_helper.get_file_headers(path)
            
            if headers:
                logging.info(f"En-têtes détectés : {headers}")
                for role, combo in self.dynamic_widgets.items():
                    combo.config(state="readonly", values=headers)
                self.auto_map_columns(headers)
                self.btn_run.config(state="normal")
                self.lbl_status.config(text="Confirmez les colonnes.", fg="blue")
            else:
                logging.error("Impossible de lire les colonnes.")

    def auto_map_columns(self, headers):
        lower_headers = [h.lower() for h in headers]
        inputs_config = self.processor_helper.config.get('inputs', [])
        for field in inputs_config:
            role_id = field['id']
            keywords = field.get('keywords', [])
            combo = self.dynamic_widgets.get(role_id)
            for kw in keywords:
                found = False
                for idx, h in enumerate(lower_headers):
                    if kw in h:
                        combo.current(idx)
                        found = True
                        break
                if found: break

    def start_thread(self):
        user_mapping = {}
        for role_id, combo in self.dynamic_widgets.items():
            val = combo.get()
            if not val:
                messagebox.showwarning("Manquant", f"Choisissez une colonne pour : {role_id}")
                return
            user_mapping[role_id] = val

        self.btn_run.config(state="disabled")
        # On vide les logs avant de commencer
        self.log_area.config(state='normal')
        self.log_area.delete(1.0, tk.END)
        self.log_area.config(state='disabled')
        
        threading.Thread(target=self.run_process, args=(user_mapping,)).start()

    def run_process(self, mapping):
        try:
            logging.info("--- DÉMARRAGE DU PROCESSUS ---")
            self.lbl_status.config(text="Traitement...", fg="blue")
            self.progress['value'] = 10
            
            proc = DataProcessor(DEFAULT_INPUT, OUTPUT_DIR, CONFIG_FILE)
            proc.set_mapping(mapping)
            
            if proc.load_data(self.selected_file_path):
                self.progress['value'] = 30
                proc.clean_data()
                self.progress['value'] = 60
                proc.generate_chart()
                proc.generate_report()
                
                self.last_output_folder = proc.current_output_folder
                self.display_results()
                self.progress['value'] = 100
                self.lbl_status.config(text="Terminé !", fg="green")
                logging.info("--- TRAITEMENT TERMINÉ AVEC SUCCÈS ---")
                self.notebook.select(self.tab_report)
            else:
                self.lbl_status.config(text="Erreur chargement.", fg="red")
            
            self.btn_run.config(state="normal")
        except Exception as e:
            logging.error(f"Erreur critique dans le thread : {e}")
            self.btn_run.config(state="normal")

    def display_results(self):
        if not self.last_output_folder: return
        txt_p = os.path.join(self.last_output_folder, "summary_report.txt")
        if os.path.exists(txt_p):
            with open(txt_p, 'r', encoding='utf-8') as f:
                self.res_text.config(state="normal")
                self.res_text.delete(1.0, tk.END)
                self.res_text.insert(tk.END, f.read())
                self.res_text.config(state="disabled")
        img_p = os.path.join(self.last_output_folder, "chart.png")
        if os.path.exists(img_p):
            im = Image.open(img_p)
            base_width = 500
            ratio = base_width / float(im.size[0])
            h = int(float(im.size[1]) * float(ratio))
            im = im.resize((base_width, h), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(im)
            self.res_img.config(image=self.photo, text="")
        else:
            self.res_img.config(image="", text="Pas d'image")

    def open_folder(self):
        p = self.last_output_folder
        if p and os.path.exists(p):
            try:
                if sys.platform == 'win32': os.startfile(p)
                elif sys.platform == 'darwin': subprocess.call(['open', p])
                else: subprocess.call(['xdg-open', p])
            except: pass

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()