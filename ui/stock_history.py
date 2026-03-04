from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QLabel, QComboBox, QDateEdit, QGroupBox,
                             QMessageBox, QGridLayout, QProgressBar)
from PyQt6.QtCore import Qt, QDate, QTimer
from PyQt6.QtGui import QColor
from datetime import datetime, timedelta
import os

class StockHistoryWidget(QWidget):
    def __init__(self, db_manager, product_service):
        super().__init__()
        self.db_manager = db_manager
        self.product_service = product_service
        self.all_movements = []  # Cache pour stocker les données
        self.is_loading = False
        
        self.setup_ui()
        self.load_products()
        
        # Charger les données avec un délai pour ne pas bloquer l'UI
        QTimer.singleShot(100, self.load_data_async)
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        
        # Titre
        title = QLabel("📋 Historique des mouvements de stock")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #263238;")
        main_layout.addWidget(title)
        
        # Filtres
        filters_group = QGroupBox("Filtres")
        filters_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        filters_layout = QGridLayout()
        
        # Filtre par produit
        filters_layout.addWidget(QLabel("Produit:"), 0, 0)
        self.product_filter = QComboBox()
        self.product_filter.addItem("Tous les produits", None)
        self.product_filter.currentIndexChanged.connect(self.on_filter_changed)
        self.product_filter.setMinimumWidth(200)
        filters_layout.addWidget(self.product_filter, 0, 1)
        
        # Filtre par type de mouvement
        filters_layout.addWidget(QLabel("Type:"), 0, 2)
        self.type_filter = QComboBox()
        self.type_filter.addItem("Tous les types", None)
        self.type_filter.addItem("Vente", "Vente")
        self.type_filter.addItem("Réapprovisionnement", "Réapprovisionnement")
        self.type_filter.addItem("Correction", "Correction")
        self.type_filter.currentIndexChanged.connect(self.on_filter_changed)
        filters_layout.addWidget(self.type_filter, 0, 3)
        
        # Filtre par date
        filters_layout.addWidget(QLabel("Du:"), 1, 0)
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_from.setCalendarPopup(True)
        self.date_from.dateChanged.connect(self.on_filter_changed)
        filters_layout.addWidget(self.date_from, 1, 1)
        
        filters_layout.addWidget(QLabel("Au:"), 1, 2)
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        self.date_to.dateChanged.connect(self.on_filter_changed)
        filters_layout.addWidget(self.date_to, 1, 3)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("🔄 Rafraîchir")
        self.refresh_button.clicked.connect(self.load_data_async)
        self.refresh_button.setFixedWidth(120)
        buttons_layout.addWidget(self.refresh_button)
        
        self.export_button = QPushButton("📤 Exporter Excel")
        self.export_button.clicked.connect(self.export_history)
        self.export_button.setFixedWidth(150)
        self.export_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        buttons_layout.addWidget(self.export_button)
        
        filters_layout.addLayout(buttons_layout, 1, 4, 1, 2)
        
        filters_group.setLayout(filters_layout)
        main_layout.addWidget(filters_group)
        
        # Barre de progression
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # Message d'information
        self.info_label = QLabel("")
        self.info_label.setStyleSheet("color: #2196F3; font-weight: bold;")
        main_layout.addWidget(self.info_label)
        
        # Tableau de l'historique
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(8)
        self.history_table.setHorizontalHeaderLabels([
            "Date", "Produit", "Type", "Quantité", 
            "Avant", "Après", "Utilisateur", "Référence"
        ])
        
        # Configuration des colonnes
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)
        
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setSortingEnabled(True)
        
        main_layout.addWidget(self.history_table)
        
        # Statistiques
        stats_layout = QHBoxLayout()
        
        stats_group = QGroupBox("Résumé des mouvements")
        stats_group.setStyleSheet("QGroupBox { font-weight: bold; }")
        stats_inner = QHBoxLayout()
        
        self.total_movements_label = QLabel("Total: 0")
        self.total_movements_label.setStyleSheet("font-size: 14px; padding: 5px;")
        stats_inner.addWidget(self.total_movements_label)
        
        stats_inner.addStretch()
        
        self.sales_label = QLabel("Ventes: 0")
        self.sales_label.setStyleSheet("color: #f44336; font-size: 14px; padding: 5px;")
        stats_inner.addWidget(self.sales_label)
        
        self.restock_label = QLabel("Réappro: 0")
        self.restock_label.setStyleSheet("color: #4CAF50; font-size: 14px; padding: 5px;")
        stats_inner.addWidget(self.restock_label)
        
        self.correction_label = QLabel("Corrections: 0")
        self.correction_label.setStyleSheet("color: #FF9800; font-size: 14px; padding: 5px;")
        stats_inner.addWidget(self.correction_label)
        
        stats_group.setLayout(stats_inner)
        stats_layout.addWidget(stats_group)
        
        main_layout.addLayout(stats_layout)
        
        self.setLayout(main_layout)
    
    def load_products(self):
        """Charge la liste des produits dans le filtre"""
        try:
            products = self.product_service.get_all_products(include_inactive=True)
            
            # Sauvegarder la sélection actuelle
            current_product_id = self.product_filter.currentData()
            
            self.product_filter.clear()
            self.product_filter.addItem("Tous les produits", None)
            
            for product in products:
                self.product_filter.addItem(f"{product.name} ({product.code})", product.id)
            
            # Restaurer la sélection
            if current_product_id:
                index = self.product_filter.findData(current_product_id)
                if index >= 0:
                    self.product_filter.setCurrentIndex(index)
        except Exception as e:
            print(f"Erreur chargement produits: {e}")
    
    def load_data_async(self):
        """Charge les données de façon asynchrone"""
        if self.is_loading:
            return
        
        self.is_loading = True
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Mode indéterminé
        self.info_label.setText("Chargement des données...")
        self.refresh_button.setEnabled(False)
        
        # Utiliser QTimer pour ne pas bloquer l'UI
        QTimer.singleShot(10, self._load_data)
    
    def _load_data(self):
        """Charge effectivement les données"""
        try:
            product_id = self.product_filter.currentData()
            self.all_movements = self.product_service.get_stock_history(product_id)
            self.apply_filters()
        except Exception as e:
            print(f"Erreur chargement données: {e}")
            self.info_label.setText(f"❌ Erreur: {str(e)}")
        finally:
            self.is_loading = False
            self.progress_bar.setVisible(False)
            self.refresh_button.setEnabled(True)
    
    def on_filter_changed(self):
        """Appelé quand un filtre change"""
        if not self.is_loading:
            QTimer.singleShot(300, self.apply_filters)  # Délai pour éviter trop de rafraîchissements
    
    def apply_filters(self):
        """Applique les filtres aux données en cache"""
        try:
            self.info_label.setText("Filtrage des données...")
            
            movement_type = self.type_filter.currentData()
            date_from = self.date_from.date().toPyDate()
            date_to = self.date_to.date().toPyDate()
            
            # Filtrer
            filtered_movements = []
            type_counts = {'Vente': 0, 'Réapprovisionnement': 0, 'Correction': 0}
            
            for movement in self.all_movements:
                # Filtre type
                if movement_type and movement.movement_type != movement_type:
                    continue
                
                # Filtre date
                mov_date = self.parse_date(movement.created_at)
                if mov_date and (mov_date < date_from or mov_date > date_to):
                    continue
                
                filtered_movements.append(movement)
                if movement.movement_type in type_counts:
                    type_counts[movement.movement_type] += 1
            
            self.display_movements(filtered_movements)
            
            # Mettre à jour les statistiques
            self.total_movements_label.setText(f"Total: {len(filtered_movements)}")
            self.sales_label.setText(f"Ventes: {type_counts['Vente']}")
            self.restock_label.setText(f"Réappro: {type_counts['Réapprovisionnement']}")
            self.correction_label.setText(f"Corrections: {type_counts['Correction']}")
            
            if len(filtered_movements) == 0:
                self.info_label.setText("ℹ️ Aucun mouvement pour les filtres sélectionnés")
            else:
                self.info_label.setText(f"✅ {len(filtered_movements)} mouvements affichés")
            
        except Exception as e:
            print(f"Erreur filtrage: {e}")
            self.info_label.setText(f"❌ Erreur: {str(e)}")
    
    def parse_date(self, date_str):
        """Convertit une chaîne de date en objet date"""
        if not date_str:
            return None
        try:
            if isinstance(date_str, str):
                if ' ' in date_str:
                    date_part = date_str.split(' ')[0]
                else:
                    date_part = date_str
                return datetime.strptime(date_part, '%Y-%m-%d').date()
        except:
            pass
        return None
    
    def format_datetime(self, datetime_str):
        """Formate une date/heure pour l'affichage"""
        if not datetime_str:
            return ""
        try:
            if isinstance(datetime_str, str):
                if ' ' in datetime_str:
                    dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
                else:
                    dt = datetime.strptime(datetime_str, '%Y-%m-%d')
                return dt.strftime('%d/%m/%Y %H:%M')
        except:
            return str(datetime_str)
        return str(datetime_str)
    
    def display_movements(self, movements):
        """Affiche les mouvements dans le tableau"""
        self.history_table.setRowCount(len(movements))
        
        if len(movements) == 0:
            return
        
        # Couleurs par type
        colors = {
            'Vente': QColor('#ffcdd2'),
            'Réapprovisionnement': QColor('#c8e6c9'),
            'Correction': QColor('#fff9c4')
        }
        
        for i, movement in enumerate(movements):
            # Date
            date_str = self.format_datetime(movement.created_at)
            date_item = QTableWidgetItem(date_str)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Produit
            product_item = QTableWidgetItem(movement.product_name or f"ID: {movement.product_id}")
            
            # Type
            type_item = QTableWidgetItem(movement.movement_type)
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Appliquer la couleur de fond
            if movement.movement_type in colors:
                color = colors[movement.movement_type]
                type_item.setBackground(color)
                product_item.setBackground(color)
                date_item.setBackground(color)
            
            # Quantité
            quantity_item = QTableWidgetItem(str(abs(movement.quantity)))
            quantity_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Avant
            before_item = QTableWidgetItem(str(movement.previous_quantity))
            before_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Après
            after_item = QTableWidgetItem(str(movement.new_quantity))
            after_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Utilisateur
            user_item = QTableWidgetItem(movement.user_name or f"ID: {movement.user_id}")
            
            # Référence
            ref_item = QTableWidgetItem(movement.reference or "")
            
            self.history_table.setItem(i, 0, date_item)
            self.history_table.setItem(i, 1, product_item)
            self.history_table.setItem(i, 2, type_item)
            self.history_table.setItem(i, 3, quantity_item)
            self.history_table.setItem(i, 4, before_item)
            self.history_table.setItem(i, 5, after_item)
            self.history_table.setItem(i, 6, user_item)
            self.history_table.setItem(i, 7, ref_item)
    def refresh_data(self):
        """Méthode pour maintenir la compatibilité avec l'ancien code"""
        self.load_data_async()
    def export_history(self):
        """Exporte l'historique des stocks en Excel"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            
            if not self.all_movements:
                QMessageBox.warning(self, "Attention", "Aucune donnée à exporter")
                return
            
            reply = QMessageBox.question(
                self, 'Confirmation',
                f'Exporter {len(self.all_movements)} mouvements de stock ?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            self.info_label.setText("Export en cours...")
            self.export_button.setEnabled(False)
            
            # Créer le dossier exports
            export_folder = "exports"
            if not os.path.exists(export_folder):
                os.makedirs(export_folder)
            
            # Créer le fichier Excel
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Historique stocks"
            
            # Styles
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")
            border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
            
            # En-têtes
            headers = ["Date", "Produit", "Type", "Quantité", "Stock avant", "Stock après", "Utilisateur", "Référence"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")
                cell.border = border
            
            # Données
            for row_idx, movement in enumerate(self.all_movements, 2):
                data = [
                    self.format_datetime(movement.created_at),
                    movement.product_name or f"ID: {movement.product_id}",
                    movement.movement_type,
                    abs(movement.quantity),
                    movement.previous_quantity,
                    movement.new_quantity,
                    movement.user_name or f"ID: {movement.user_id}",
                    movement.reference or ""
                ]
                
                for col_idx, value in enumerate(data, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.border = border
                    if col_idx == 3:  # Quantité
                        cell.alignment = Alignment(horizontal="center")
            
            # Ajuster la largeur
            ws.column_dimensions['A'].width = 18
            ws.column_dimensions['B'].width = 30
            ws.column_dimensions['C'].width = 15
            ws.column_dimensions['D'].width = 10
            ws.column_dimensions['E'].width = 12
            ws.column_dimensions['F'].width = 12
            ws.column_dimensions['G'].width = 20
            ws.column_dimensions['H'].width = 20
            
            # Sauvegarder
            filename = f"historique_stocks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = os.path.join(export_folder, filename)
            wb.save(filepath)
            
            QMessageBox.information(
                self, 
                "✅ Export réussi", 
                f"{len(self.all_movements)} mouvements exportés avec succès !\n\n📁 Fichier: {filepath}"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export: {str(e)}")
        finally:
            self.info_label.setText("")
            self.export_button.setEnabled(True)