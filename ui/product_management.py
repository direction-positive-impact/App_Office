from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QLineEdit, QComboBox, QLabel, QMessageBox,
                             QDialog, QFormLayout, QSpinBox, QDoubleSpinBox,
                             QTextEdit, QCheckBox, QGroupBox, QTabWidget,
                             QSplitter, QFrame, QToolButton)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QIcon, QAction
from datetime import datetime

class ProductManagementWidget(QWidget):
    def __init__(self, db_manager, product_service, current_user):
        super().__init__()
        self.db_manager = db_manager
        self.product_service = product_service
        self.current_user = current_user
        
        # Initialiser les attributs qui seront créés dans setup_ui
        self.restock_category = None
        self.restock_table = None
        
        self.setup_ui()
        self.load_categories()
        self.refresh_products()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        
        # En-tête avec titre et actions rapides
        header_layout = QHBoxLayout()
        
        title = QLabel("📦 Gestion des produits et catégories")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Bouton d'export (visible pour tous)
        self.export_btn = QPushButton("📤 Exporter")
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 15px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #45a049; }
        """)
        self.export_btn.clicked.connect(self.export_products)
        header_layout.addWidget(self.export_btn)
        
        main_layout.addLayout(header_layout)
        
        # Splitter pour séparer catégories et produits
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Panneau gauche : Catégories
        categories_panel = self.create_categories_panel()
        splitter.addWidget(categories_panel)
        
        # Panneau droit : Produits avec onglets
        products_panel = self.create_products_panel()
        splitter.addWidget(products_panel)
        
        # Définir les proportions (30% - 70%)
        splitter.setSizes([300, 700])
        
        main_layout.addWidget(splitter)
    
    def create_categories_panel(self):
        """Crée le panneau de gestion des catégories"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 10, 0)
        
        # Titre
        title = QLabel("📑 Catégories")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Barre d'outils des catégories (Admin seulement)
        if self.current_user.role == 'Admin':
            cat_toolbar = QHBoxLayout()
            
            self.add_category_btn = QPushButton("➕ Nouvelle catégorie")
            self.add_category_btn.clicked.connect(self.add_category)
            self.add_category_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    padding: 8px;
                    border-radius: 5px;
                }
                QPushButton:hover { background-color: #1976D2; }
            """)
            cat_toolbar.addWidget(self.add_category_btn)
            
            self.edit_category_btn = QPushButton("✏️ Modifier")
            self.edit_category_btn.clicked.connect(self.edit_category)
            self.edit_category_btn.setEnabled(False)
            self.edit_category_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FF9800;
                    color: white;
                    padding: 8px;
                    border-radius: 5px;
                }
                QPushButton:hover { background-color: #F57C00; }
                QPushButton:disabled { background-color: #ccc; }
            """)
            cat_toolbar.addWidget(self.edit_category_btn)
            
            self.delete_category_btn = QPushButton("🗑️ Supprimer")
            self.delete_category_btn.clicked.connect(self.delete_category)
            self.delete_category_btn.setEnabled(False)
            self.delete_category_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    padding: 8px;
                    border-radius: 5px;
                }
                QPushButton:hover { background-color: #d32f2f; }
                QPushButton:disabled { background-color: #ccc; }
            """)
            cat_toolbar.addWidget(self.delete_category_btn)
            
            layout.addLayout(cat_toolbar)
        
        # Liste des catégories
        self.categories_table = QTableWidget()
        self.categories_table.setColumnCount(3)
        self.categories_table.setHorizontalHeaderLabels(["ID", "Nom", "Description"])
        self.categories_table.setColumnHidden(0, True)  # Cacher l'ID
        self.categories_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.categories_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.categories_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.categories_table.setAlternatingRowColors(True)
        self.categories_table.itemSelectionChanged.connect(self.on_category_selected)
        
        layout.addWidget(self.categories_table)
        
        # Statistiques des catégories
        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #f5f5f5; border-radius: 5px; padding: 10px;")
        stats_layout = QHBoxLayout(stats_frame)
        
        self.cat_count_label = QLabel("Total: 0 catégories")
        self.cat_count_label.setStyleSheet("font-weight: bold; color: #2196F3;")
        stats_layout.addWidget(self.cat_count_label)
        
        stats_layout.addStretch()
        
        self.cat_products_label = QLabel("0 produits")
        self.cat_products_label.setStyleSheet("color: #666;")
        stats_layout.addWidget(self.cat_products_label)
        
        layout.addWidget(stats_frame)
        
        return panel
    
    def create_products_panel(self):
        """Crée le panneau de gestion des produits avec onglets"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 0, 0, 0)
        
        # Onglets
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #e0e0e0;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #f5f5f5;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #2196F3;
                color: white;
            }
            QTabBar::tab:hover:!selected {
                background-color: #e0e0e0;
            }
        """)
        
        # Onglet 1 : Liste des produits
        self.products_tab = self.create_products_list_tab()
        self.tab_widget.addTab(self.products_tab, "📋 Liste des produits")
        
        # Onglet 2 : Stock faible
        self.low_stock_tab = self.create_low_stock_tab()
        self.tab_widget.addTab(self.low_stock_tab, "⚠️ Stock faible")
        
        # Onglet 3 : Réapprovisionnement (Admin seulement)
        if self.current_user.role == 'Admin':
            self.restock_tab = self.create_restock_tab()
            self.tab_widget.addTab(self.restock_tab, "📦 Réapprovisionnement")
        
        # Onglet 4 : Historique des mouvements
        self.history_tab = self.create_history_tab()
        self.tab_widget.addTab(self.history_tab, "📜 Historique")
        
        layout.addWidget(self.tab_widget)
        
        return panel
    
    def create_products_list_tab(self):
        """Crée l'onglet de liste des produits"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Barre de recherche et filtres
        filters_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Rechercher un produit (code, nom, catégorie...)")
        self.search_input.textChanged.connect(self.search_products)
        self.search_input.setMinimumHeight(35)
        filters_layout.addWidget(self.search_input)
        
        self.category_filter = QComboBox()
        self.category_filter.addItem("Toutes les catégories", None)
        self.category_filter.currentIndexChanged.connect(self.search_products)
        self.category_filter.setMinimumWidth(200)
        filters_layout.addWidget(self.category_filter)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("Tous les statuts", None)
        self.status_filter.addItem("Actifs", 1)
        self.status_filter.addItem("Inactifs", 0)
        self.status_filter.currentIndexChanged.connect(self.search_products)
        self.status_filter.setMinimumWidth(150)
        filters_layout.addWidget(self.status_filter)
        
        layout.addLayout(filters_layout)
        
        # Barre d'outils des produits (avec permissions)
        toolbar = QHBoxLayout()
        
        # Admin peut ajouter/modifier/supprimer
        if self.current_user.role == 'Admin':
            self.add_product_btn = QPushButton("➕ Nouveau produit")
            self.add_product_btn.clicked.connect(self.add_product)
            self.add_product_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    padding: 8px 15px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #1976D2; }
            """)
            toolbar.addWidget(self.add_product_btn)
            
            self.edit_product_btn = QPushButton("✏️ Modifier")
            self.edit_product_btn.clicked.connect(self.edit_product)
            self.edit_product_btn.setEnabled(False)
            self.edit_product_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FF9800;
                    color: white;
                    padding: 8px 15px;
                    border-radius: 5px;
                }
                QPushButton:hover { background-color: #F57C00; }
                QPushButton:disabled { background-color: #ccc; }
            """)
            toolbar.addWidget(self.edit_product_btn)
            
            self.delete_product_btn = QPushButton("🗑️ Supprimer")
            self.delete_product_btn.clicked.connect(self.delete_product)
            self.delete_product_btn.setEnabled(False)
            self.delete_product_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    padding: 8px 15px;
                    border-radius: 5px;
                }
                QPushButton:hover { background-color: #d32f2f; }
                QPushButton:disabled { background-color: #ccc; }
            """)
            toolbar.addWidget(self.delete_product_btn)
        
        # Employé peut seulement voir et réapprovisionner (avec permission limitée)
        else:
            self.restock_simple_btn = QPushButton("📦 Signaler réapprovisionnement")
            self.restock_simple_btn.clicked.connect(self.simple_restock)
            self.restock_simple_btn.setEnabled(False)
            self.restock_simple_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    padding: 8px 15px;
                    border-radius: 5px;
                }
                QPushButton:hover { background-color: #45a049; }
                QPushButton:disabled { background-color: #ccc; }
            """)
            toolbar.addWidget(self.restock_simple_btn)
        
        toolbar.addStretch()
        
        # Compteur de produits
        self.products_count_label = QLabel("0 produits")
        self.products_count_label.setStyleSheet("font-weight: bold; color: #2196F3;")
        toolbar.addWidget(self.products_count_label)
        
        layout.addLayout(toolbar)
        
        # Tableau des produits
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(9)
        self.products_table.setHorizontalHeaderLabels([
            "Code", "Nom", "Catégorie", "Prix", "Stock", 
            "Stock min", "Statut", "Dernière modif", "ID"
        ])
        
        # Configuration des colonnes
        header = self.products_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        
        # Cacher la colonne ID
        self.products_table.setColumnHidden(8, True)
        
        self.products_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.products_table.setAlternatingRowColors(True)
        self.products_table.itemSelectionChanged.connect(self.on_product_selected)
        
        layout.addWidget(self.products_table)
        
        return tab
    
    def create_low_stock_tab(self):
        """Crée l'onglet des produits en stock faible"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # En-tête
        header = QLabel("⚠️ Produits avec stock faible")
        header.setStyleSheet("font-size: 16px; font-weight: bold; color: #f44336; padding: 10px 0;")
        layout.addWidget(header)
        
        # Tableau des produits en stock faible
        self.low_stock_table = QTableWidget()
        self.low_stock_table.setColumnCount(5)
        self.low_stock_table.setHorizontalHeaderLabels(["Code", "Produit", "Stock", "Seuil", "Action"])
        self.low_stock_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.low_stock_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.low_stock_table)
        
        # Bouton de réapprovisionnement rapide
        if self.current_user.role == 'Admin':
            self.bulk_restock_btn = QPushButton("📦 Réapprovisionner tous")
            self.bulk_restock_btn.clicked.connect(self.bulk_restock)
            self.bulk_restock_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    padding: 10px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #45a049; }
            """)
            layout.addWidget(self.bulk_restock_btn)
        
        return tab
    
    def create_restock_tab(self):
        """Crée l'onglet de réapprovisionnement (Admin seulement)"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # En-tête
        header = QLabel("📦 Réapprovisionnement en lot")
        header.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50; padding: 10px 0;")
        layout.addWidget(header)
        
        # Sélection de catégorie
        cat_layout = QHBoxLayout()
        cat_layout.addWidget(QLabel("Catégorie:"))
        
        self.restock_category = QComboBox()
        self.restock_category.addItem("Toutes les catégories", None)
        cat_layout.addWidget(self.restock_category)
        
        cat_layout.addStretch()
        layout.addLayout(cat_layout)
        
        # Tableau des produits à réapprovisionner
        self.restock_table = QTableWidget()
        self.restock_table.setColumnCount(4)
        self.restock_table.setHorizontalHeaderLabels(["Produit", "Stock actuel", "Quantité à ajouter", "Action"])
        self.restock_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.restock_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.restock_table)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        
        self.apply_restock_btn = QPushButton("✅ Appliquer les réapprovisionnements")
        self.apply_restock_btn.clicked.connect(self.apply_restock)
        self.apply_restock_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #45a049; }
        """)
        buttons_layout.addWidget(self.apply_restock_btn)
        
        buttons_layout.addStretch()
        
        self.reset_restock_btn = QPushButton("Réinitialiser")
        self.reset_restock_btn.clicked.connect(self.load_restock_table)
        buttons_layout.addWidget(self.reset_restock_btn)
        
        layout.addLayout(buttons_layout)
        
        return tab
    
    def create_history_tab(self):
        """Crée l'onglet d'historique des mouvements"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Filtres
        filters_layout = QHBoxLayout()
        
        filters_layout.addWidget(QLabel("Produit:"))
        self.history_product_filter = QComboBox()
        self.history_product_filter.addItem("Tous les produits", None)
        self.history_product_filter.currentIndexChanged.connect(self.load_history)
        filters_layout.addWidget(self.history_product_filter)
        
        filters_layout.addWidget(QLabel("Type:"))
        self.history_type_filter = QComboBox()
        self.history_type_filter.addItem("Tous", None)
        self.history_type_filter.addItem("Vente", "Vente")
        self.history_type_filter.addItem("Réapprovisionnement", "Réapprovisionnement")
        self.history_type_filter.addItem("Correction", "Correction")
        self.history_type_filter.currentIndexChanged.connect(self.load_history)
        filters_layout.addWidget(self.history_type_filter)
        
        filters_layout.addStretch()
        
        self.refresh_history_btn = QPushButton("🔄 Rafraîchir")
        self.refresh_history_btn.clicked.connect(self.load_history)
        filters_layout.addWidget(self.refresh_history_btn)
        
        layout.addLayout(filters_layout)
        
        # Tableau d'historique
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            "Date", "Produit", "Type", "Quantité", "Stock avant", "Stock après", "Utilisateur"
        ])
        self.history_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.history_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.history_table)
        
        return tab
    
    def load_categories(self):
        """Charge les catégories"""
        categories = self.product_service.get_categories()
        
        # Mettre à jour la table des catégories
        self.categories_table.setRowCount(len(categories))
        
        for i, cat in enumerate(categories):
            self.categories_table.setItem(i, 0, QTableWidgetItem(str(cat.id)))
            self.categories_table.setItem(i, 1, QTableWidgetItem(cat.name))
            self.categories_table.setItem(i, 2, QTableWidgetItem(cat.description or ""))
        
        self.cat_count_label.setText(f"Total: {len(categories)} catégories")
        
        # Mettre à jour le filtre de catégorie principal
        self.category_filter.clear()
        self.category_filter.addItem("Toutes les catégories", None)
        for cat in categories:
            self.category_filter.addItem(cat.name, cat.id)
        
        # Mettre à jour le filtre d'historique
        self.history_product_filter.clear()
        self.history_product_filter.addItem("Tous les produits", None)
        
        # Mettre à jour le filtre de réapprovisionnement UNIQUEMENT pour l'admin
        if self.current_user.role == 'Admin' and hasattr(self, 'restock_category') and self.restock_category is not None:
            self.restock_category.clear()
            self.restock_category.addItem("Toutes les catégories", None)
            for cat in categories:
                self.restock_category.addItem(cat.name, cat.id)
        
        # Compter les produits par catégorie
        products = self.product_service.get_all_products(include_inactive=True)
        total_products = len(products)
        self.cat_products_label.setText(f"{total_products} produits")
    
    def refresh_products(self):
        """Rafraîchit la liste des produits"""
        self.search_products()
        self.load_low_stock()
        
        # Charger la table de réapprovisionnement seulement pour l'admin
        if self.current_user.role == 'Admin' and hasattr(self, 'restock_table') and self.restock_table is not None:
            self.load_restock_table()
        
        self.load_history()
    
    def search_products(self):
        """Recherche et affiche les produits"""
        search_text = self.search_input.text().lower()
        category_id = self.category_filter.currentData()
        status = self.status_filter.currentData()
        
        products = self.product_service.get_all_products(include_inactive=True)
        
        # Filtrage
        filtered = []
        for product in products:
            if category_id and product.category_id != category_id:
                continue
            
            if status is not None and product.is_active != bool(status):
                continue
            
            if search_text:
                fields = [
                    product.code.lower(),
                    product.name.lower(),
                    product.category_name.lower() if product.category_name else ''
                ]
                if not any(search_text in f for f in fields):
                    continue
            
            filtered.append(product)
        
        self.display_products(filtered)
        self.products_count_label.setText(f"{len(filtered)} produits")
        
        # Mettre à jour le filtre de la combo historique
        self.history_product_filter.clear()
        self.history_product_filter.addItem("Tous les produits", None)
        for p in products:
            self.history_product_filter.addItem(f"{p.name} ({p.code})", p.id)
    
    def display_products(self, products):
        """Affiche les produits dans le tableau"""
        self.products_table.setRowCount(len(products))
        
        for i, product in enumerate(products):
            # Code
            code_item = QTableWidgetItem(product.code)
            code_item.setData(Qt.ItemDataRole.UserRole, product.id)
            
            # Nom
            name_item = QTableWidgetItem(product.name)
            
            # Catégorie
            cat_item = QTableWidgetItem(product.category_name or "Non catégorisé")
            
            # Prix
            price_item = QTableWidgetItem(f"{product.unit_price:.2f} €")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Stock
            stock_item = QTableWidgetItem(str(product.quantity))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if product.quantity <= 0:
                stock_item.setBackground(QColor('#ffcdd2'))
            elif product.quantity <= product.min_stock:
                stock_item.setBackground(QColor('#fff9c4'))
            
            # Stock min
            min_stock_item = QTableWidgetItem(str(product.min_stock))
            min_stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Statut
            status_text = "Actif" if product.is_active else "Inactif"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setForeground(QColor('#4CAF50') if product.is_active else QColor('#f44336'))
            
            # Dernière modification
            updated_item = QTableWidgetItem(str(product.updated_at)[:16] if product.updated_at else "")
            
            # ID caché
            id_item = QTableWidgetItem(str(product.id))
            
            self.products_table.setItem(i, 0, code_item)
            self.products_table.setItem(i, 1, name_item)
            self.products_table.setItem(i, 2, cat_item)
            self.products_table.setItem(i, 3, price_item)
            self.products_table.setItem(i, 4, stock_item)
            self.products_table.setItem(i, 5, min_stock_item)
            self.products_table.setItem(i, 6, status_item)
            self.products_table.setItem(i, 7, updated_item)
            self.products_table.setItem(i, 8, id_item)
    
    def load_low_stock(self):
        """Charge les produits en stock faible"""
        products = self.product_service.get_low_stock_products()
        
        self.low_stock_table.setRowCount(len(products))
        
        for i, product in enumerate(products):
            self.low_stock_table.setItem(i, 0, QTableWidgetItem(product.code))
            self.low_stock_table.setItem(i, 1, QTableWidgetItem(product.name))
            
            stock_item = QTableWidgetItem(str(product.quantity))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            stock_item.setBackground(QColor('#ffcdd2'))
            self.low_stock_table.setItem(i, 2, stock_item)
            
            threshold_item = QTableWidgetItem(str(product.min_stock))
            threshold_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.low_stock_table.setItem(i, 3, threshold_item)
            
            # Bouton d'action
            action_btn = QPushButton("📦 Réapprovisionner")
            action_btn.clicked.connect(lambda checked, p=product: self.quick_restock(p))
            self.low_stock_table.setCellWidget(i, 4, action_btn)
    
    def load_restock_table(self):
        """Charge la table de réapprovisionnement (Admin seulement)"""
        if not hasattr(self, 'restock_table') or self.restock_table is None:
            return
        
        category_id = None
        if hasattr(self, 'restock_category') and self.restock_category is not None:
            category_id = self.restock_category.currentData()
        
        products = self.product_service.get_all_products()
        
        if category_id:
            products = [p for p in products if p.category_id == category_id]
        
        self.restock_table.setRowCount(len(products))
        
        for i, product in enumerate(products):
            self.restock_table.setItem(i, 0, QTableWidgetItem(product.name))
            
            stock_item = QTableWidgetItem(str(product.quantity))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.restock_table.setItem(i, 1, stock_item)
            
            # SpinBox pour la quantité
            spin_box = QSpinBox()
            spin_box.setRange(0, 1000)
            spin_box.setValue(10)
            spin_box.setSuffix(" unités")
            self.restock_table.setCellWidget(i, 2, spin_box)
            
            # Bouton pour sélectionner
            check_btn = QPushButton("✅ Sélectionner")
            check_btn.clicked.connect(lambda checked, row=i: self.toggle_restock_selection(row))
            self.restock_table.setCellWidget(i, 3, check_btn)
    
    def load_history(self):
        """Charge l'historique des mouvements"""
        product_id = self.history_product_filter.currentData()
        movement_type = self.history_type_filter.currentData()
        
        movements = self.product_service.get_stock_history(product_id)
        
        # Filtrer par type
        if movement_type:
            movements = [m for m in movements if m.movement_type == movement_type]
        
        self.history_table.setRowCount(len(movements))
        
        colors = {
            'Vente': QColor('#ffcdd2'),
            'Réapprovisionnement': QColor('#c8e6c9'),
            'Correction': QColor('#fff9c4')
        }
        
        for i, m in enumerate(movements):
            # Date
            date_str = m.created_at[:16] if m.created_at else ""
            date_item = QTableWidgetItem(date_str)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Produit
            product_item = QTableWidgetItem(m.product_name or f"ID: {m.product_id}")
            
            # Type
            type_item = QTableWidgetItem(m.movement_type)
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if m.movement_type in colors:
                type_item.setBackground(colors[m.movement_type])
                product_item.setBackground(colors[m.movement_type])
            
            # Quantité
            qty_item = QTableWidgetItem(str(abs(m.quantity)))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Avant/Après
            before_item = QTableWidgetItem(str(m.previous_quantity))
            before_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            after_item = QTableWidgetItem(str(m.new_quantity))
            after_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Utilisateur
            user_item = QTableWidgetItem(m.user_name or f"ID: {m.user_id}")
            
            self.history_table.setItem(i, 0, date_item)
            self.history_table.setItem(i, 1, product_item)
            self.history_table.setItem(i, 2, type_item)
            self.history_table.setItem(i, 3, qty_item)
            self.history_table.setItem(i, 4, before_item)
            self.history_table.setItem(i, 5, after_item)
            self.history_table.setItem(i, 6, user_item)
    
    def on_category_selected(self):
        """Quand une catégorie est sélectionnée"""
        has_selection = len(self.categories_table.selectedItems()) > 0
        if self.current_user.role == 'Admin':
            if hasattr(self, 'edit_category_btn'):
                self.edit_category_btn.setEnabled(has_selection)
            if hasattr(self, 'delete_category_btn'):
                self.delete_category_btn.setEnabled(has_selection)
    
    def on_product_selected(self):
        """Quand un produit est sélectionné"""
        has_selection = len(self.products_table.selectedItems()) > 0
        
        if self.current_user.role == 'Admin':
            if hasattr(self, 'edit_product_btn'):
                self.edit_product_btn.setEnabled(has_selection)
            if hasattr(self, 'delete_product_btn'):
                self.delete_product_btn.setEnabled(has_selection)
        else:
            if hasattr(self, 'restock_simple_btn'):
                self.restock_simple_btn.setEnabled(has_selection)
    
    def get_selected_category_id(self):
        """Récupère l'ID de la catégorie sélectionnée"""
        selected = self.categories_table.selectedItems()
        if selected:
            row = selected[0].row()
            id_item = self.categories_table.item(row, 0)
            return int(id_item.text())
        return None
    
    def get_selected_product_id(self):
        """Récupère l'ID du produit sélectionné"""
        selected = self.products_table.selectedItems()
        if selected:
            row = selected[0].row()
            id_item = self.products_table.item(row, 8)
            return int(id_item.text())
        return None
    
    # ========== ACTIONS SUR LES CATÉGORIES (Admin seulement) ==========
    
    def add_category(self):
        """Ajoute une nouvelle catégorie"""
        dialog = CategoryDialog(self.product_service)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_categories()
            QMessageBox.information(self, "Succès", "Catégorie ajoutée avec succès")
    
    def edit_category(self):
        """Modifie une catégorie"""
        category_id = self.get_selected_category_id()
        if category_id:
            categories = self.product_service.get_categories()
            category = next((c for c in categories if c.id == category_id), None)
            
            if category:
                dialog = CategoryDialog(self.product_service, category)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    self.load_categories()
                    QMessageBox.information(self, "Succès", "Catégorie modifiée avec succès")
    
    def delete_category(self):
        """Supprime une catégorie"""
        category_id = self.get_selected_category_id()
        if category_id:
            reply = QMessageBox.question(
                self, 'Confirmation',
                'Êtes-vous sûr de vouloir supprimer cette catégorie ?\n'
                'Les produits de cette catégorie seront déplacés vers "Non catégorisé".',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Implémenter la suppression
                QMessageBox.information(self, "Info", "Fonctionnalité à implémenter")
    
    # ========== ACTIONS SUR LES PRODUITS ==========
    
    def add_product(self):
        """Ajoute un nouveau produit (Admin seulement)"""
        if self.current_user.role != 'Admin':
            QMessageBox.warning(self, "Accès refusé", "Seul l'administrateur peut ajouter des produits")
            return
        
        dialog = ProductDialog(self.product_service, self.current_user.id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_products()
            QMessageBox.information(self, "Succès", "Produit ajouté avec succès")
    
    def edit_product(self):
        """Modifie un produit (Admin seulement)"""
        if self.current_user.role != 'Admin':
            return
        
        product_id = self.get_selected_product_id()
        if product_id:
            product = self.product_service.get_product_by_id(product_id)
            if product:
                dialog = ProductDialog(self.product_service, self.current_user.id, product)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    self.refresh_products()
                    QMessageBox.information(self, "Succès", "Produit modifié avec succès")
    
    def delete_product(self):
        """Supprime un produit (Admin seulement)"""
        if self.current_user.role != 'Admin':
            return
        
        product_id = self.get_selected_product_id()
        if product_id:
            reply = QMessageBox.question(
                self, 'Confirmation',
                'Êtes-vous sûr de vouloir supprimer ce produit ?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                if self.product_service.delete_product(product_id, self.current_user.id):
                    self.refresh_products()
                    QMessageBox.information(self, "Succès", "Produit supprimé avec succès")
                else:
                    QMessageBox.critical(self, "Erreur", "Impossible de supprimer le produit")
    
    def simple_restock(self):
        """Réapprovisionnement simple pour les employés"""
        product_id = self.get_selected_product_id()
        if product_id:
            product = self.product_service.get_product_by_id(product_id)
            if product:
                dialog = SimpleRestockDialog(self.product_service, product, self.current_user.id)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    self.refresh_products()
                    QMessageBox.information(self, "Succès", "Réapprovisionnement enregistré")
    
    def quick_restock(self, product):
        """Réapprovisionnement rapide depuis l'onglet stock faible"""
        dialog = SimpleRestockDialog(self.product_service, product, self.current_user.id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_products()
    
    def bulk_restock(self):
        """Réapprovisionnement en lot (Admin seulement)"""
        QMessageBox.information(self, "Info", "Fonctionnalité à implémenter")
    
    def apply_restock(self):
        """Applique les réapprovisionnements"""
        QMessageBox.information(self, "Info", "Fonctionnalité à implémenter")
    
    def toggle_restock_selection(self, row):
        """Sélectionne/désélectionne un produit pour réapprovisionnement"""
        pass
    
    def export_products(self):
        """Exporte les produits en Excel"""
        from services.export_service import ExportService
        
        reply = QMessageBox.question(
            self, 'Confirmation',
            'Exporter la liste des produits ?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            export_service = ExportService(self.db_manager)
            success, result = export_service.export_products()
            
            if success:
                QMessageBox.information(self, "Succès", f"Export réussi !\nFichier: {result}")
            else:
                QMessageBox.critical(self, "Erreur", f"Erreur: {result}")


class CategoryDialog(QDialog):
    def __init__(self, product_service, category=None):
        super().__init__()
        self.product_service = product_service
        self.category = category
        
        self.setWindowTitle("Catégorie" if not category else "Modifier catégorie")
        self.setFixedWidth(400)
        
        self.setup_ui()
        if category:
            self.load_data()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        form.setSpacing(15)
        
        # Nom
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Nom de la catégorie")
        form.addRow("Nom *:", self.name_edit)
        
        # Description
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Description (optionnelle)")
        self.desc_edit.setMaximumHeight(80)
        form.addRow("Description:", self.desc_edit)
        
        layout.addLayout(form)
        
        # Boutons
        buttons = QHBoxLayout()
        
        self.save_btn = QPushButton("Enregistrer")
        self.save_btn.clicked.connect(self.save)
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        buttons.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("Annuler")
        self.cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons)
    
    def load_data(self):
        self.name_edit.setText(self.category.name)
        self.desc_edit.setText(self.category.description or "")
    
    def save(self):
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Erreur", "Le nom est obligatoire")
            return
        
        if self.category:
            # Modification
            self.category.name = name
            self.category.description = self.desc_edit.toPlainText()
            # Implémenter la mise à jour
            self.accept()
        else:
            # Création
            self.product_service.create_category(name, self.desc_edit.toPlainText())
            self.accept()


class ProductDialog(QDialog):
    def __init__(self, product_service, user_id, product=None):
        super().__init__()
        self.product_service = product_service
        self.user_id = user_id
        self.product = product
        
        self.setWindowTitle("Ajouter un produit" if not product else "Modifier un produit")
        self.setMinimumWidth(500)
        
        self.setup_ui()
        self.load_categories()
        
        if product:
            self.load_product_data()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        form.setSpacing(15)
        
        # Code
        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("Laisser vide pour auto-génération")
        form.addRow("Code:", self.code_edit)
        
        # Nom
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Nom du produit")
        form.addRow("Nom *:", self.name_edit)
        
        # Catégorie
        self.category_combo = QComboBox()
        form.addRow("Catégorie:", self.category_combo)
        
        # Description
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(80)
        form.addRow("Description:", self.desc_edit)
        
        # Prix
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 999999.99)
        self.price_spin.setSuffix(" €")
        self.price_spin.setDecimals(2)
        form.addRow("Prix *:", self.price_spin)
        
        # Stock initial
        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(0, 999999)
        form.addRow("Stock initial:", self.stock_spin)
        
        # Stock minimum
        self.min_stock_spin = QSpinBox()
        self.min_stock_spin.setRange(0, 999)
        self.min_stock_spin.setValue(5)
        form.addRow("Seuil d'alerte:", self.min_stock_spin)
        
        # Statut
        self.active_check = QCheckBox("Produit actif")
        self.active_check.setChecked(True)
        form.addRow("", self.active_check)
        
        layout.addLayout(form)
        
        # Boutons
        buttons = QHBoxLayout()
        
        self.save_btn = QPushButton("Enregistrer")
        self.save_btn.clicked.connect(self.save)
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        buttons.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("Annuler")
        self.cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons)
    
    def load_categories(self):
        categories = self.product_service.get_categories()
        self.category_combo.clear()
        self.category_combo.addItem("Sans catégorie", None)
        for cat in categories:
            self.category_combo.addItem(cat.name, cat.id)
    
    def load_product_data(self):
        self.code_edit.setText(self.product.code)
        self.code_edit.setEnabled(False)
        self.name_edit.setText(self.product.name)
        
        index = self.category_combo.findData(self.product.category_id)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)
        
        self.desc_edit.setText(self.product.description or "")
        self.price_spin.setValue(self.product.unit_price)
        self.stock_spin.setValue(self.product.quantity)
        self.min_stock_spin.setValue(self.product.min_stock)
        self.active_check.setChecked(self.product.is_active)
    
    def save(self):
        from database.models import Product
        
        if not self.name_edit.text():
            QMessageBox.warning(self, "Erreur", "Le nom est obligatoire")
            return
        
        if self.price_spin.value() <= 0:
            QMessageBox.warning(self, "Erreur", "Le prix doit être > 0")
            return
        
        product = Product(
            id=self.product.id if self.product else None,
            code=self.code_edit.text(),
            name=self.name_edit.text(),
            category_id=self.category_combo.currentData(),
            description=self.desc_edit.toPlainText(),
            unit_price=self.price_spin.value(),
            quantity=self.stock_spin.value(),
            min_stock=self.min_stock_spin.value(),
            is_active=self.active_check.isChecked()
        )
        
        if self.product:
            success = self.product_service.update_product(product, self.user_id)
        else:
            success = self.product_service.create_product(product, self.user_id)
        
        if success:
            self.accept()
        else:
            QMessageBox.critical(self, "Erreur", "Erreur lors de la sauvegarde")


class SimpleRestockDialog(QDialog):
    """Dialogue de réapprovisionnement simple pour les employés"""
    
    def __init__(self, product_service, product, user_id):
        super().__init__()
        self.product_service = product_service
        self.product = product
        self.user_id = user_id
        
        self.setWindowTitle(f"Réapprovisionnement - {product.name}")
        self.setFixedWidth(400)
        
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Informations produit
        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #f5f5f5; border-radius: 5px; padding: 10px;")
        info_layout = QFormLayout(info_frame)
        
        info_layout.addRow("Produit:", QLabel(self.product.name))
        info_layout.addRow("Stock actuel:", QLabel(str(self.product.quantity)))
        info_layout.addRow("Code:", QLabel(self.product.code))
        
        layout.addWidget(info_frame)
        
        # Quantité à ajouter
        form = QFormLayout()
        form.setSpacing(15)
        
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 1000)
        self.quantity_spin.setValue(10)
        self.quantity_spin.setSuffix(" unités")
        form.addRow("Quantité à ajouter:", self.quantity_spin)
        
        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText("Note (optionnelle)")
        form.addRow("Note:", self.note_edit)
        
        layout.addLayout(form)
        
        # Boutons
        buttons = QHBoxLayout()
        
        self.save_btn = QPushButton("✅ Confirmer")
        self.save_btn.clicked.connect(self.save)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #45a049; }
        """)
        buttons.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("Annuler")
        self.cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons)
    
    def save(self):
        quantity = self.quantity_spin.value()
        
        success = self.product_service.update_stock(
            self.product.id,
            quantity,
            self.user_id,
            'Réapprovisionnement',
            self.note_edit.text()
        )
        
        if success:
            QMessageBox.information(
                self, 
                "Succès", 
                f"{quantity} unités ajoutées au stock de {self.product.name}"
            )
            self.accept()
        else:
            QMessageBox.critical(self, "Erreur", "Erreur lors du réapprovisionnement")
# from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
#                              QTableWidget, QTableWidgetItem, QHeaderView,
#                              QLineEdit, QComboBox, QLabel, QMessageBox,
#                              QDialog, QFormLayout, QSpinBox, QDoubleSpinBox,
#                              QTextEdit, QCheckBox, QGroupBox)
# from PyQt6.QtCore import Qt, QTimer
# from PyQt6.QtGui import QColor
# from database.models import Product

# class ProductManagementWidget(QWidget):
#     def __init__(self, db_manager, product_service, current_user):
#         super().__init__()
#         self.db_manager = db_manager
#         self.product_service = product_service
#         self.current_user = current_user
        
#         self.setup_ui()
#         self.refresh_data()
        
#         # Recherche en temps réel
#         self.search_timer = QTimer()
#         self.search_timer.setSingleShot(True)
#         self.search_timer.timeout.connect(self.search_products)
    
#     def setup_ui(self):
#         layout = QVBoxLayout()
#         layout.setSpacing(20)
        
#         # Barre d'outils
#         toolbar = QHBoxLayout()
        
#         # Recherche
#         self.search_input = QLineEdit()
#         self.search_input.setPlaceholderText("Rechercher un produit (code, nom, catégorie...)")
#         self.search_input.textChanged.connect(self.on_search_changed)
#         self.search_input.setFixedHeight(35)
#         toolbar.addWidget(self.search_input)
        
#         # Filtre catégorie
#         self.category_filter = QComboBox()
#         self.category_filter.addItem("Toutes les catégories", None)
#         self.category_filter.currentIndexChanged.connect(self.search_products)
#         self.category_filter.setFixedWidth(200)
#         toolbar.addWidget(self.category_filter)
        
#         toolbar.addStretch()
        
#         # Boutons d'action
#         if self.current_user.role == 'Admin' or self.current_user.role == 'Employé':
#             self.add_button = QPushButton("➕ Ajouter")
#             self.add_button.clicked.connect(self.add_product)
#             self.add_button.setFixedHeight(35)
#             toolbar.addWidget(self.add_button)
            
#             self.edit_button = QPushButton("✏️ Modifier")
#             self.edit_button.clicked.connect(self.edit_product)
#             self.edit_button.setFixedHeight(35)
#             self.edit_button.setEnabled(False)
#             toolbar.addWidget(self.edit_button)
            
#             self.delete_button = QPushButton("🗑️ Supprimer")
#             self.delete_button.clicked.connect(self.delete_product)
#             self.delete_button.setFixedHeight(35)
#             self.delete_button.setEnabled(False)
#             toolbar.addWidget(self.delete_button)
            
#             # BOUTON EXPORT PRODUITS (AJOUTÉ)
#             self.export_button = QPushButton("📤 Export Excel")
#             self.export_button.clicked.connect(self.export_products)
#             self.export_button.setFixedHeight(35)
#             self.export_button.setStyleSheet("""
#                 QPushButton {
#                     background-color: #4CAF50;
#                     color: white;
#                     font-weight: bold;
#                     border-radius: 4px;
#                     padding: 5px 10px;
#                 }
#                 QPushButton:hover {
#                     background-color: #45a049;
#                 }
#             """)
#             toolbar.addWidget(self.export_button)
        
