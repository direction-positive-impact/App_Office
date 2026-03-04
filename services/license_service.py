import hashlib
import platform
import uuid
import socket
from datetime import datetime, timedelta
import json
import os

class LicenseService:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.license_file = "license.key"
        
    def get_machine_id(self):
        """Génère un identifiant unique pour la machine"""
        machine_id = str(uuid.getnode())  # Adresse MAC
        machine_id += platform.processor()
        machine_id += platform.node()
        machine_id += socket.gethostname()
        
        return hashlib.sha256(machine_id.encode()).hexdigest()[:16]
    
    def generate_license(self, client_name, client_email, duration_days=365):
        """Génère une licence pour un client"""
        machine_id = self.get_machine_id()
        expiration = (datetime.now() + timedelta(days=duration_days)).isoformat()
        
        license_data = {
            'client': client_name,
            'email': client_email,
            'machine_id': machine_id,
            'expiration': expiration,
            'features': ['ventes', 'stock', 'rapports']  # Fonctionnalités autorisées
        }
        
        # Signature de la licence
        signature = self._sign_license(license_data)
        license_data['signature'] = signature
        
        return license_data
    
    def _sign_license(self, data):
        """Crée une signature unique pour la licence"""
        secret_key = "VOTRE_CLE_SECRETE_SUPER_COMPLEXE_123!@#"  # À changer !
        content = f"{data['client']}{data['email']}{data['machine_id']}{data['expiration']}{secret_key}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def validate_license(self):
        """Vérifie si la licence est valide"""
        if not os.path.exists(self.license_file):
            return False, "Licence non trouvée"
        
        try:
            with open(self.license_file, 'r') as f:
                license_data = json.load(f)
            
            # Vérifier la signature
            stored_signature = license_data.pop('signature', '')
            expected_signature = self._sign_license(license_data)
            
            if stored_signature != expected_signature:
                return False, "Licence corrompue"
            
            # Vérifier la machine
            current_machine = self.get_machine_id()
            if license_data['machine_id'] != current_machine:
                return False, "Licence valide pour une autre machine"
            
            # Vérifier l'expiration
            expiration = datetime.fromisoformat(license_data['expiration'])
            if datetime.now() > expiration:
                return False, "Licence expirée"
            
            return True, license_data
            
        except Exception as e:
            return False, f"Erreur validation: {str(e)}"
    
    def save_license(self, license_data):
        """Sauvegarde la licence sur le disque"""
        with open(self.license_file, 'w') as f:
            json.dump(license_data, f, indent=2)