import smtplib
import random
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta

class EmailService:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = ""
        self.sender_password = ""
        self.reset_codes = {}
        
        # Vérifier et créer les colonnes si nécessaire
        self._ensure_columns_exist()
        self.load_config()
    
    def _ensure_columns_exist(self):
        """Vérifie que les colonnes SMTP existent et les crée si nécessaire"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Vérifier les colonnes existantes
                cursor.execute("PRAGMA table_info(settings)")
                columns = [col[1] for col in cursor.fetchall()]
                
                # Ajouter les colonnes manquantes
                if 'smtp_server' not in columns:
                    cursor.execute("ALTER TABLE settings ADD COLUMN smtp_server TEXT DEFAULT 'smtp.gmail.com'")
                    print("✅ Colonne smtp_server ajoutée")
                
                if 'smtp_port' not in columns:
                    cursor.execute("ALTER TABLE settings ADD COLUMN smtp_port INTEGER DEFAULT 587")
                    print("✅ Colonne smtp_port ajoutée")
                
                if 'sender_email' not in columns:
                    cursor.execute("ALTER TABLE settings ADD COLUMN sender_email TEXT")
                    print("✅ Colonne sender_email ajoutée")
                
                if 'sender_password' not in columns:
                    cursor.execute("ALTER TABLE settings ADD COLUMN sender_password TEXT")
                    print("✅ Colonne sender_password ajoutée")
                
        except Exception as e:
            print(f"⚠️ Erreur vérification colonnes: {e}")
    
    def configure(self, smtp_server, smtp_port, sender_email, sender_password):
        """Configure les paramètres SMTP"""
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE settings SET
                        smtp_server = ?,
                        smtp_port = ?,
                        sender_email = ?,
                        sender_password = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = 1
                ''', (smtp_server, smtp_port, sender_email, sender_password))
        except Exception as e:
            print(f"Erreur sauvegarde configuration: {e}")
    
    def load_config(self):
        """Charge la configuration depuis la base de données"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT smtp_server, smtp_port, sender_email, sender_password 
                    FROM settings WHERE id = 1
                ''')
                row = cursor.fetchone()
                if row:
                    self.smtp_server = row['smtp_server'] or self.smtp_server
                    self.smtp_port = row['smtp_port'] or self.smtp_port
                    self.sender_email = row['sender_email'] or ""
                    self.sender_password = row['sender_password'] or ""
        except Exception as e:
            print(f"Erreur chargement configuration: {e}")
    
    def generate_reset_code(self, length=6):
        """Génère un code de réinitialisation aléatoire"""
        return ''.join(random.choices(string.digits, k=length))
    
    def send_reset_code(self, email):
        """Envoie un code de réinitialisation par email"""
        try:
            # Charger la configuration
            self.load_config()
            
            # Vérifier si l'email est configuré
            if not self.sender_email or not self.sender_password:
                return False, "Configuration email non définie. Veuillez d'abord configurer l'email dans Paramètres → Email."
            
            # Vérifier si l'email existe dans la base de données
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT id, username, full_name FROM users WHERE email = ?', (email,))
                user = cursor.fetchone()
                
                if not user:
                    return False, "Aucun compte associé à cet email"
                
                # Générer un code
                reset_code = self.generate_reset_code()
                expiry = datetime.now() + timedelta(minutes=15)
                
                # Stocker le code
                self.reset_codes[email] = {
                    'code': reset_code,
                    'expires': expiry,
                    'user_id': user['id'],
                    'username': user['username']
                }
                
                # Créer l'email
                msg = MIMEMultipart()
                msg['From'] = self.sender_email
                msg['To'] = email
                msg['Subject'] = "🔐 Réinitialisation de mot de passe - Gestion de Boutique"
                
                # Corps de l'email
                body = f"""
                <html>
                <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background-color: #2196F3; padding: 20px; text-align: center; border-radius: 10px 10px 0 0;">
                        <h2 style="color: white; margin: 0;">🔐 Réinitialisation de mot de passe</h2>
                    </div>
                    <div style="background-color: #f5f5f5; padding: 30px; border-radius: 0 0 10px 10px;">
                        <p>Bonjour <strong>{user['full_name'] or user['username']}</strong>,</p>
                        <p>Vous avez demandé la réinitialisation de votre mot de passe.</p>
                        <p>Voici votre code de vérification :</p>
                        <div style="background-color: white; padding: 20px; text-align: center; border-radius: 10px; margin: 20px 0; border: 2px solid #2196F3;">
                            <h1 style="font-size: 48px; letter-spacing: 10px; color: #2196F3; margin: 0;">{reset_code}</h1>
                        </div>
                        <p><strong>Ce code est valable pendant 15 minutes.</strong></p>
                        <p>Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.</p>
                        <hr style="border: 1px solid #ddd; margin: 20px 0;">
                        <p style="color: #666; font-size: 12px; text-align: center;">
                            Gestion de Boutique - Application professionnelle
                        </p>
                    </div>
                </body>
                </html>
                """
                
                msg.attach(MIMEText(body, 'html'))
                
                # Envoyer l'email
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
                server.quit()
                
                return True, f"✅ Code envoyé à {email}"
                
        except Exception as e:
            print(f"Erreur envoi email: {e}")
            return False, f"Erreur d'envoi: {str(e)}"
    
    def verify_reset_code(self, email, code):
        """Vérifie le code de réinitialisation"""
        if email not in self.reset_codes:
            return False, "Aucune demande de réinitialisation pour cet email"
        
        reset_data = self.reset_codes[email]
        
        # Vérifier l'expiration
        if datetime.now() > reset_data['expires']:
            del self.reset_codes[email]
            return False, "Code expiré. Veuillez refaire une demande."
        
        # Vérifier le code
        if reset_data['code'] != code:
            return False, "Code incorrect"
        
        return True, reset_data['user_id']
    
    def reset_password(self, email, code, new_password):
        """Réinitialise le mot de passe"""
        # Vérifier le code
        valid, result = self.verify_reset_code(email, code)
        if not valid:
            return False, result
        
        # Mettre à jour le mot de passe
        try:
            import hashlib
            password_hash = hashlib.sha256(new_password.encode()).hexdigest()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE users SET password_hash = ? WHERE email = ?
                ''', (password_hash, email))
            
            # Supprimer le code utilisé
            del self.reset_codes[email]
            
            return True, "Mot de passe réinitialisé avec succès"
            
        except Exception as e:
            return False, f"Erreur: {str(e)}"