#         layout.addLayout(toolbar)
        
#         # Tableau des produits
#         self.products_table = QTableWidget()
#         self.products_table.setColumnCount(9)
#         self.products_table.setHorizontalHeaderLabels([
#             "Code", "Nom", "Catégorie", "Prix unitaire", 
#             "Stock", "Stock min", "Statut", "Dernière modif", "ID"
#         ])
        
#         # Configuration des colonnes
#         header = self.products_table.horizontalHeader()
#         header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
#         header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
#         header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        
#         # Cacher la colonne ID
#         self.products_table.setColumnHidden(8, True)
        
#         self.products_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
#         self.products_table.setAlternatingRowColors(True)
#         self.products_table.itemSelectionChanged.connect(self.on_selection_changed)
        
#         layout.addWidget(self.products_table)
        
#         self.setLayout(layout)
    
#     def on_search_changed(self):
#         """Déclenche la recherche après un délai"""
#         self.search_timer.start(300)  # 300ms de délai
    
#     def refresh_data(self):
#         """Rafraîchit la liste des produits et des catégories"""
#         self.load_categories()
#         self.search_products()
    
#     def load_categories(self):
#         """Charge les catégories dans le filtre"""
#         categories = self.product_service.get_categories()
        
#         self.category_filter.clear()
#         self.category_filter.addItem("Toutes les catégories", None)
        
