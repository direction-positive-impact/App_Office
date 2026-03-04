import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.login_dialog import LoginDialog
from ui.main_window import MainWindow
from database.db_manager import DatabaseManager
from services.auth_service import AuthService
from database.utils import get_app_data_folder, get_backup_folder, get_export_folder, get_invoice_folder

class BoutiqueApplication:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setStyle('Fusion')
        
        # Créer les dossiers nécessaires dans AppData
        self.setup_data_folders()
        
        # Initialisation de la base de données
        self.db_manager = DatabaseManager()
        self.db_manager.initialize_database()
        
        # Services
        self.auth_service = AuthService(self.db_manager)
        
        # UI
        self.login_dialog = None
        self.main_window = None
    
    def setup_data_folders(self):
        """Crée les dossiers de données dans AppData"""
        try:
            # Créer le dossier principal
            app_data = get_app_data_folder()
            print(f"✅ Dossier de données : {app_data}")
            
            # Créer les sous-dossiers
            get_backup_folder()
            get_export_folder()
            get_invoice_folder()
            
        except Exception as e:
            print(f"⚠️ Erreur création dossiers: {e}")
    
    def run(self):
        """Lance l'application"""
        self.show_login()
        return self.app.exec()
    
    def show_login(self):
        """Affiche la fenêtre de connexion"""
        self.login_dialog = LoginDialog(self.auth_service)
        self.login_dialog.login_successful.connect(self.on_login_success)
        self.login_dialog.show()
    
    def on_login_success(self, user):
        """Gère la connexion réussie"""
        self.login_dialog.close()
        self.main_window = MainWindow(self.db_manager, self.auth_service, user)
        self.main_window.show()

if __name__ == '__main__':
    app = BoutiqueApplication()
    sys.exit(app.run())