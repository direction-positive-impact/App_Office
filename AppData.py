import os
import sys
from pathlib import Path

def get_app_data_folder():
    """Retourne le dossier AppData pour stocker les données"""
    if sys.platform == 'win32':
        # Windows : C:\Users\Nom\AppData\Local\BoutiqueManager
        app_data = os.path.join(os.environ['LOCALAPPDATA'], 'BoutiqueManager')
    else:
        # Linux/Mac : ~/.local/share/BoutiqueManager
        app_data = os.path.join(str(Path.home()), '.local', 'share', 'BoutiqueManager')
    
    # Créer le dossier s'il n'existe pas
    os.makedirs(app_data, exist_ok=True)
    return app_data

def get_db_path():
    """Retourne le chemin de la base de données"""
    app_data = get_app_data_folder()
    return os.path.join(app_data, 'boutique.db')

def get_backup_folder():
    """Retourne le dossier de sauvegarde"""
    app_data = get_app_data_folder()
    backup_folder = os.path.join(app_data, 'backups')
    os.makedirs(backup_folder, exist_ok=True)
    return backup_folder