#         for cat in categories:
#             self.category_filter.addItem(cat.name, cat.id)
    
#     def search_products(self):
#         """Recherche et affiche les produits"""
#         search_text = self.search_input.text().lower()
#         category_id = self.category_filter.currentData()
        
#         products = self.product_service.get_all_products(include_inactive=True)
        
#         # Filtrage
#         filtered_products = []
#         for product in products:
#             # Filtre catégorie
#             if category_id and product.category_id != category_id:
#                 continue
            
#             # Filtre recherche textuelle
#             if search_text:
#                 search_fields = [
#                     product.code.lower(),
#                     product.name.lower(),
#                     product.category_name.lower() if product.category_name else '',
#                     str(product.unit_price)
#                 ]
#                 if not any(search_text in field for field in search_fields):
#                     continue
            
#             filtered_products.append(product)
        
#         self.display_products(filtered_products)
    
#     def display_products(self, products):
#         """Affiche les produits dans le tableau"""
#         self.products_table.setRowCount(len(products))
        
#         for i, product in enumerate(products):
#             # Code
#             code_item = QTableWidgetItem(product.code)
#             code_item.setData(Qt.ItemDataRole.UserRole, product.id)
            
#             # Nom
#             name_item = QTableWidgetItem(product.name)
            
#             # Catégorie
#             cat_item = QTableWidgetItem(product.category_name or "Non catégorisé")
            
