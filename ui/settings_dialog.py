from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                             QWidget, QFormLayout, QLineEdit, QSpinBox,
                             QDoubleSpinBox, QPushButton, QLabel, QFileDialog,
                             QMessageBox, QColorDialog, QCheckBox, QTimeEdit)
from PyQt6.QtCore import Qt, QTime
from PyQt6.QtGui import QPixmap, QColor
import os
import shutil

class SettingsDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setWindowTitle("Paramètres de l'application")
        self.setMinimumSize(600, 500)
        self.setModal(True)
        
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Onglets
        tabs = QTabWidget()
        
        # Onglet Général
        general_tab = self.create_general_tab()
        tabs.addTab(general_tab, "🏪 Général")
        
        # Onglet Facture
        invoice_tab = self.create_invoice_tab()
        tabs.addTab(invoice_tab, "📄 Facture")
        
        # Onglet Sauvegarde
        backup_tab = self.create_backup_tab()
        tabs.addTab(backup_tab, "💾 Sauvegarde")
        
        # Onglet Apparence
        appearance_tab = self.create_appearance_tab()
        tabs.addTab(appearance_tab, "🎨 Apparence")
        
        layout.addWidget(tabs)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        layout = QVBoxLayout()
    
        # Onglets
        tabs = QTabWidget()
        
        # Onglets existants
        general_tab = self.create_general_tab()
        tabs.addTab(general_tab, "🏪 Général")
        
        invoice_tab = self.create_invoice_tab()
        tabs.addTab(invoice_tab, "📄 Facture")
        
        # NOUVEL ONGLET EMAIL
        email_tab = self.create_email_tab()
        tabs.addTab(email_tab, "📧 Email")
        
        backup_tab = self.create_backup_tab()
        tabs.addTab(backup_tab, "💾 Sauvegarde")
        
        appearance_tab = self.create_appearance_tab()
        tabs.addTab(appearance_tab, "🎨 Apparence")
        
        layout.addWidget(tabs)
        self.save_button = QPushButton("💾 Enregistrer")
        self.save_button.clicked.connect(self.save_settings)
        self.save_button.setFixedHeight(35)
        buttons_layout.addWidget(self.save_button)
        
        self.cancel_button = QPushButton("✖ Annuler")
        self.cancel_button.clicked.connect(self.reject)
        self.cancel_button.setFixedHeight(35)
        buttons_layout.addWidget(self.cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def create_general_tab(self):
        tab = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # Nom de la boutique
        self.shop_name_edit = QLineEdit()
        self.shop_name_edit.setPlaceholderText("Nom de votre boutique")
        layout.addRow("Nom de la boutique:", self.shop_name_edit)
        
        # Adresse
        self.shop_address_edit = QLineEdit()
        self.shop_address_edit.setPlaceholderText("Adresse complète")
        layout.addRow("Adresse:", self.shop_address_edit)
        
        # Téléphone
        self.shop_phone_edit = QLineEdit()
        self.shop_phone_edit.setPlaceholderText("Téléphone")
        layout.addRow("Téléphone:", self.shop_phone_edit)
        
        # Email
        self.shop_email_edit = QLineEdit()
        self.shop_email_edit.setPlaceholderText("Email")
        layout.addRow("Email:", self.shop_email_edit)
        
        # Devise
        self.currency_edit = QLineEdit()
        self.currency_edit.setPlaceholderText("€")
        self.currency_edit.setMaxLength(3)
        layout.addRow("Devise:", self.currency_edit)
        
        # TVA
        self.tax_rate_spin = QDoubleSpinBox()
        self.tax_rate_spin.setRange(0, 100)
        self.tax_rate_spin.setSuffix(" %")
        self.tax_rate_spin.setDecimals(1)
        layout.addRow("Taux de TVA:", self.tax_rate_spin)
        
        # Seuil stock faible
        self.low_stock_spin = QSpinBox()
        self.low_stock_spin.setRange(1, 100)
        self.low_stock_spin.setSuffix(" unités")
        layout.addRow("Seuil d'alerte stock:", self.low_stock_spin)
        
        tab.setLayout(layout)
        return tab
    
    def create_invoice_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Logo
        logo_group = QWidget()
        logo_layout = QHBoxLayout()
        
        self.logo_label = QLabel()
        self.logo_label.setFixedSize(150, 150)
        self.logo_label.setStyleSheet("border: 1px solid #ccc; background-color: #f5f5f5;")
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_label.setText("Logo")
        logo_layout.addWidget(self.logo_label)
        
        logo_buttons = QVBoxLayout()
        self.select_logo_button = QPushButton("📁 Choisir un logo")
        self.select_logo_button.clicked.connect(self.select_logo)
        logo_buttons.addWidget(self.select_logo_button)
        
        self.remove_logo_button = QPushButton("🗑️ Supprimer le logo")
        self.remove_logo_button.clicked.connect(self.remove_logo)
        logo_buttons.addWidget(self.remove_logo_button)
        
        logo_layout.addLayout(logo_buttons)
        logo_layout.addStretch()
        
        logo_group.setLayout(logo_layout)
        layout.addWidget(logo_group)
        
        # Pied de facture
        layout.addWidget(QLabel("Pied de page de la facture:"))
        self.invoice_footer_edit = QLineEdit()
        self.invoice_footer_edit.setPlaceholderText("Merci de votre visite !")
        layout.addWidget(self.invoice_footer_edit)
        
        layout.addStretch()
        tab.setLayout(layout)
        return tab
    
    def create_backup_tab(self):
        tab = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # Activation sauvegarde auto
        self.backup_enabled_check = QCheckBox("Activer la sauvegarde automatique")
        layout.addRow("", self.backup_enabled_check)
        
        # Heure de sauvegarde
        self.backup_time_edit = QTimeEdit()
        self.backup_time_edit.setTime(QTime(23, 0))
        self.backup_time_edit.setDisplayFormat("HH:mm")
        layout.addRow("Heure de sauvegarde:", self.backup_time_edit)
        
        # Emplacement
        backup_location_layout = QHBoxLayout()
        self.backup_location_label = QLabel("backups/")
        backup_location_layout.addWidget(self.backup_location_label)
        
        self.select_backup_button = QPushButton("📁 Choisir")
        self.select_backup_button.clicked.connect(self.select_backup_location)
        backup_location_layout.addWidget(self.select_backup_button)
        
        layout.addRow("Dossier de sauvegarde:", backup_location_layout)
        
        # Bouton de sauvegarde manuelle
        self.manual_backup_button = QPushButton("💾 Effectuer une sauvegarde maintenant")
        self.manual_backup_button.clicked.connect(self.manual_backup)
        layout.addRow("", self.manual_backup_button)
        
        tab.setLayout(layout)
        return tab
    
    def create_appearance_tab(self):
        tab = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # Couleur du thème
        theme_layout = QHBoxLayout()
        self.theme_color_label = QLabel()
        self.theme_color_label.setFixedSize(50, 25)
        self.theme_color_label.setStyleSheet("border: 1px solid #ccc; border-radius: 3px;")
        
        self.theme_color_value = QLabel("#2196F3")
        
        self.select_color_button = QPushButton("Choisir une couleur")
        self.select_color_button.clicked.connect(self.select_theme_color)
        
        theme_layout.addWidget(self.theme_color_label)
        theme_layout.addWidget(self.theme_color_value)
        theme_layout.addWidget(self.select_color_button)
        theme_layout.addStretch()
        
        layout.addRow("Couleur principale:", theme_layout)
        
        tab.setLayout(layout)
        return tab
    
    def load_settings(self):
        """Charge les paramètres depuis la base de données"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM settings WHERE id = 1")
                row = cursor.fetchone()
                
                if row:
                    self.shop_name_edit.setText(row['shop_name'] or "")
                    self.shop_address_edit.setText(row['shop_address'] or "")
                    self.shop_phone_edit.setText(row['shop_phone'] or "")
                    self.shop_email_edit.setText(row['shop_email'] or "")
                    self.currency_edit.setText(row['currency'] or "€")
                    self.tax_rate_spin.setValue(row['tax_rate'] or 0)
                    self.low_stock_spin.setValue(row['low_stock_threshold'] or 5)
                    
                    # Logo
                    logo_path = row['logo_path']
                    if logo_path and os.path.exists(logo_path):
                        pixmap = QPixmap(logo_path)
                        scaled = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation)
                        self.logo_label.setPixmap(scaled)
                        self.logo_label.setText("")
                        self.current_logo_path = logo_path
                    
                    self.invoice_footer_edit.setText(row['invoice_footer'] or "")
                    
                    # Backup
                    self.backup_enabled_check.setChecked(bool(row['backup_enabled']))
                    if row['backup_time']:
                        time = QTime.fromString(row['backup_time'], "HH:mm")
                        self.backup_time_edit.setTime(time)
                    
                    # Thème
                    theme_color = row['theme_color'] or "#2196F3"
                    self.theme_color_value.setText(theme_color)
                    self.theme_color_label.setStyleSheet(
                        f"border: 1px solid #ccc; border-radius: 3px; background-color: {theme_color};"
                    )
        
        except Exception as e:
            print(f"Erreur chargement paramètres: {e}")
    
    def save_settings(self):
        """Sauvegarde les paramètres dans la base de données"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE settings SET
                        shop_name = ?,
                        shop_address = ?,
                        shop_phone = ?,
                        shop_email = ?,
                        currency = ?,
                        tax_rate = ?,
                        low_stock_threshold = ?,
                        invoice_footer = ?,
                        backup_enabled = ?,
                        backup_time = ?,
                        theme_color = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = 1
                ''', (
                    self.shop_name_edit.text(),
                    self.shop_address_edit.text(),
                    self.shop_phone_edit.text(),
                    self.shop_email_edit.text(),
                    self.currency_edit.text(),
                    self.tax_rate_spin.value(),
                    self.low_stock_spin.value(),
                    self.invoice_footer_edit.text(),
                    1 if self.backup_enabled_check.isChecked() else 0,
                    self.backup_time_edit.time().toString("HH:mm"),
                    self.theme_color_value.text()
                ))
            
            QMessageBox.information(self, "Succès", "Paramètres enregistrés avec succès")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la sauvegarde: {e}")
    
    def select_logo(self):
        """Sélectionne un logo pour la boutique"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choisir un logo", "", 
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            # Copier le logo dans le dossier assets
            import shutil
            import os
            
            # Créer le dossier assets s'il n'existe pas
            if not os.path.exists("assets"):
                os.makedirs("assets")
            
            # Générer un nom de fichier unique
            ext = os.path.splitext(file_path)[1]
            new_logo_path = f"assets/logo_custom{ext}"
            
            # Copier le fichier
            shutil.copy2(file_path, new_logo_path)
            
            # Afficher le logo
            pixmap = QPixmap(new_logo_path)
            scaled = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                  Qt.TransformationMode.SmoothTransformation)
            self.logo_label.setPixmap(scaled)
            self.logo_label.setText("")
            
            # Mettre à jour le chemin dans la base de données
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE settings SET logo_path = ? WHERE id = 1
                ''', (new_logo_path,))
    
    def remove_logo(self):
        """Supprime le logo actuel"""
        self.logo_label.setPixmap(QPixmap())
        self.logo_label.setText("Logo")
        self.logo_label.setStyleSheet("border: 1px solid #ccc; background-color: #f5f5f5;")
        
        # Mettre à jour le chemin dans la base de données
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE settings SET logo_path = NULL WHERE id = 1
            ''')
    
    def select_backup_location(self):
        """Sélectionne le dossier de sauvegarde"""
        folder_path = QFileDialog.getExistingDirectory(
            self, "Choisir le dossier de sauvegarde"
        )
        
        if folder_path:
            self.backup_location_label.setText(folder_path)
    
    def manual_backup(self):
        """Effectue une sauvegarde manuelle"""
        from services.backup_service import BackupService
        
        backup_service = BackupService(self.db_manager)
        success, result = backup_service.create_backup()
        
        if success:
            QMessageBox.information(self, "Succès", f"Sauvegarde créée avec succès:\n{result}")
        else:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la sauvegarde:\n{result}")
    
    def select_theme_color(self):
        """Sélectionne la couleur du thème"""
        color = QColorDialog.getColor()
        
        if color.isValid():
            color_hex = color.name()
            self.theme_color_value.setText(color_hex)
            self.theme_color_label.setStyleSheet(
                f"border: 1px solid #ccc; border-radius: 3px; background-color: {color_hex};"
            )
    def create_email_tab(self):
        """Crée l'onglet de configuration email"""
        tab = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # Serveur SMTP
        self.smtp_server = QLineEdit()
        self.smtp_server.setPlaceholderText("smtp.gmail.com")
        layout.addRow("Serveur SMTP:", self.smtp_server)
        
        # Port
        self.smtp_port = QLineEdit()
        self.smtp_port.setPlaceholderText("587")
        layout.addRow("Port:", self.smtp_port)
        
        # Email expéditeur
        self.sender_email = QLineEdit()
        self.sender_email.setPlaceholderText("oumartom45@email.com")
        layout.addRow("Email expéditeur:", self.sender_email)
        
        # Mot de passe d'application
        self.sender_password = QLineEdit()
        self.sender_password.setPlaceholderText("mbsn szgh vpqf tgko")
        self.sender_password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("Mot de passe:", self.sender_password)
        
        # Note explicative
        note = QLabel(
            "📝 Pour Gmail, utilisez un mot de passe d'application.\n"
            "Activez la double authentification puis créez un mot de passe d'application."
        )
        note.setStyleSheet("color: #666; font-size: 11px; padding: 10px; background-color: #f5f5f5; border-radius: 5px;")
        note.setWordWrap(True)
        layout.addRow("", note)
        
        # Bouton de test
        test_btn = QPushButton("📧 Tester la configuration")
        test_btn.clicked.connect(self.test_email_config)
        layout.addRow("", test_btn)
        
        tab.setLayout(layout)
        return tab

    def test_email_config(self):
        """Teste la configuration email"""
        from services.email_service import EmailService
        
        # Sauvegarder temporairement
        email_service = EmailService(self.db_manager)
        email_service.configure(
            self.smtp_server.text(),
            int(self.smtp_port.text() or 587),
            self.sender_email.text(),
            self.sender_password.text()
        )
        
        # Tester avec un email à soi-même
        success, message = email_service.send_reset_code(self.sender_email.text())
        
        if success:
            QMessageBox.information(self, "Test réussi", "Email de test envoyé avec succès !")
        else:
            QMessageBox.critical(self, "Erreur", f"Échec de l'envoi: {message}")

    # Dans load_settings(), ajoutez le chargement des paramètres email
    def load_settings(self):
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM settings WHERE id = 1")
                row = cursor.fetchone()
                
                if row:
                    # ... chargement existant ...
                    
                    # Chargement email
                    self.smtp_server.setText(row['smtp_server'] or "smtp.gmail.com")
                    self.smtp_port.setText(str(row['smtp_port'] or "587"))
                    self.sender_email.setText(row['sender_email'] or "")
                    self.sender_password.setText(row['sender_password'] or "")
        except Exception as e:
            print(f"Erreur chargement: {e}")

    # Dans save_settings(), ajoutez la sauvegarde des paramètres email
    def save_settings(self):
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE settings SET
                        shop_name = ?,
                        shop_address = ?,
                        shop_phone = ?,
                        shop_email = ?,
                        currency = ?,
                        tax_rate = ?,
                        low_stock_threshold = ?,
                        invoice_footer = ?,
                        backup_enabled = ?,
                        backup_time = ?,
                        theme_color = ?,
                        smtp_server = ?,
                        smtp_port = ?,
                        sender_email = ?,
                        sender_password = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = 1
                ''', (
                    self.shop_name_edit.text(),
                    self.shop_address_edit.text(),
                    self.shop_phone_edit.text(),
                    self.shop_email_edit.text(),
                    self.currency_edit.text(),
                    self.tax_rate_spin.value(),
                    self.low_stock_spin.value(),
                    self.invoice_footer_edit.text(),
                    1 if self.backup_enabled_check.isChecked() else 0,
                    self.backup_time_edit.time().toString("HH:mm"),
                    self.theme_color_value.text(),
                    self.smtp_server.text(),
                    int(self.smtp_port.text() or 587),
                    self.sender_email.text(),
                    self.sender_password.text()
                ))
            
            QMessageBox.information(self, "Succès", "Paramètres enregistrés avec succès")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur: {e}")