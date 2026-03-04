import os
import sys
from pathlib import Path

def get_app_data_folder():
    """Retourne le dossier AppData pour stocker les données (accessible en écriture)"""
    if getattr(sys, 'frozen', False):
        # Mode compilé
        if sys.platform == 'win32':
            app_data = os.path.join(os.environ['LOCALAPPDATA'], 'BoutiqueManager')
        else:
            app_data = os.path.join(str(Path.home()), '.local', 'share', 'BoutiqueManager')
    else:
        # Mode développement
        app_data = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    
    # Créer le dossier s'il n'existe pas
    os.makedirs(app_data, exist_ok=True)
    return app_data

def get_db_path():
    """Retourne le chemin de la base de données"""
    return os.path.join(get_app_data_folder(), 'boutique.db')

def get_backup_folder():
    """Retourne le dossier de sauvegarde"""
    folder = os.path.join(get_app_data_folder(), 'backups')
    os.makedirs(folder, exist_ok=True)
    return folder

def get_export_folder():
    """Retourne le dossier d'export"""
    folder = os.path.join(get_app_data_folder(), 'exports')
    os.makedirs(folder, exist_ok=True)
    return folder

def get_invoice_folder():
    """Retourne le dossier des factures"""
    folder = os.path.join(get_app_data_folder(), 'invoices')
    os.makedirs(folder, exist_ok=True)
    return folder