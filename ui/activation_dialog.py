from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
import requests  # Pour vérifier en ligne (optionnel)
import json

class ActivationDialog(QDialog):
    def __init__(self, license_service):
        super().__init__()
        self.license_service = license_service
        self.setWindowTitle("Activation - Boutique Manager")
        self.setFixedSize(500, 400)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowCloseButtonHint)
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Logo
        logo = QLabel("🔐")
        logo.setFont(QFont("Segoe UI Emoji", 48))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)
        
        # Titre
        title = QLabel("Activation de votre licence")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Message
        msg = QLabel("Pour activer votre copie de Boutique Manager, veuillez saisir votre clé de licence.")
        msg.setWordWrap(True)
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg.setStyleSheet("color: #666; margin: 10px;")
        layout.addWidget(msg)
        
        # Machine ID (affiché pour le support)
        machine_frame = QFrame()
        machine_frame.setStyleSheet("background-color: #f5f5f5; border-radius: 5px; padding: 10px;")
        machine_layout = QVBoxLayout(machine_frame)
        
        machine_label = QLabel("Identifiant machine (à communiquer au support)")
        machine_label.setStyleSheet("font-weight: bold; color: #333;")
        machine_layout.addWidget(machine_label)
        
        self.machine_id = QLabel(self.license_service.get_machine_id())
        self.machine_id.setStyleSheet("font-family: monospace; background-color: white; padding: 8px; border: 1px solid #ddd; border-radius: 3px;")
        self.machine_id.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        machine_layout.addWidget(self.machine_id)
        
        layout.addWidget(machine_frame)
        
        # Saisie de la clé
        key_label = QLabel("Clé de licence")
        key_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(key_label)
        
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("XXXXX-XXXXX-XXXXX-XXXXX")
        self.key_input.setMinimumHeight(40)
        self.key_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                font-size: 16px;
                font-family: monospace;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
            }
        """)
        layout.addWidget(self.key_input)
        
        # Bouton d'activation
        self.activate_btn = QPushButton("✅ Activer")
        self.activate_btn.setMinimumHeight(45)
        self.activate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 20px;
            }
            QPushButton:hover { background-color: #45a049; }
        """)
        self.activate_btn.clicked.connect(self.activate)
        layout.addWidget(self.activate_btn)
        
        # Contact
        contact = QLabel("Pour obtenir une licence : contact@votre-entreprise.com")
        contact.setStyleSheet("color: #999; font-size: 11px; margin-top: 20px;")
        contact.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(contact)
    
    def activate(self):
        key = self.key_input.text().strip()
        if len(key) < 10:
            QMessageBox.warning(self, "Erreur", "Clé de licence invalide")
            return
        
        # Ici, vous pouvez vérifier la clé en ligne ou localement
        # Exemple de vérification simple
        if self.verify_key(key):
            # Créer et sauvegarder la licence
            license_data = self.license_service.generate_license(
                client_name="Client",  # À récupérer de la clé
                client_email="email@client.com",
                duration_days=365
            )
            self.license_service.save_license(license_data)
            
            QMessageBox.information(self, "Succès", "Activation réussie ! L'application va démarrer.")
            self.accept()
        else:
            QMessageBox.critical(self, "Erreur", "Clé de licence invalide")
    
    def verify_key(self, key):
        """Vérifie la clé (à connecter à votre serveur de licence)"""
        # Version simple - à remplacer par une vraie vérification
        # Par exemple, appeler votre API
        try:
            # response = requests.post('https://votre-serveur.com/verify', json={'key': key})
            # return response.json()['valid']
            
            # Pour test - clé de démo
            return key == "DEMO-1234-5678-9012"
        except:
            return False