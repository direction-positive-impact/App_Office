from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QFrame, QScrollArea, QTableWidget,
                             QTableWidgetItem, QHeaderView, QPushButton,
                             QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from datetime import datetime, timedelta
import os

class DashboardWidget(QWidget):
    def __init__(self, db_manager, product_service, sale_service):
        super().__init__()
        self.db_manager = db_manager
        self.product_service = product_service
        self.sale_service = sale_service
        
        self.setup_ui()
        self.refresh_data()
        
        # Timer pour rafraîchissement automatique (toutes les 5 minutes)
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_data)
        self.refresh_timer.start(300000)
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Zone de scroll pour le dashboard
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)
        
        # Titre
        title = QLabel("Tableau de bord")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #263238;")
        scroll_layout.addWidget(title)
        
        # Cartes de statistiques
        self.cards_layout = QGridLayout()
        self.cards_layout.setSpacing(15)
        self.create_stat_cards()
        scroll_layout.addLayout(self.cards_layout)
        
        # Section Top produits
        top_products_frame = self.create_top_products_section()
        scroll_layout.addWidget(top_products_frame)
        
        # Produits en stock faible
        self.low_stock_frame = self.create_low_stock_table()
        scroll_layout.addWidget(self.low_stock_frame)
        
        # Bouton d'export rapide
        export_btn = QPushButton("📊 Exporter le rapport du jour")
        export_btn.clicked.connect(self.export_daily_report)
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        scroll_layout.addWidget(export_btn)
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        self.setLayout(layout)
    
    def create_stat_cards(self):
        # Style des cartes
        card_style = """
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 15px;
                border: 1px solid #e0e0e0;
            }
            QLabel[class="title"] {
                color: #757575;
                font-size: 14px;
            }
            QLabel[class="value"] {
                color: #2196F3;
                font-size: 28px;
                font-weight: bold;
            }
            QLabel[class="icon"] {
                font-size: 32px;
            }
        """
        
        # Définition des cartes
        cards = [
            {"title": "Total Produits", "icon": "📦", "value": 0, "row": 0, "col": 0},
            {"title": "Total Ventes", "icon": "💰", "value": 0, "row": 0, "col": 1},
            {"title": "Revenu du jour", "icon": "💵", "value": 0, "row": 0, "col": 2},
            {"title": "Revenu total", "icon": "📊", "value": 0, "row": 0, "col": 3},
            {"title": "Stock faible", "icon": "⚠️", "value": 0, "row": 1, "col": 0},
            {"title": "Catégories", "icon": "📑", "value": 0, "row": 1, "col": 1},
            {"title": "Employés", "icon": "👥", "value": 0, "row": 1, "col": 2},
            {"title": "Produits actifs", "icon": "✅", "value": 0, "row": 1, "col": 3}
        ]
        
        self.stat_labels = {}
        
        for card in cards:
            frame = QFrame()
            frame.setStyleSheet(card_style)
            
            layout = QHBoxLayout()
            layout.setSpacing(10)
            
            # Icône
            icon_label = QLabel(card["icon"])
            icon_label.setProperty("class", "icon")
            layout.addWidget(icon_label)
            
            # Texte
            text_layout = QVBoxLayout()
            
            title_label = QLabel(card["title"])
            title_label.setProperty("class", "title")
            text_layout.addWidget(title_label)
            
            value_label = QLabel(str(card["value"]))
            value_label.setProperty("class", "value")
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
            text_layout.addWidget(value_label)
            
            layout.addLayout(text_layout)
            frame.setLayout(layout)
            
            self.cards_layout.addWidget(frame, card["row"], card["col"])
            self.stat_labels[card["title"]] = value_label
    
    def create_top_products_section(self):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 15px;
                border: 1px solid #e0e0e0;
            }
        """)
        
        layout = QVBoxLayout()
        
        title_label = QLabel("🏆 Top 5 produits les plus vendus")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #FF9800; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Tableau des top produits
        self.top_products_table = QTableWidget()
        self.top_products_table.setColumnCount(3)
        self.top_products_table.setHorizontalHeaderLabels(["Produit", "Quantité vendue", "Chiffre d'affaires"])
        self.top_products_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.top_products_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.top_products_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.top_products_table)
        frame.setLayout(layout)
        
        return frame
    
    def create_low_stock_table(self):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 15px;
                border: 1px solid #e0e0e0;
            }
        """)
        
        layout = QVBoxLayout()
        
        title_label = QLabel("⚠️ Produits avec stock faible")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #f44336; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Tableau des produits en stock faible
        self.low_stock_table = QTableWidget()
        self.low_stock_table.setColumnCount(4)
        self.low_stock_table.setHorizontalHeaderLabels(["Code", "Produit", "Stock actuel", "Seuil min"])
        self.low_stock_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.low_stock_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.low_stock_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.low_stock_table)
        frame.setLayout(layout)
        
        return frame
    
    def refresh_data(self):
        """Rafraîchit toutes les données du dashboard"""
        try:
            self.update_stat_cards()
            self.update_top_products()
            self.update_low_stock_table()
        except Exception as e:
            print(f"Erreur lors du rafraîchissement du dashboard: {e}")
    
    def update_stat_cards(self):
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total produits actifs
            cursor.execute("SELECT COUNT(*) FROM products WHERE is_active = 1")
            result = cursor.fetchone()
            self.stat_labels["Total Produits"].setText(str(result[0] if result else 0))
            
            # Total ventes
            cursor.execute("SELECT COUNT(*) FROM sales")
            result = cursor.fetchone()
            self.stat_labels["Total Ventes"].setText(str(result[0] if result else 0))
            
            # Revenu du jour
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute('''
                SELECT COALESCE(SUM(total_amount), 0) 
                FROM sales 
                WHERE DATE(created_at) = ?
            ''', (today,))
            result = cursor.fetchone()
            revenue_today = result[0] if result else 0
            self.stat_labels["Revenu du jour"].setText(f"{revenue_today:.2f} FCFA")
            
            # Revenu total
            cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM sales")
            result = cursor.fetchone()
            revenue_total = result[0] if result else 0
            self.stat_labels["Revenu total"].setText(f"{revenue_total:.2f} FCFA")
            
            # Stock faible
            low_stock = self.product_service.get_low_stock_products()
            self.stat_labels["Stock faible"].setText(str(len(low_stock)))
            
            # Total catégories
            cursor.execute("SELECT COUNT(*) FROM categories")
            result = cursor.fetchone()
            self.stat_labels["Catégories"].setText(str(result[0] if result else 0))
            
            # Total employés actifs
            cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
            result = cursor.fetchone()
            self.stat_labels["Employés"].setText(str(result[0] if result else 0))
            
            # Produits actifs avec stock > 0
            cursor.execute("SELECT COUNT(*) FROM products WHERE is_active = 1 AND quantity > 0")
            result = cursor.fetchone()
            self.stat_labels["Produits actifs"].setText(str(result[0] if result else 0))
    
    def update_top_products(self):
        """Met à jour le tableau des produits les plus vendus"""
        try:
            top_products = self.sale_service.get_top_products(5)
            
            self.top_products_table.setRowCount(len(top_products))
            
            for i, (name, quantity, revenue) in enumerate(top_products):
                # Nom du produit
                name_item = QTableWidgetItem(name)
                
                # Quantité
                qty_item = QTableWidgetItem(str(quantity))
                qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Chiffre d'affaires
                revenue_item = QTableWidgetItem(f"{revenue:.2f} FCFA")
                revenue_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                
                self.top_products_table.setItem(i, 0, name_item)
                self.top_products_table.setItem(i, 1, qty_item)
                self.top_products_table.setItem(i, 2, revenue_item)
                
        except Exception as e:
            print(f"Erreur mise à jour top produits: {e}")
    
    def update_low_stock_table(self):
        """Met à jour le tableau des produits en stock faible"""
        try:
            low_stock_products = self.product_service.get_low_stock_products()
            
            self.low_stock_table.setRowCount(len(low_stock_products))
            
            for i, product in enumerate(low_stock_products):
                # Code
                code_item = QTableWidgetItem(product.code)
                code_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Nom
                name_item = QTableWidgetItem(product.name)
                
                # Stock actuel
                stock_item = QTableWidgetItem(str(product.quantity))
                stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Seuil
                threshold_item = QTableWidgetItem(str(product.min_stock))
                threshold_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Colorer en rouge si stock très faible
                if product.quantity <= 0:
                    color = QColor('#ffcdd2')  # Rouge clair
                elif product.quantity <= product.min_stock / 2:
                    color = QColor('#fff3e0')  # Orange clair
                else:
                    color = QColor('#fff9c4')  # Jaune clair
                
                for item in [code_item, name_item, stock_item, threshold_item]:
                    item.setBackground(color)
                
                self.low_stock_table.setItem(i, 0, code_item)
                self.low_stock_table.setItem(i, 1, name_item)
                self.low_stock_table.setItem(i, 2, stock_item)
                self.low_stock_table.setItem(i, 3, threshold_item)
                
        except Exception as e:
            print(f"Erreur mise à jour tableau stock faible: {e}")
    
    def export_daily_report(self):
        """Exporte un rapport du jour"""
        try:
            from services.export_service import ExportService
            
            export_service = ExportService(self.db_manager)
            
            today = datetime.now().strftime('%Y-%m-%d')
            tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            
            success, filepath = export_service.export_sales(today, tomorrow)
            
            if success:
                QMessageBox.information(
                    self, 
                    "Export réussi", 
                    f"Le rapport du jour a été exporté avec succès.\n\nFichier: {filepath}"
                )
            else:
                QMessageBox.warning(
                    self, 
                    "Erreur d'export", 
                    f"Impossible d'exporter le rapport: {filepath}"
                )
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export: {str(e)}")