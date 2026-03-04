from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QStackedWidget, QFrame,
                             QMessageBox, QApplication)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QFont
import os
from datetime import datetime

from ui.dashboard import DashboardWidget
from ui.product_management import ProductManagementWidget
from ui.sale_interface import SaleInterfaceWidget
from ui.stock_history import StockHistoryWidget
from ui.user_management import UserManagementWidget
from ui.settings_dialog import SettingsDialog
from services.product_service import ProductService
from services.sale_service import SaleService
from services.backup_service import BackupService

class MainWindow(QMainWindow):
    def __init__(self, db_manager, auth_service, current_user):
        super().__init__()
        self.db_manager = db_manager
        self.auth_service = auth_service
        self.current_user = current_user
        
        self.product_service = ProductService(db_manager)
        self.sale_service = SaleService(db_manager)
        self.backup_service = BackupService(db_manager)
        
        self.setWindowTitle(f"Gestion de Boutique - {current_user.full_name}")
        self.setMinimumSize(1200, 700)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Menu latéral
        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)
        
        # Zone de contenu
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # En-tête
        self.header = self.create_header()
        content_layout.addWidget(self.header)
        
        # Stacked widget pour les différentes pages
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("""
            QStackedWidget {
                background-color: #f5f6fa;
                border: none;
            }
        """)
        content_layout.addWidget(self.stacked_widget)
        
        # Barre d'état
        self.status_bar = self.create_status_bar()
        content_layout.addWidget(self.status_bar)
        
        main_layout.addLayout(content_layout, 1)
        central_widget.setLayout(main_layout)
        
        # Initialiser les pages
        self.init_pages()
        
        # Afficher le dashboard par défaut
        self.show_dashboard()
        
        # Démarrer le timer pour les alertes stock faible
        self.low_stock_timer = QTimer()
        self.low_stock_timer.timeout.connect(self.check_low_stock)
        self.low_stock_timer.start(300000)  # Vérifier toutes les 5 minutes
        
        # Vérification initiale
        QTimer.singleShot(1000, self.check_low_stock)
        
    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            #sidebar {
                background-color: #263238;
                border-right: 1px solid #37474F;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(10, 20, 10, 20)
        
        # Logo / Titre
        title_label = QLabel("GESTION\nBOUTIQUE")
        title_label.setStyleSheet("""
            color: white;
            font-size: 18px;
            font-weight: bold;
            padding: 10px;
            background-color: #2196F3;
            border-radius: 5px;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        layout.addSpacing(20)
        
        # Boutons du menu
        self.btn_dashboard = self.create_menu_button("📊 Tableau de bord", self.show_dashboard)
        layout.addWidget(self.btn_dashboard)
        
        self.btn_products = self.create_menu_button("📦 Produits", self.show_products)
        layout.addWidget(self.btn_products)
        
        self.btn_sales = self.create_menu_button("💰 Ventes", self.show_sales)
        layout.addWidget(self.btn_sales)
        
        self.btn_stock = self.create_menu_button("📋 Historique Stock", self.show_stock_history)
        layout.addWidget(self.btn_stock)
        
        # Boutons réservés à l'admin
        if self.current_user.role == 'Admin':
            layout.addSpacing(10)
            separator = QFrame()
            separator.setFrameShape(QFrame.Shape.HLine)
            separator.setStyleSheet("background-color: #37474F;")
            layout.addWidget(separator)
            layout.addSpacing(10)
            
            self.btn_users = self.create_menu_button("👥 Utilisateurs", self.show_users)
            layout.addWidget(self.btn_users)
            
            self.btn_settings = self.create_menu_button("⚙️ Paramètres", self.show_settings)
            layout.addWidget(self.btn_settings)
        
        layout.addStretch()
        
        # Informations utilisateur
        user_frame = QFrame()
        user_frame.setStyleSheet("""
            background-color: #37474F;
            border-radius: 5px;
            padding: 10px;
        """)
        user_layout = QVBoxLayout()
        user_layout.setSpacing(5)
        
        user_name = QLabel(f"👤 {self.current_user.full_name}")
        user_name.setStyleSheet("color: white; font-weight: bold;")
        user_layout.addWidget(user_name)
        
        user_role = QLabel(f"Rôle: {self.current_user.role}")
        user_role.setStyleSheet("color: #B0BEC5; font-size: 11px;")
        user_layout.addWidget(user_role)
        
        btn_logout = QPushButton("Déconnexion")
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 5px;
                border-radius: 3px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        btn_logout.clicked.connect(self.logout)
        user_layout.addWidget(btn_logout)
        
        user_frame.setLayout(user_layout)
        layout.addWidget(user_frame)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def create_menu_button(self, text, callback):
        button = QPushButton(text)
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #B0BEC5;
                text-align: left;
                padding: 12px 15px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #37474F;
                color: white;
            }
            QPushButton:checked {
                background-color: #2196F3;
                color: white;
            }
        """)
        button.clicked.connect(callback)
        return button
    
    def create_header(self):
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("""
            background-color: white;
            border-bottom: 1px solid #E0E0E0;
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(20, 0, 20, 0)
        
        # Titre de la page
        self.page_title = QLabel("Tableau de bord")
        self.page_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #263238;")
        layout.addWidget(self.page_title)
        
        layout.addStretch()
        
        # Date et heure
        self.datetime_label = QLabel()
        self.datetime_label.setStyleSheet("color: #757575;")
        layout.addWidget(self.datetime_label)
        
        # Mettre à jour l'heure
        self.update_datetime()
        self.datetime_timer = QTimer()
        self.datetime_timer.timeout.connect(self.update_datetime)
        self.datetime_timer.start(1000)
        
        header.setLayout(layout)
        return header
    
    def update_datetime(self):
        now = datetime.now()
        self.datetime_label.setText(now.strftime("%d/%m/%Y %H:%M:%S"))
    
    def create_status_bar(self):
        status_bar = QFrame()
        status_bar.setFixedHeight(30)
        status_bar.setStyleSheet("""
            background-color: white;
            border-top: 1px solid #E0E0E0;
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 0, 10, 0)
        
        # Message de statut
        self.status_message = QLabel("Prêt")
        self.status_message.setStyleSheet("color: #757575; font-size: 11px;")
        layout.addWidget(self.status_message)
        
        layout.addStretch()
        
        # Indicateur de connexion
        self.connection_status = QLabel("🟢 Connecté")
        self.connection_status.setStyleSheet("color: #4CAF50; font-size: 11px;")
        layout.addWidget(self.connection_status)
        
        status_bar.setLayout(layout)
        return status_bar
    
    def init_pages(self):
        # Dashboard
        self.dashboard_widget = DashboardWidget(
            self.db_manager, self.product_service, self.sale_service
        )
        self.stacked_widget.addWidget(self.dashboard_widget)
        
        # Gestion des produits
        self.products_widget = ProductManagementWidget(
            self.db_manager, self.product_service, self.current_user
        )
        self.stacked_widget.addWidget(self.products_widget)
        
        # Interface de vente
        self.sales_widget = SaleInterfaceWidget(
            self.db_manager, self.product_service, self.sale_service, self.current_user
        )
        self.stacked_widget.addWidget(self.sales_widget)
        
        # Historique des stocks
        self.stock_widget = StockHistoryWidget(
            self.db_manager, self.product_service
        )
        self.stacked_widget.addWidget(self.stock_widget)
        
        # Gestion des utilisateurs (admin seulement)
        if self.current_user.role == 'Admin':
            self.users_widget = UserManagementWidget(
                self.db_manager, self.auth_service
            )
            self.stacked_widget.addWidget(self.users_widget)
    
    def show_dashboard(self):
        self.update_button_states(self.btn_dashboard)
        self.page_title.setText("Tableau de bord")
        self.stacked_widget.setCurrentWidget(self.dashboard_widget)
        self.dashboard_widget.refresh_data()
    
    def show_products(self):
        self.update_button_states(self.btn_products)
        self.page_title.setText("Gestion des produits")
        self.stacked_widget.setCurrentWidget(self.products_widget)
        self.products_widget.load_categories()
        self.products_widget.refresh_products()
    
    def show_sales(self):
        self.update_button_states(self.btn_sales)
        self.page_title.setText("Point de vente")
        self.stacked_widget.setCurrentWidget(self.sales_widget)
        self.sales_widget.refresh_products()
    
    def show_stock_history(self):
        self.update_button_states(self.btn_stock)
        self.page_title.setText("Historique des stocks")
        self.stacked_widget.setCurrentWidget(self.stock_widget)
        self.stock_widget.load_data_async()
    
    def show_users(self):
        if self.current_user.role == 'Admin':
            self.update_button_states(self.btn_users)
            self.page_title.setText("Gestion des utilisateurs")
            self.stacked_widget.setCurrentWidget(self.users_widget)
            self.users_widget.refresh_users()
    
    def show_settings(self):
        if self.current_user.role == 'Admin':
            dialog = SettingsDialog(self.db_manager, self)
            dialog.exec()
    
    def update_button_states(self, active_button):
        buttons = [self.btn_dashboard, self.btn_products, self.btn_sales, self.btn_stock]
        if hasattr(self, 'btn_users'):
            buttons.append(self.btn_users)
        
        for button in buttons:
            button.setChecked(button == active_button)
    
    def check_low_stock(self):
        """Vérifie les produits avec stock faible et affiche une notification"""
        try:
            # Récupérer le seuil depuis les paramètres
            threshold = self.db_manager.get_setting('low_stock_threshold', 5)
            
            # Récupérer les produits avec stock faible
            low_stock_products = self.product_service.get_low_stock_products()
            
            if low_stock_products:
                count = len(low_stock_products)
                self.status_message.setText(f"⚠️ {count} produit(s) avec stock faible")
                self.status_message.setStyleSheet("color: #f44336; font-size: 11px; font-weight: bold;")
                
                # Afficher une notification popup (seulement si c'est la première fois ou si changé)
                # Pour éviter les popups répétés, on peut stocker le dernier compte
                if not hasattr(self, '_last_low_stock_count') or self._last_low_stock_count != count:
                    self._last_low_stock_count = count
                    
                    msg = QMessageBox()
                    msg.setIcon(QMessageBox.Icon.Warning)
                    msg.setWindowTitle("Alerte Stock Faible")
                    msg.setText(f"{count} produit(s) ont un stock faible ou nul")
                    
                    details = "Produits concernés:\n"
                    for p in low_stock_products[:5]:  # Limiter à 5 pour la lisibilité
                        details += f"• {p.name}: {p.quantity} unités (seuil: {p.min_stock})\n"
                    if len(low_stock_products) > 5:
                        details += f"... et {len(low_stock_products) - 5} autre(s)"
                    
                    msg.setDetailedText(details)
                    msg.exec()
            else:
                self.status_message.setText("Prêt")
                self.status_message.setStyleSheet("color: #757575; font-size: 11px;")
                self._last_low_stock_count = 0
                
        except Exception as e:
            print(f"Erreur lors de la vérification des stocks faibles: {e}")
            self.status_message.setText("Prêt")
    def logout(self):
        reply = QMessageBox.question(
            self, 'Déconnexion',
            'Êtes-vous sûr de vouloir vous déconnecter ?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            from ui.login_dialog import LoginDialog
            self.login_dialog = LoginDialog(self.auth_service)
            self.login_dialog.login_successful.connect(self.on_relogin)
            self.login_dialog.show()
    
    def on_relogin(self, user):
        self.current_user = user
        self.setWindowTitle(f"Gestion de Boutique - {user.full_name}")
        # Recharger l'interface selon le nouveau rôle
        self.init_pages()
        self.show_dashboard()