#             # Prix
#             price_item = QTableWidgetItem(f"{product.unit_price:.2f} €")
#             price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
#             # Stock
#             stock_item = QTableWidgetItem(str(product.quantity))
#             stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
#             # Colorer le stock
#             if product.quantity <= 0:
#                 stock_item.setBackground(QColor('#ffcdd2'))  # Rouge clair
#             elif product.quantity <= product.min_stock:
#                 stock_item.setBackground(QColor('#fff9c4'))  # Jaune clair
            
#             # Stock min
#             min_stock_item = QTableWidgetItem(str(product.min_stock))
#             min_stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
#             # Statut
#             status_text = "Actif" if product.is_active else "Inactif"
#             status_item = QTableWidgetItem(status_text)
#             status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
#             if product.is_active:
#                 status_item.setForeground(QColor('#4CAF50'))
#             else:
#                 status_item.setForeground(QColor('#f44336'))
            
#             # Dernière modification
#             updated_item = QTableWidgetItem(str(product.updated_at)[:16] if product.updated_at else "")
            
#             # ID caché
#             id_item = QTableWidgetItem(str(product.id))
            
#             self.products_table.setItem(i, 0, code_item)
#             self.products_table.setItem(i, 1, name_item)
#             self.products_table.setItem(i, 2, cat_item)
#             self.products_table.setItem(i, 3, price_item)
#             self.products_table.setItem(i, 4, stock_item)
#             self.products_table.setItem(i, 5, min_stock_item)
#             self.products_table.setItem(i, 6, status_item)
#             self.products_table.setItem(i, 7, updated_item)
#             self.products_table.setItem(i, 8, id_item)
    
