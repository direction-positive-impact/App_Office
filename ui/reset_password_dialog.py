from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QFrame,
                             QStackedWidget, QWidget)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont
import re

class ResetPasswordDialog(QDialog):
    def __init__(self, auth_service, email_service):
        super().__init__()
        self.auth_service = auth_service
        self.email_service = email_service
        self.user_email = ""
        
        self.setWindowTitle("Réinitialisation de mot de passe")
        self.setFixedSize(450, 550)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowCloseButtonHint)
        
        self.setup_ui()
    
    def setup_ui(self):
        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # En-tête
        header = QFrame()
        header.setFixedHeight(120)
        header.setStyleSheet("background: #2196F3; border-radius: 0;")
        header_layout = QVBoxLayout(header)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        title = QLabel("🔐 Mot de passe oublié ?")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)
        
        subtitle = QLabel("Réinitialisez votre mot de passe en 3 étapes")
        subtitle.setStyleSheet("color: rgba(255,255,255,0.9); font-size: 13px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(subtitle)
        
        main_layout.addWidget(header)
        
        # Zone de contenu avec étapes
        content_frame = QFrame()
        content_frame.setStyleSheet("background: white;")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(20)
        
        # Stacked widget pour les 3 étapes
        self.stacked_widget = QStackedWidget()
        
        # Étape 1: Saisie de l'email
        self.step1_widget = self.create_step1()
        self.stacked_widget.addWidget(self.step1_widget)
        
        # Étape 2: Saisie du code
        self.step2_widget = self.create_step2()
        self.stacked_widget.addWidget(self.step2_widget)
        
        # Étape 3: Nouveau mot de passe
        self.step3_widget = self.create_step3()
        self.stacked_widget.addWidget(self.step3_widget)
        
        content_layout.addWidget(self.stacked_widget)
        
        # Indicateur d'étape
        self.step_indicator = QLabel("Étape 1/3")
        self.step_indicator.setStyleSheet("color: #666; font-size: 12px; margin-top: 10px;")
        self.step_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self.step_indicator)
        
        main_layout.addWidget(content_frame)
    
    def create_step1(self):
        """Étape 1: Saisie de l'email"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Instruction
        instruction = QLabel("Entrez votre adresse email pour recevoir un code de vérification")
        instruction.setWordWrap(True)
        instruction.setStyleSheet("color: #555; font-size: 14px;")
        layout.addWidget(instruction)
        
        # Champ email
        email_label = QLabel("Adresse email")
        email_label.setStyleSheet("font-weight: bold; font-size: 13px; color: #333;")
        layout.addWidget(email_label)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("votre@email.com")
        self.email_input.setMinimumHeight(45)
        self.email_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QLineEdit:focus { border: 2px solid #2196F3; }
        """)
        layout.addWidget(self.email_input)
        
        layout.addStretch()
        
        # Bouton
        self.btn_step1 = QPushButton("Envoyer le code")
        self.btn_step1.setMinimumHeight(45)
        self.btn_step1.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_step1.setStyleSheet("""
            QPushButton {
                background: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background: #1976D2; }
            QPushButton:pressed { background: #0D47A1; }
        """)
        self.btn_step1.clicked.connect(self.send_reset_code)
        layout.addWidget(self.btn_step1)
        
        # Lien retour
        self.back_to_login = QPushButton("← Retour à la connexion")
        self.back_to_login.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #666;
                border: none;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover { color: #2196F3; }
        """)
        self.back_to_login.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_to_login.clicked.connect(self.reject)
        layout.addWidget(self.back_to_login)
        
        return widget
    
    def create_step2(self):
        """Étape 2: Saisie du code"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Message de confirmation
        self.code_message = QLabel("")
        self.code_message.setWordWrap(True)
        self.code_message.setStyleSheet("color: #4CAF50; font-size: 13px; font-weight: bold; background-color: #E8F5E8; padding: 10px; border-radius: 5px;")
        layout.addWidget(self.code_message)
        
        # Instruction
        instruction = QLabel("Entrez le code à 6 chiffres que vous avez reçu par email")
        instruction.setWordWrap(True)
        instruction.setStyleSheet("color: #555; font-size: 14px;")
        layout.addWidget(instruction)
        
        # Champ code
        code_label = QLabel("Code de vérification")
        code_label.setStyleSheet("font-weight: bold; font-size: 13px; color: #333;")
        layout.addWidget(code_label)
        
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("123456")
        self.code_input.setMaxLength(6)
        self.code_input.setMinimumHeight(45)
        self.code_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px;
                font-size: 18px;
                font-weight: bold;
                letter-spacing: 5px;
            }
            QLineEdit:focus { border: 2px solid #2196F3; }
        """)
        layout.addWidget(self.code_input)
        
        # Timer
        self.timer_label = QLabel("Code valable 15:00")
        self.timer_label.setStyleSheet("color: #f44336; font-size: 14px; font-weight: bold;")
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.timer_label)
        
        layout.addStretch()
        
        # Bouton vérifier
        self.btn_step2 = QPushButton("Vérifier le code")
        self.btn_step2.setMinimumHeight(45)
        self.btn_step2.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_step2.setStyleSheet("""
            QPushButton {
                background: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background: #45a049; }
        """)
        self.btn_step2.clicked.connect(self.verify_code)
        layout.addWidget(self.btn_step2)
        
        # Renvoyer le code
        self.resend_button = QPushButton("Renvoyer le code")
        self.resend_button.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #2196F3;
                border: none;
                font-size: 13px;
                text-decoration: underline;
            }
            QPushButton:hover { color: #1976D2; }
        """)
        self.resend_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.resend_button.clicked.connect(self.resend_code)
        self.resend_button.setVisible(False)
        layout.addWidget(self.resend_button)
        
        return widget
    
    def create_step3(self):
        """Étape 3: Nouveau mot de passe"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Instruction
        instruction = QLabel("Choisissez votre nouveau mot de passe")
        instruction.setWordWrap(True)
        instruction.setStyleSheet("color: #555; font-size: 14px;")
        layout.addWidget(instruction)
        
        # Nouveau mot de passe
        pass_label = QLabel("Nouveau mot de passe")
        pass_label.setStyleSheet("font-weight: bold; font-size: 13px; color: #333;")
        layout.addWidget(pass_label)
        
        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("8 caractères minimum")
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password.setMinimumHeight(45)
        self.new_password.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QLineEdit:focus { border: 2px solid #2196F3; }
        """)
        layout.addWidget(self.new_password)
        
        # Confirmation
        confirm_label = QLabel("Confirmer le mot de passe")
        confirm_label.setStyleSheet("font-weight: bold; font-size: 13px; color: #333;")
        layout.addWidget(confirm_label)
        
        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("Retapez votre mot de passe")
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setMinimumHeight(45)
        self.confirm_password.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QLineEdit:focus { border: 2px solid #2196F3; }
        """)
        layout.addWidget(self.confirm_password)
        
        # Force du mot de passe
        self.strength_label = QLabel("")
        self.strength_label.setStyleSheet("color: #666; font-size: 12px; margin-top: 5px;")
        layout.addWidget(self.strength_label)
        
        self.new_password.textChanged.connect(self.check_password_strength)
        self.confirm_password.textChanged.connect(self.check_password_strength)
        
        layout.addStretch()
        
        # Bouton
        self.btn_step3 = QPushButton("Réinitialiser le mot de passe")
        self.btn_step3.setMinimumHeight(45)
        self.btn_step3.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_step3.setStyleSheet("""
            QPushButton {
                background: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background: #1976D2; }
            QPushButton:disabled { background: #BDBDBD; }
        """)
        self.btn_step3.clicked.connect(self.reset_password)
        self.btn_step3.setEnabled(False)
        layout.addWidget(self.btn_step3)
        
        return widget
    
    def send_reset_code(self):
        """Étape 1: Envoyer le code"""
        email = self.email_input.text().strip()
        
        if not email:
            QMessageBox.warning(self, "Erreur", "Veuillez saisir votre adresse email")
            return
        
        # Validation simple de l'email
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            QMessageBox.warning(self, "Erreur", "Format d'email invalide")
            return
        
        # Désactiver le bouton pendant l'envoi
        self.btn_step1.setEnabled(False)
        self.btn_step1.setText("Envoi en cours...")
        
        # Envoyer le code
        success, message = self.email_service.send_reset_code(email)
        
        if success:
            self.user_email = email
            self.code_message.setText(f"✅ Code envoyé à {email}")
            self.stacked_widget.setCurrentIndex(1)
            self.step_indicator.setText("Étape 2/3 - Vérification")
            self.start_timer(15 * 60)  # 15 minutes
        else:
            QMessageBox.critical(self, "Erreur", message)
        
        # Réactiver le bouton
        self.btn_step1.setEnabled(True)
        self.btn_step1.setText("Envoyer le code")
    
    def verify_code(self):
        """Étape 2: Vérifier le code"""
        code = self.code_input.text().strip()
        
        if not code or len(code) != 6 or not code.isdigit():
            QMessageBox.warning(self, "Erreur", "Veuillez saisir le code à 6 chiffres")
            return
        
        valid, result = self.email_service.verify_reset_code(self.user_email, code)
        
        if valid:
            self.stacked_widget.setCurrentIndex(2)
            self.step_indicator.setText("Étape 3/3 - Nouveau mot de passe")
            if hasattr(self, 'timer'):
                self.timer.stop()
        else:
            QMessageBox.critical(self, "Erreur", result)
    
    def resend_code(self):
        """Renvoyer le code"""
        self.send_reset_code()
    
    def reset_password(self):
        """Étape 3: Réinitialiser le mot de passe"""
        new_pass = self.new_password.text()
        confirm = self.confirm_password.text()
        
        if len(new_pass) < 8:
            QMessageBox.warning(self, "Erreur", "Le mot de passe doit contenir au moins 8 caractères")
            return
        
        if new_pass != confirm:
            QMessageBox.warning(self, "Erreur", "Les mots de passe ne correspondent pas")
            return
        
        # Vérifier le code une dernière fois
        code = self.code_input.text().strip()
        success, message = self.email_service.reset_password(self.user_email, code, new_pass)
        
        if success:
            QMessageBox.information(
                self, 
                "✅ Succès", 
                "Votre mot de passe a été réinitialisé avec succès !\n\nVous pouvez maintenant vous connecter avec votre nouveau mot de passe."
            )
            self.accept()
        else:
            QMessageBox.critical(self, "Erreur", message)
    
    def start_timer(self, seconds):
        """Démarre le compte à rebours"""
        self.remaining_time = seconds
        
        def update_timer():
            self.remaining_time -= 1
            mins = self.remaining_time // 60
            secs = self.remaining_time % 60
            self.timer_label.setText(f"Code valable {mins:02d}:{secs:02d}")
            
            if self.remaining_time <= 0:
                self.timer.stop()
                self.timer_label.setText("⏰ Code expiré")
                self.resend_button.setVisible(True)
        
        self.timer = QTimer()
        self.timer.timeout.connect(update_timer)
        self.timer.start(1000)
        self.resend_button.setVisible(False)
    
    def check_password_strength(self):
        """Vérifie la force du mot de passe"""
        password = self.new_password.text()
        confirm = self.confirm_password.text()
        
        if len(password) < 8:
            self.strength_label.setText("❌ Trop court (minimum 8 caractères)")
            self.strength_label.setStyleSheet("color: #f44336; font-size: 12px;")
            self.btn_step3.setEnabled(False)
        elif password != confirm:
            self.strength_label.setText("❌ Les mots de passe ne correspondent pas")
            self.strength_label.setStyleSheet("color: #f44336; font-size: 12px;")
            self.btn_step3.setEnabled(False)
        else:
            # Vérifier la complexité
            has_upper = any(c.isupper() for c in password)
            has_lower = any(c.islower() for c in password)
            has_digit = any(c.isdigit() for c in password)
            has_special = any(not c.isalnum() for c in password)
            
            score = sum([has_upper, has_lower, has_digit, has_special])
            
            if score >= 3:
                self.strength_label.setText("✅ Mot de passe fort")
                self.strength_label.setStyleSheet("color: #4CAF50; font-size: 12px;")
            elif score == 2:
                self.strength_label.setText("⚠️ Mot de passe moyen")
                self.strength_label.setStyleSheet("color: #FF9800; font-size: 12px;")
            else:
                self.strength_label.setText("⚠️ Mot de passe faible (ajoutez majuscules, chiffres, caractères spéciaux)")
                self.strength_label.setStyleSheet("color: #FF9800; font-size: 12px;")
            
            self.btn_step3.setEnabled(True)