from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
import os
import sys

# Couleurs
PRIMARY = "#2C3E50"
ACCENT = "#3498DB"
WHITE = "#FFFFFF"
LIGHT = "#F8F9FA"


class LoginDialog(QDialog):
    login_successful = pyqtSignal(object)

    def __init__(self, auth_service):
        super().__init__()
        self.auth_service = auth_service
        self.user = None
        self.setup_ui()

    def get_asset_path(self, filename):
        """Retourne le chemin correct d'un asset (fonctionne même après compilation)"""
        if getattr(sys, 'frozen', False):
            # Si l'application est compilée avec PyInstaller
            base_path = sys._MEIPASS
        else:
            # En développement
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        return os.path.join(base_path, 'assets', filename)

    def setup_ui(self):
        self.setWindowTitle("Connexion — Boutique Manager")
        self.setFixedSize(420, 520)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowCloseButtonHint)

        # Layout principal
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Bandeau haut ──────────────────────────────────────────────────
        header = QFrame()
        header.setFixedHeight(140)
        header.setStyleSheet(f"background: {PRIMARY}; border-radius: 0;")
        h_lay = QVBoxLayout(header)
        h_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Logo ou icône
        logo_label = QLabel()
        logo_path = self.get_asset_path('logo.png')
        
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            # Si pas de logo, utiliser l'emoji
            logo_label.setText("🏪")
            logo_label.setFont(QFont("Segoe UI Emoji", 48))
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            logo_label.setStyleSheet("color: white; background: transparent;")
            
            print(f"Logo non trouvé à : {logo_path}")  # Debug

        # Titre
        title_lbl = QLabel("Boutique Manager")
        title_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_lbl.setStyleSheet("color: white; background: transparent;")

        h_lay.addWidget(logo_label)
        h_lay.addWidget(title_lbl)
        root.addWidget(header)

        # ── Formulaire ────────────────────────────────────────────────────
        form_frame = QFrame()
        form_frame.setStyleSheet("background: white;")
        form_lay = QVBoxLayout(form_frame)
        form_lay.setContentsMargins(40, 36, 40, 36)
        form_lay.setSpacing(16)

        # Sous-titre
        subtitle = QLabel("Connectez-vous pour continuer")
        subtitle.setStyleSheet("color: #7F8C8D; font-size: 13px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_lay.addWidget(subtitle)
        form_lay.addSpacing(8)

        # Champ username
        lbl_user = QLabel("Nom d'utilisateur")
        lbl_user.setStyleSheet("font-weight: bold; font-size: 13px; color: #2C3E50;")
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Entrez votre nom d'utilisateur")
        self.input_username.setMinimumHeight(40)
        self.input_username.setStyleSheet("""
            QLineEdit {
                border: 1.5px solid #D5D8DC; border-radius: 7px;
                padding: 8px 12px; font-size: 13px;
            }
            QLineEdit:focus { border: 2px solid #3498DB; }
        """)
        # Bouton connexion
        self.btn_login = QPushButton("Se connecter")
        # ... style existant ...
        form_lay.addWidget(self.btn_login)
        
        # AJOUTER LE LIEN "MOT DE PASSE OUBLIÉ"
        forgot_layout = QHBoxLayout()
        forgot_layout.addStretch()
        
        self.forgot_password_btn = QPushButton("Mot de passe oublié ?")
        self.forgot_password_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #2196F3;
                border: none;
                font-size: 12px;
                text-decoration: underline;
            }
            QPushButton:hover { color: #1976D2; }
        """)
        self.forgot_password_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.forgot_password_btn.clicked.connect(self.open_reset_dialog)
        forgot_layout.addWidget(self.forgot_password_btn)
        
        forgot_layout.addStretch()
        form_lay.addLayout(forgot_layout)

        # Champ password
        lbl_pass = QLabel("Mot de passe")
        lbl_pass.setStyleSheet("font-weight: bold; font-size: 13px; color: #2C3E50;")
        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("Entrez votre mot de passe")
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.setMinimumHeight(40)
        self.input_password.setStyleSheet(self.input_username.styleSheet())
        self.input_password.returnPressed.connect(self.login)

        # Bouton connexion
        self.btn_login = QPushButton("Se connecter")
        self.btn_login.setMinimumHeight(44)
        self.btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_login.setStyleSheet(f"""
            QPushButton {{
                background: {ACCENT}; color: white; border: none;
                border-radius: 7px; font-size: 14px; font-weight: bold;
            }}
            QPushButton:hover  {{ background: #2980B9; }}
            QPushButton:pressed {{ background: #1F618D; }}
        """)
        self.btn_login.clicked.connect(self.login)

        # Ajout des widgets au formulaire
        form_lay.addWidget(lbl_user)
        form_lay.addWidget(self.input_username)
        form_lay.addWidget(lbl_pass)
        form_lay.addWidget(self.input_password)
        form_lay.addSpacing(8)
        form_lay.addWidget(self.btn_login)

        # Aide
        hint = QLabel("Compte par défaut : admin / admin123")
        hint.setStyleSheet("color: #BDC3C7; font-size: 11px;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_lay.addWidget(hint)

        root.addWidget(form_frame)

    def login(self):
        username = self.input_username.text().strip()
        password = self.input_password.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Champs requis",
                "Veuillez renseigner le nom d'utilisateur et le mot de passe."
            )
            return

        # Désactiver le bouton pendant la tentative
        self.btn_login.setEnabled(False)
        self.btn_login.setText("Connexion en cours...")

        # Authentification
        user = self.auth_service.authenticate(username, password)

        if user:
            self.user = user
            self.login_successful.emit(user)
            self.accept()
        else:
            QMessageBox.critical(
                self,
                "Erreur de connexion",
                "Nom d'utilisateur ou mot de passe incorrect."
            )
            self.input_password.clear()
            self.input_password.setFocus()

        # Réactiver le bouton
        self.btn_login.setEnabled(True)
        self.btn_login.setText("Se connecter")
        
    def open_reset_dialog(self):
        """Ouvre le dialogue de réinitialisation de mot de passe"""
        from ui.reset_password_dialog import ResetPasswordDialog
        from services.email_service import EmailService
        
        email_service = EmailService(self.auth_service.db_manager)
        dialog = ResetPasswordDialog(self.auth_service, email_service)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(
                self,
                "Mot de passe réinitialisé",
                "Votre mot de passe a été réinitialisé. Vous pouvez maintenant vous connecter avec votre nouveau mot de passe."
            )