#     def on_selection_changed(self):
#         """Active/désactive les boutons selon la sélection"""
#         has_selection = len(self.products_table.selectedItems()) > 0
#         self.edit_button.setEnabled(has_selection)
#         self.delete_button.setEnabled(has_selection)
    
#     def get_selected_product_id(self):
#         """Récupère l'ID du produit sélectionné"""
#         selected_rows = set()
#         for item in self.products_table.selectedItems():
#             selected_rows.add(item.row())
        
#         if selected_rows:
#             row = selected_rows.pop()
#             id_item = self.products_table.item(row, 8)
#             return int(id_item.text())
#         return None
    
#     def add_product(self):
#         """Ouvre le dialogue d'ajout de produit"""
#         dialog = ProductDialog(self.product_service, self.current_user.id)
#         if dialog.exec() == QDialog.DialogCode.Accepted:
#             self.refresh_data()
#             QMessageBox.information(self, "Succès", "Produit ajouté avec succès")
    
#     def edit_product(self):
#         """Ouvre le dialogue d'édition de produit"""
#         product_id = self.get_selected_product_id()
#         if product_id:
#             product = self.product_service.get_product_by_id(product_id)
#             if product:
#                 dialog = ProductDialog(self.product_service, self.current_user.id, product)
#                 if dialog.exec() == QDialog.DialogCode.Accepted:
#                     self.refresh_data()
#                     QMessageBox.information(self, "Succès", "Produit modifié avec succès")
    
