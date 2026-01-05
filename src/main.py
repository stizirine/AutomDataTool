import os
import logging
from data_processor import DataProcessor

# --- CONFIGURATION DES CHEMINS ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = os.path.join(BASE_DIR, 'input')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
LOG_DIR = os.path.join(BASE_DIR, 'logs')
CONFIG_FILE = os.path.join(BASE_DIR, 'config.json')

# --- CONFIGURATION DU LOGGING (LA BOÎTE NOIRE) ---
def setup_logging():
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
    
    log_file = os.path.join(LOG_DIR, 'activity.log')
    
    # Configuration : Niveau INFO, Format Date - Message, Fichier
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

# --- HELPER: CREATE TEST DATA ---
def create_test_file(filename='sales_test.csv'):
    """Creates a dummy CSV file if the input folder is empty."""
    print(f"⚠️ Dossier 'input' vide. Création d'un fichier de test : {filename}...")
    
    data = {
        'Date': ['2023-01-01', '2023-01-02', '2023-01-02', '2023-01-03', None],
        'Product': ['Apple', 'Orange', 'Orange', 'Banana', 'Apple'],
        'Quantity': [10, 5, 5, 8, None],
        'Unit_Price': [1.5, 2.0, 2.0, 0.5, 1.5]
    }
    
    file_path = os.path.join(INPUT_DIR, filename)
    pd.DataFrame(data).to_csv(file_path, index=False)
    logging.info(f"Generated test file: {filename}") # Log l'action
    print(f"✅ Fichier de test créé avec succès.")
    return filename

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # 1. Setup Environment
    setup_logging()
    logging.info("--- BATCH PROCESS STARTED ---") # On marque le début dans le log
    
    if not os.path.exists(INPUT_DIR): os.makedirs(INPUT_DIR)
    if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR)
    
    # 2. Instantiate Processor
    processor = DataProcessor(input_dir=INPUT_DIR, output_dir=OUTPUT_DIR, config_path=CONFIG_FILE)

    # 3. Scan for files
    files_to_process = [f for f in os.listdir(INPUT_DIR) if f.endswith(('.csv', '.xlsx'))]

    if not files_to_process:
        import pandas as pd # Import local si besoin
        new_file = create_test_file()
        files_to_process.append(new_file)

    print(f"\n📦 {len(files_to_process)} fichier(s) détecté(s).\n")
    logging.info(f"Found {len(files_to_process)} files to process.")

    # 4. Process loop
    for filename in files_to_process:
        print(f"🚀 Traitement : {filename}")
        logging.info(f"Processing file: {filename}")
        
        try:
            success = processor.load_data(filename)
            if success:
                processor.clean_data()     # Nettoie et calcule le CA
                processor.generate_chart() # <--- NOUVELLE LIGNE : Crée le graphique
                processor.generate_report()# Crée le rapport texte et le CSV
                
                logging.info(f"Successfully processed: {filename}")
            else:
                logging.warning(f"Skipped processing for: {filename}")
        except Exception as e:
            logging.error(f"CRITICAL ERROR on {filename}: {str(e)}")
            print(f"❌ Erreur critique sur {filename}")

        print(f"🏁 Terminé pour {filename}\n" + "-"*30 + "\n")
    
    logging.info("--- BATCH PROCESS FINISHED ---\n")