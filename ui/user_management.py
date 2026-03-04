from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QLabel, QDialog, QFormLayout, QLineEdit,
                             QComboBox, QCheckBox, QMessageBox, QGroupBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from database.models import User

class UserManagementWidget(QWidget):
    def __init__(self, db_manager, auth_service):
        super().__init__()
        self.db_manager = db_manager
        self.auth_service = auth_service
        
        self.setup_ui()
        self.refresh_users()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        
        # Titre
        title = QLabel("👥 Gestion des utilisateurs")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #263238;")
        main_layout.addWidget(title)
        
        # Barre d'outils
        toolbar = QHBoxLayout()
        
        self.add_button = QPushButton("➕ Nouvel utilisateur")
        self.add_button.clicked.connect(self.add_user)
        self.add_button.setFixedHeight(35)
        toolbar.addWidget(self.add_button)
        
        self.edit_button = QPushButton("✏️ Modifier")
        self.edit_button.clicked.connect(self.edit_user)
        self.edit_button.setFixedHeight(35)
        self.edit_button.setEnabled(False)
        toolbar.addWidget(self.edit_button)
        
        self.delete_button = QPushButton("🗑️ Supprimer")
        self.delete_button.clicked.connect(self.delete_user)
        self.delete_button.setFixedHeight(35)
        self.delete_button.setEnabled(False)
        toolbar.addWidget(self.delete_button)
        
        toolbar.addStretch()
        
        # Bouton rafraîchir
        self.refresh_button = QPushButton("🔄 Rafraîchir")
        self.refresh_button.clicked.connect(self.refresh_users)
        self.refresh_button.setFixedHeight(35)
        toolbar.addWidget(self.refresh_button)
        
        main_layout.addLayout(toolbar)
        
        # Tableau des utilisateurs
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Nom d'utilisateur", "Nom complet", "Rôle", 
            "Email", "Statut", "Dernière connexion"
        ])
        
        # Configuration des colonnes
        header = self.users_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        
        self.users_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.itemSelectionChanged.connect(self.on_selection_changed)
        
        main_layout.addWidget(self.users_table)
        
        self.setLayout(main_layout)
    
    def refresh_users(self):
        """Rafraîchit la liste des utilisateurs"""
        users = self.auth_service.get_all_users()
        self.display_users(users)
    
    def display_users(self, users):
        """Affiche les utilisateurs dans le tableau"""
        self.users_table.setRowCount(len(users))
        
        for i, user in enumerate(users):
            # ID
            id_item = QTableWidgetItem(str(user.id))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Nom d'utilisateur
            username_item = QTableWidgetItem(user.username)
            
            # Nom complet
            name_item = QTableWidgetItem(user.full_name or "")
            
            # Rôle
            role_item = QTableWidgetItem(user.role)
            role_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Email
            email_item = QTableWidgetItem(user.email or "")
            
            # Statut
            status_text = "Actif" if user.is_active else "Inactif"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if user.is_active:
                status_item.setForeground(QColor('#4CAF50'))
            else:
                status_item.setForeground(QColor('#f44336'))
            
            # Dernière connexion
            last_login = ""
            if user.last_login:
                if isinstance(user.last_login, str):
                    last_login = user.last_login[:16]
                else:
                    last_login = user.last_login.strftime('%d/%m/%Y %H:%M')
            
            last_login_item = QTableWidgetItem(last_login)
            last_login_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            self.users_table.setItem(i, 0, id_item)
            self.users_table.setItem(i, 1, username_item)
            self.users_table.setItem(i, 2, name_item)
            self.users_table.setItem(i, 3, role_item)
            self.users_table.setItem(i, 4, email_item)
            self.users_table.setItem(i, 5, status_item)
            self.users_table.setItem(i, 6, last_login_item)
    
    def on_selection_changed(self):
        """Active/désactive les boutons selon la sélection"""
        has_selection = len(self.users_table.selectedItems()) > 0
        self.edit_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)
    
    def get_selected_user_id(self):
        """Récupère l'ID de l'utilisateur sélectionné"""
        selected_rows = set()
        for item in self.users_table.selectedItems():
            selected_rows.add(item.row())
        
        if selected_rows:
            row = selected_rows.pop()
            id_item = self.users_table.item(row, 0)
            return int(id_item.text())
        return None
    
    def add_user(self):
        """Ouvre le dialogue d'ajout d'utilisateur"""
        dialog = UserDialog(self.auth_service)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_users()
            QMessageBox.information(self, "Succès", "Utilisateur ajouté avec succès")
    
    def edit_user(self):
        """Ouvre le dialogue d'édition d'utilisateur"""
        user_id = self.get_selected_user_id()
        if user_id:
            users = self.auth_service.get_all_users()
            user = next((u for u in users if u.id == user_id), None)
            
            if user:
                dialog = UserDialog(self.auth_service, user)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    self.refresh_users()
                    QMessageBox.information(self, "Succès", "Utilisateur modifié avec succès")
    
    def delete_user(self):
        """Supprime l'utilisateur sélectionné"""
        user_id = self.get_selected_user_id()
        if user_id:
            # Vérifier si c'est le dernier admin
            users = self.auth_service.get_all_users()
            admins = [u for u in users if u.role == 'Admin' and u.is_active]
            
            current_user = next((u for u in users if u.id == user_id), None)
            
            if current_user and current_user.role == 'Admin' and len(admins) <= 1:
                QMessageBox.warning(
                    self, "Attention", 
                    "Impossible de supprimer le dernier administrateur actif"
                )
                return
            
            reply = QMessageBox.question(
                self, 'Confirmation',
                f'Êtes-vous sûr de vouloir supprimer l\'utilisateur "{current_user.username}" ?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                if self.auth_service.delete_user(user_id):
                    self.refresh_users()
                    QMessageBox.information(self, "Succès", "Utilisateur supprimé avec succès")
                else:
                    QMessageBox.critical(self, "Erreur", "Impossible de supprimer l'utilisateur")


class UserDialog(QDialog):
    def __init__(self, auth_service, user=None):
        super().__init__()
        self.auth_service = auth_service
        self.user = user
        
        self.setWindowTitle("Ajouter un utilisateur" if not user else "Modifier un utilisateur")
        self.setFixedWidth(450)
        self.setModal(True)
        
        self.setup_ui()
        
        if user:
            self.load_user_data()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Formulaire
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Nom d'utilisateur
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("Nom d'utilisateur unique")
        form_layout.addRow("Nom d'utilisateur *:", self.username_edit)
        
        # Mot de passe (uniquement pour nouveau ou si changement)
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Laisser vide pour ne pas changer" if self.user else "Mot de passe")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Mot de passe:", self.password_edit)
        
        # Confirmation mot de passe
        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setPlaceholderText("Confirmer le mot de passe")
        self.confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Confirmer:", self.confirm_password_edit)
        
        # Nom complet
        self.fullname_edit = QLineEdit()
        self.fullname_edit.setPlaceholderText("Nom et prénom")
        form_layout.addRow("Nom complet:", self.fullname_edit)
        
        # Email
        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("email@exemple.com")
        form_layout.addRow("Email:", self.email_edit)
        
        # Rôle
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Employé", "Admin"])
        form_layout.addRow("Rôle *:", self.role_combo)
        
        # Statut actif
        self.active_check = QCheckBox("Compte actif")
        self.active_check.setChecked(True)
        form_layout.addRow("", self.active_check)
        
        layout.addLayout(form_layout)
        
        # Note pour les champs obligatoires
        note_label = QLabel("* Champs obligatoires")
        note_label.setStyleSheet("color: #757575; font-size: 11px;")
        layout.addWidget(note_label)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        
        self.save_button = QPushButton("Enregistrer")
        self.save_button.clicked.connect(self.save_user)
        self.save_button.setFixedHeight(35)
        buttons_layout.addWidget(self.save_button)
        
        self.cancel_button = QPushButton("Annuler")
        self.cancel_button.clicked.connect(self.reject)
        self.cancel_button.setFixedHeight(35)
        buttons_layout.addWidget(self.cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_user_data(self):
        """Charge les données de l'utilisateur à modifier"""
        self.username_edit.setText(self.user.username)
        self.username_edit.setEnabled(False)  # Ne pas modifier le nom d'utilisateur
        
        self.fullname_edit.setText(self.user.full_name or "")
        self.email_edit.setText(self.user.email or "")
        
        index = self.role_combo.findText(self.user.role)
        if index >= 0:
            self.role_combo.setCurrentIndex(index)
        
        self.active_check.setChecked(self.user.is_active)
        
        # Rendre le mot de passe optionnel pour la modification
        self.password_edit.setPlaceholderText("Laisser vide pour conserver l'actuel")
        self.confirm_password_edit.setPlaceholderText("Laisser vide pour conserver l'actuel")
    
    def save_user(self):
        """Sauvegarde l'utilisateur"""
        # Validation
        username = self.username_edit.text().strip()
        if not username:
            QMessageBox.warning(self, "Validation", "Le nom d'utilisateur est obligatoire")
            return
        
        password = self.password_edit.text()
        confirm_password = self.confirm_password_edit.text()
        
        # Vérification du mot de passe pour un nouvel utilisateur
        if not self.user and not password:
            QMessageBox.warning(self, "Validation", "Le mot de passe est obligatoire pour un nouvel utilisateur")
            return
        
        # Vérification de la confirmation du mot de passe
        if password and password != confirm_password:
            QMessageBox.warning(self, "Validation", "Les mots de passe ne correspondent pas")
            return
        
        # Création de l'objet User
        user = User(
            id=self.user.id if self.user else None,
            username=username,
            full_name=self.fullname_edit.text().strip(),
            email=self.email_edit.text().strip(),
            role=self.role_combo.currentText(),
            is_active=self.active_check.isChecked()
        )
        
        # Sauvegarde
        success = False
        if self.user:  # Modification
            success = self.auth_service.update_user(user, password if password else None)
        else:  # Création
            success = self.auth_service.create_user(user, password)
        
        if success:
            self.accept()
        else:
            QMessageBox.critical(
                self, "Erreur", 
                "Une erreur est survenue lors de la sauvegarde.\n"
                "Le nom d'utilisateur existe peut-être déjà."
            )