#     def delete_product(self):
#         """Supprime le produit sélectionné"""
#         product_id = self.get_selected_product_id()
#         if product_id:
#             reply = QMessageBox.question(
#                 self, 'Confirmation',
#                 'Êtes-vous sûr de vouloir supprimer ce produit ?',
#                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
#             )
            
#             if reply == QMessageBox.StandardButton.Yes:
#                 if self.product_service.delete_product(product_id, self.current_user.id):
#                     self.refresh_data()
#                     QMessageBox.information(self, "Succès", "Produit supprimé avec succès")
#                 else:
#                     QMessageBox.critical(self, "Erreur", "Impossible de supprimer le produit")
    
#     # NOUVELLE MÉTHODE D'EXPORT
#     def export_products(self):
#         """Exporte les produits en Excel"""
#         try:
#             from services.export_service import ExportService
            
#             reply = QMessageBox.question(
#                 self, 'Confirmation',
#                 'Voulez-vous exporter la liste complète des produits en Excel ?',
#                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
#             )
            
#             if reply == QMessageBox.StandardButton.Yes:
#                 export_service = ExportService(self.db_manager)
#                 success, result = export_service.export_products()
                
#                 if success:
#                     QMessageBox.information(
#                         self, 
#                         "✅ Export réussi", 
#                         f"Les produits ont été exportés avec succès !\n\n📁 Fichier: {result}"
#                     )
#                 else:
#                     QMessageBox.critical(
#                         self, 
#                         "❌ Erreur d'export", 
#                         f"Impossible d'exporter: {result}"
#                     )
#         except Exception as e:
#             QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export: {str(e)}")


# class ProductDialog(QDialog):
#     def __init__(self, product_service, user_id, product=None):
#         super().__init__()
#         self.product_service = product_service
#         self.user_id = user_id
#         self.product = product
        
#         self.setWindowTitle("Ajouter un produit" if not product else "Modifier un produit")
#         self.setMinimumWidth(500)
        
#         self.setup_ui()
        
#         if product:
#             self.load_product_data()
    
#     def setup_ui(self):
#         layout = QVBoxLayout()
        
#         # Formulaire
#         form_layout = QFormLayout()
#         form_layout.setSpacing(15)
        
#         # Code
#         self.code_edit = QLineEdit()
#         self.code_edit.setPlaceholderText("Laisser vide pour génération automatique")
#         form_layout.addRow("Code produit:", self.code_edit)
        
#         # Nom
#         self.name_edit = QLineEdit()
#         self.name_edit.setPlaceholderText("Nom du produit")
#         form_layout.addRow("Nom *:", self.name_edit)
        
#         # Catégorie
#         self.category_combo = QComboBox()
#         self.load_categories()
#         form_layout.addRow("Catégorie:", self.category_combo)
        
#         # Description
#         self.description_edit = QTextEdit()
#         self.description_edit.setMaximumHeight(80)
#         form_layout.addRow("Description:", self.description_edit)
        
#         # Prix unitaire
#         self.price_spin = QDoubleSpinBox()
#         self.price_spin.setRange(0, 999999.99)
#         self.price_spin.setSuffix(" €")
#         self.price_spin.setDecimals(2)
#         form_layout.addRow("Prix unitaire *:", self.price_spin)
        
#         # Stock initial
#         self.stock_spin = QSpinBox()
#         self.stock_spin.setRange(0, 999999)
#         form_layout.addRow("Stock initial:", self.stock_spin)
        
#         # Stock minimum pour alerte
#         self.min_stock_spin = QSpinBox()
#         self.min_stock_spin.setRange(0, 999)
#         self.min_stock_spin.setValue(5)
#         form_layout.addRow("Stock minimum d'alerte:", self.min_stock_spin)
        
#         # Statut actif/inactif
#         self.active_check = QCheckBox("Produit actif")
#         self.active_check.setChecked(True)
#         form_layout.addRow("", self.active_check)
        
#         layout.addLayout(form_layout)
        
#         # Note pour les champs obligatoires
#         note_label = QLabel("* Champs obligatoires")
#         note_label.setStyleSheet("color: #757575; font-size: 11px;")
#         layout.addWidget(note_label)
        
#         # Boutons
#         buttons_layout = QHBoxLayout()
        
#         self.save_button = QPushButton("Enregistrer")
#         self.save_button.clicked.connect(self.save_product)
#         self.save_button.setFixedHeight(35)
#         buttons_layout.addWidget(self.save_button)
        
#         self.cancel_button = QPushButton("Annuler")
#         self.cancel_button.clicked.connect(self.reject)
#         self.cancel_button.setFixedHeight(35)
#         buttons_layout.addWidget(self.cancel_button)
        
#         layout.addLayout(buttons_layout)
        
#         self.setLayout(layout)
    
#     def load_categories(self):
#         """Charge les catégories dans la combo"""
#         categories = self.product_service.get_categories()
        
#         self.category_combo.clear()
#         self.category_combo.addItem("Sans catégorie", None)
        
#         for cat in categories:
#             self.category_combo.addItem(cat.name, cat.id)
    
#     def load_product_data(self):
#         """Charge les données du produit à modifier"""
#         self.code_edit.setText(self.product.code)
#         self.code_edit.setEnabled(False)  # Ne pas modifier le code
        
#         self.name_edit.setText(self.product.name)
        
#         # Sélectionner la catégorie
#         index = self.category_combo.findData(self.product.category_id)
#         if index >= 0:
#             self.category_combo.setCurrentIndex(index)
        
#         self.description_edit.setText(self.product.description or "")
#         self.price_spin.setValue(self.product.unit_price)
#         self.stock_spin.setValue(self.product.quantity)
#         self.min_stock_spin.setValue(self.product.min_stock)
#         self.active_check.setChecked(self.product.is_active)
    
#     def save_product(self):
#         """Sauvegarde le produit"""
#         # Validation
#         if not self.name_edit.text():
#             QMessageBox.warning(self, "Validation", "Le nom du produit est obligatoire")
#             return
        
#         if self.price_spin.value() <= 0:
#             QMessageBox.warning(self, "Validation", "Le prix doit être supérieur à 0")
#             return
        
#         # Création de l'objet Product
#         product = Product(
#             id=self.product.id if self.product else None,
#             code=self.code_edit.text(),
#             name=self.name_edit.text(),
#             category_id=self.category_combo.currentData(),
#             description=self.description_edit.toPlainText(),
#             unit_price=self.price_spin.value(),
#             quantity=self.stock_spin.value(),
#             min_stock=self.min_stock_spin.value(),
#             is_active=self.active_check.isChecked()
#         )
        
#         # Sauvegarde
#         success = False
#         if self.product:  # Modification
#             success = self.product_service.update_product(product, self.user_id)
#         else:  # Création
#             success = self.product_service.create_product(product, self.user_id)
        
#         if success:
#             self.accept()
#         else:
#             QMessageBox.critical(self, "Erreur", "Une erreur est survenue lors de la sauvegarde")