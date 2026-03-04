from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QLineEdit, QLabel, QMessageBox, QGroupBox,
                             QSpinBox, QDoubleSpinBox, QComboBox, QTextEdit,
                             QDialog, QScrollArea, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QPixmap, QColor
from datetime import datetime, timedelta
import os

class SaleInterfaceWidget(QWidget):
    def __init__(self, db_manager, product_service, sale_service, current_user):
        super().__init__()
        self.db_manager = db_manager
        self.product_service = product_service
        self.sale_service = sale_service
        self.current_user = current_user
        
        self.cart_items = []  # Liste des (produit, quantité)
        self.current_sale_total = 0.0
        
        self.setup_ui()
        self.refresh_products()
    
    def setup_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)
        
        # Panneau de gauche - Liste des produits
        left_panel = QWidget()
        left_panel.setFixedWidth(500)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(15)
        
        # Titre
        title = QLabel("📦 Catalogue produits")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        left_layout.addWidget(title)
        
        # Recherche
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher un produit...")
        self.search_input.textChanged.connect(self.refresh_products)
        left_layout.addWidget(self.search_input)
        
        # Tableau des produits
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(4)
        self.products_table.setHorizontalHeaderLabels(["Code", "Produit", "Prix", "Stock"])
        self.products_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.products_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.products_table.setAlternatingRowColors(True)
        self.products_table.itemDoubleClicked.connect(self.add_to_cart)
        left_layout.addWidget(self.products_table)
        
        # Panneau de droite - Panier
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(15)
        
        # Titre
        cart_title = QLabel("🛒 Panier en cours")
        cart_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_layout.addWidget(cart_title)
        
        # Tableau du panier
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels(["Produit", "Prix unitaire", "Quantité", "Total", "ID"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.setColumnHidden(4, True)
        right_layout.addWidget(self.cart_table)
        
        # ZONE DES BOUTONS D'EXPORT
        export_layout = QHBoxLayout()
        
        self.export_sales_button = QPushButton("📊 Exporter ventes")
        self.export_sales_button.clicked.connect(self.export_sales)
        self.export_sales_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        export_layout.addWidget(self.export_sales_button)
        
        self.export_history_button = QPushButton("📜 Exporter historique")
        self.export_history_button.clicked.connect(self.export_sales_history)
        self.export_history_button.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        export_layout.addWidget(self.export_history_button)
        
        right_layout.addLayout(export_layout)
        
        # Zone du total
        total_frame = QFrame()
        total_frame.setStyleSheet("""
            QFrame {
                background-color: #2196F3;
                border-radius: 5px;
                padding: 15px;
            }
        """)
        total_layout = QHBoxLayout(total_frame)
        
        total_label = QLabel("TOTAL:")
        total_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        total_layout.addWidget(total_label)
        
        total_layout.addStretch()
        
        self.total_value = QLabel("0.00 €")
        self.total_value.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
        total_layout.addWidget(self.total_value)
        
        right_layout.addWidget(total_frame)
        
        # Informations client
        client_group = QGroupBox("Informations client")
        client_group.setStyleSheet("QGroupBox { font-weight: bold; }")
        client_layout = QVBoxLayout()
        
        self.customer_name = QLineEdit()
        self.customer_name.setPlaceholderText("Nom du client")
        client_layout.addWidget(self.customer_name)
        
        client_group.setLayout(client_layout)
        right_layout.addWidget(client_group)
        
        # Mode de paiement
        payment_layout = QHBoxLayout()
        
        payment_label = QLabel("Mode de paiement:")
        payment_layout.addWidget(payment_label)
        
        self.payment_combo = QComboBox()
        self.payment_combo.addItems(["Espèces", "Carte bancaire", "Chèque", "Virement"])
        payment_layout.addWidget(self.payment_combo)
        
        payment_layout.addStretch()
        right_layout.addLayout(payment_layout)
        
        # Notes
        self.notes_text = QTextEdit()
        self.notes_text.setPlaceholderText("Notes supplémentaires...")
        self.notes_text.setMaximumHeight(60)
        right_layout.addWidget(self.notes_text)
        
        # Boutons d'action
        buttons_layout = QHBoxLayout()
        
        self.remove_button = QPushButton("🗑️ Retirer")
        self.remove_button.clicked.connect(self.remove_from_cart)
        self.remove_button.setEnabled(False)
        buttons_layout.addWidget(self.remove_button)
        
        self.clear_button = QPushButton("🔄 Vider")
        self.clear_button.clicked.connect(self.clear_cart)
        buttons_layout.addWidget(self.clear_button)
        
        buttons_layout.addStretch()
        
        self.validate_button = QPushButton("✅ Valider la vente")
        self.validate_button.clicked.connect(self.validate_sale)
        self.validate_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        buttons_layout.addWidget(self.validate_button)
        
        right_layout.addLayout(buttons_layout)
        
        # Assemblage
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel, 1)
        
        self.setLayout(main_layout)
    
    def refresh_products(self):
        """Rafraîchit la liste des produits disponibles"""
        try:
            search_text = self.search_input.text().lower()
            products = self.product_service.get_all_products()
            
            # Filtrer par recherche
            if search_text:
                products = [p for p in products if search_text in p.name.lower() or 
                           search_text in p.code.lower()]
            
            self.products_table.setRowCount(len(products))
            
            for i, product in enumerate(products):
                # Code
                code_item = QTableWidgetItem(product.code)
                code_item.setData(Qt.ItemDataRole.UserRole, product.id)
                
                # Nom
                name_item = QTableWidgetItem(product.name)
                
                # Prix
                price_item = QTableWidgetItem(f"{product.unit_price:.2f} €")
                price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                
                # Stock
                stock_item = QTableWidgetItem(str(product.quantity))
                stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Colorer le stock si faible
                if product.quantity <= product.min_stock:
                    stock_item.setBackground(QColor('#ffcdd2'))
                
                self.products_table.setItem(i, 0, code_item)
                self.products_table.setItem(i, 1, name_item)
                self.products_table.setItem(i, 2, price_item)
                self.products_table.setItem(i, 3, stock_item)
        except Exception as e:
            print(f"Erreur rafraîchissement produits: {e}")
    
    def add_to_cart(self, item):
        """Ajoute un produit au panier"""
        row = item.row()
        product_id = self.products_table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        
        # Récupérer le produit
        products = self.product_service.get_all_products()
        product = next((p for p in products if p.id == product_id), None)
        
        if not product:
            return
        
        # Vérifier le stock
        if product.quantity <= 0:
            QMessageBox.warning(self, "Stock épuisé", 
                               f"Le produit {product.name} est en rupture de stock")
            return
        
        # Demander la quantité
        dialog = QuantityDialog(product.quantity)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            quantity = dialog.get_quantity()
            
            if quantity > 0:
                # Vérifier si le produit est déjà dans le panier
                existing_item = None
                for i, (p, q) in enumerate(self.cart_items):
                    if p.id == product.id:
                        existing_item = i
                        break
                
                if existing_item is not None:
                    # Mettre à jour la quantité
                    old_qty = self.cart_items[existing_item][1]
                    new_qty = old_qty + quantity
                    
                    if new_qty > product.quantity:
                        QMessageBox.warning(self, "Stock insuffisant",
                                          f"Stock disponible: {product.quantity}")
                        return
                    
                    self.cart_items[existing_item] = (product, new_qty)
                else:
                    # Ajouter nouveau produit
                    self.cart_items.append((product, quantity))
                
                self.update_cart_display()
    
    def remove_from_cart(self):
        """Retire le produit sélectionné du panier"""
        current_row = self.cart_table.currentRow()
        if current_row >= 0:
            del self.cart_items[current_row]
            self.update_cart_display()
    
    def clear_cart(self):
        """Vide le panier"""
        self.cart_items.clear()
        self.update_cart_display()
    
    def update_cart_display(self):
        """Met à jour l'affichage du panier"""
        self.cart_table.setRowCount(len(self.cart_items))
        self.current_sale_total = 0.0
        
        for i, (product, quantity) in enumerate(self.cart_items):
            total = product.unit_price * quantity
            self.current_sale_total += total
            
            # Nom
            name_item = QTableWidgetItem(product.name)
            
            # Prix unitaire
            price_item = QTableWidgetItem(f"{product.unit_price:.2f} €")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Quantité
            qty_item = QTableWidgetItem(str(quantity))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Total
            total_item = QTableWidgetItem(f"{total:.2f} €")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # ID caché
            id_item = QTableWidgetItem(str(product.id))
            
            self.cart_table.setItem(i, 0, name_item)
            self.cart_table.setItem(i, 1, price_item)
            self.cart_table.setItem(i, 2, qty_item)
            self.cart_table.setItem(i, 3, total_item)
            self.cart_table.setItem(i, 4, id_item)
        
        self.total_value.setText(f"{self.current_sale_total:.2f} €")
        self.remove_button.setEnabled(len(self.cart_items) > 0)
        self.validate_button.setEnabled(len(self.cart_items) > 0)
    
    def validate_sale(self):
        """Valide la vente"""
        if not self.cart_items:
            QMessageBox.warning(self, "Panier vide", "Ajoutez des produits au panier")
            return
        
        # Confirmation
        reply = QMessageBox.question(
            self, 'Confirmation',
            f'Confirmer la vente d\'un montant total de {self.current_sale_total:.2f} € ?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Créer la vente
            from database.models import Sale
            sale = Sale(
                customer_name=self.customer_name.text() or "Client particulier",
                total_amount=self.current_sale_total,
                payment_method=self.payment_combo.currentText(),
                notes=self.notes_text.toPlainText()
            )
            
            success, result = self.sale_service.create_sale(
                sale, self.cart_items, self.current_user.id
            )
            
            if success:
                # Afficher la facture
                self.show_invoice(result)
                
                # Vider le panier
                self.clear_cart()
                self.customer_name.clear()
                self.notes_text.clear()
                
                # Rafraîchir la liste des produits
                self.refresh_products()
                
                QMessageBox.information(self, "Succès", f"Vente enregistrée avec succès\nFacture N°: {result}")
            else:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement: {result}")
    
    def show_invoice(self, invoice_number):
        """Affiche la facture en PDF"""
        try:
            # Récupérer les détails de la vente
            sales = self.sale_service.get_sales()
            sale = next((s for s in sales if s.invoice_number == invoice_number), None)
            
            if not sale:
                QMessageBox.warning(self, "Erreur", "Vente non trouvée")
                return
            
            sale_details = self.sale_service.get_sale_by_id(sale.id)
            
            if not sale_details:
                QMessageBox.warning(self, "Erreur", "Détails de la vente non trouvés")
                return
            
            # Créer le service PDF
            from services.pdf_service import PDFService
            pdf_service = PDFService(self.db_manager)
            
            # Générer le PDF
            success, result = pdf_service.generate_invoice_pdf(sale_details, sale_details.items)
            
            if success:
                # Demander si l'utilisateur veut ouvrir le PDF
                reply = QMessageBox.question(
                    self, 'Facture générée',
                    f'Facture générée avec succès !\n\n{result}\n\nVoulez-vous l\'ouvrir ?',
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    pdf_service.open_pdf(result)
                
                # Afficher aussi le dialogue de facture pour l'aperçu
                dialog = InvoiceDialog(self.db_manager, sale_details)
                dialog.exec()
            else:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la génération du PDF: {result}")
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur: {str(e)}")
    
    # MÉTHODES D'EXPORT
    def export_sales(self):
        """Exporte la liste des ventes"""
        try:
            from services.export_service import ExportService
            
            # Proposer un choix de période
            msg = QMessageBox()
            msg.setWindowTitle("Export des ventes")
            msg.setText("Quelle période souhaitez-vous exporter ?")
            msg.setIcon(QMessageBox.Icon.Question)
            
            btn_all = msg.addButton("Toutes les ventes", QMessageBox.ButtonRole.ActionRole)
            btn_month = msg.addButton("Ce mois-ci", QMessageBox.ButtonRole.ActionRole)
            btn_week = msg.addButton("Cette semaine", QMessageBox.ButtonRole.ActionRole)
            btn_cancel = msg.addButton("Annuler", QMessageBox.ButtonRole.RejectRole)
            
            msg.exec()
            
            if msg.clickedButton() == btn_cancel:
                return
            
            export_service = ExportService(self.db_manager)
            
            if msg.clickedButton() == btn_all:
                success, result = export_service.export_sales()
            elif msg.clickedButton() == btn_month:
                start_date = datetime.now().replace(day=1).strftime('%Y-%m-%d')
                end_date = datetime.now().strftime('%Y-%m-%d')
                success, result = export_service.export_sales(start_date, end_date)
            elif msg.clickedButton() == btn_week:
                start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                end_date = datetime.now().strftime('%Y-%m-%d')
                success, result = export_service.export_sales(start_date, end_date)
            else:
                return
            
            if success:
                QMessageBox.information(
                    self, 
                    "✅ Export réussi", 
                    f"Les ventes ont été exportées avec succès !\n\n📁 Fichier: {result}"
                )
            else:
                QMessageBox.critical(
                    self, 
                    "❌ Erreur d'export", 
                    f"Impossible d'exporter: {result}"
                )
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export: {str(e)}")

    def export_sales_history(self):
        """Exporte l'historique détaillé des ventes"""
        try:
            from services.export_service import ExportService
            
            reply = QMessageBox.question(
                self, 'Confirmation',
                'Voulez-vous exporter l\'historique complet des ventes (avec détails des articles) ?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                export_service = ExportService(self.db_manager)
                success, result = export_service.export_sales_history()
                
                if success:
                    QMessageBox.information(
                        self, 
                        "✅ Export réussi", 
                        f"L'historique des ventes a été exporté avec succès !\n\n📁 Fichier: {result}"
                    )
                else:
                    QMessageBox.critical(
                        self, 
                        "❌ Erreur d'export", 
                        f"Impossible d'exporter: {result}"
                    )
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export: {str(e)}")


class QuantityDialog(QDialog):
    def __init__(self, max_quantity):
        super().__init__()
        self.setWindowTitle("Quantité")
        self.setModal(True)
        
        layout = QVBoxLayout()
        
        label = QLabel(f"Quantité (max: {max_quantity}):")
        layout.addWidget(label)
        
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, max_quantity)
        self.quantity_spin.setValue(1)
        layout.addWidget(self.quantity_spin)
        
        buttons = QHBoxLayout()
        
        ok_button = QPushButton("OK")
        ok_button.clicked.connect(self.accept)
        buttons.addWidget(ok_button)
        
        cancel_button = QPushButton("Annuler")
        cancel_button.clicked.connect(self.reject)
        buttons.addWidget(cancel_button)
        
        layout.addLayout(buttons)
        
        self.setLayout(layout)
    
    def get_quantity(self):
        return self.quantity_spin.value()


class InvoiceDialog(QDialog):
    def __init__(self, db_manager, sale):
        super().__init__()
        self.db_manager = db_manager
        self.sale = sale
        
        self.setWindowTitle(f"Facture {sale.invoice_number}")
        self.setMinimumSize(600, 800)
        
        self.setup_ui()
    
    def setup_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(20)
        
        # Récupérer les paramètres
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM settings WHERE id = 1")
            settings = cursor.fetchone()
        
        # En-tête
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #f5f5f5; padding: 20px;")
        header_layout = QHBoxLayout(header_frame)
        
        # Logo
        logo_label = QLabel()
        if settings and settings['logo_path'] and os.path.exists(settings['logo_path']):
            pixmap = QPixmap(settings['logo_path'])
            scaled = pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled)
        else:
            logo_label.setText("🏪")
            logo_label.setStyleSheet("font-size: 50px;")
        header_layout.addWidget(logo_label)
        
        # Informations boutique
        shop_info = QVBoxLayout()
        shop_name = QLabel(settings['shop_name'] if settings else "Ma Boutique")
        shop_name.setStyleSheet("font-size: 24px; font-weight: bold;")
        shop_info.addWidget(shop_name)
        
        if settings and settings['shop_address']:
            shop_info.addWidget(QLabel(settings['shop_address']))
        if settings and settings['shop_phone']:
            shop_info.addWidget(QLabel(f"Tél: {settings['shop_phone']}"))
        if settings and settings['shop_email']:
            shop_info.addWidget(QLabel(f"Email: {settings['shop_email']}"))
        
        shop_info.addStretch()
        header_layout.addLayout(shop_info)
        
        layout.addWidget(header_frame)
        
        # Titre FACTURE
        invoice_title = QLabel("FACTURE")
        invoice_title.setStyleSheet("font-size: 28px; font-weight: bold; color: #2196F3;")
        invoice_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(invoice_title)
        
        # Informations facture
        info_layout = QHBoxLayout()
        
        left_info = QVBoxLayout()
        left_info.addWidget(QLabel(f"Facture N°: {self.sale.invoice_number}"))
        left_info.addWidget(QLabel(f"Date: {self.sale.created_at.strftime('%d/%m/%Y %H:%M')}"))
        info_layout.addLayout(left_info)
        
        info_layout.addStretch()
        
        right_info = QVBoxLayout()
        right_info.addWidget(QLabel(f"Client: {self.sale.customer_name}"))
        right_info.addWidget(QLabel(f"Vendeur: {self.sale.user_name}"))
        info_layout.addLayout(right_info)
        
        layout.addLayout(info_layout)
        
        # Tableau des articles
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Description", "Prix unitaire", "Quantité", "Total", "ID"])
        table.setColumnHidden(4, True)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        
        table.setRowCount(len(self.sale.items))
        for i, item in enumerate(self.sale.items):
            table.setItem(i, 0, QTableWidgetItem(item.product_name))
            
            price_item = QTableWidgetItem(f"{item.unit_price:.2f} €")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            table.setItem(i, 1, price_item)
            
            qty_item = QTableWidgetItem(str(item.quantity))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(i, 2, qty_item)
            
            total_item = QTableWidgetItem(f"{item.total_price:.2f} €")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            table.setItem(i, 3, total_item)
            
            table.setItem(i, 4, QTableWidgetItem(str(item.product_id)))
        
        layout.addWidget(table)
        
        # Total
        total_frame = QFrame()
        total_frame.setStyleSheet("background-color: #e3f2fd; padding: 15px;")
        total_layout = QHBoxLayout(total_frame)
        
        total_layout.addStretch()
        
        total_label = QLabel("TOTAL:")
        total_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        total_layout.addWidget(total_label)
        
        total_value = QLabel(f"{self.sale.total_amount:.2f} €")
        total_value.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
        total_layout.addWidget(total_value)
        
        layout.addWidget(total_frame)
        
        # Mode de paiement
        payment_label = QLabel(f"Mode de paiement: {self.sale.payment_method}")
        payment_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(payment_label)
        
        # Notes
        if self.sale.notes:
            notes_label = QLabel(f"Notes: {self.sale.notes}")
            layout.addWidget(notes_label)
        
        # Pied de page
        if settings and settings['invoice_footer']:
            footer = QLabel(settings['invoice_footer'])
            footer.setStyleSheet("border-top: 1px solid #ccc; padding-top: 10px; margin-top: 20px;")
            footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(footer)
        
        # Signature
        signature_layout = QHBoxLayout()
        signature_layout.addStretch()
        
        signature = QLabel("Signature et cachet")
        signature.setStyleSheet("border-top: 1px solid #000; padding-top: 5px; margin-top: 30px;")
        signature_layout.addWidget(signature)
        
        signature_layout.addStretch()
        layout.addLayout(signature_layout)
        
        scroll.setWidget(content)
        
        # Boutons
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)
        
        buttons = QHBoxLayout()
        
        print_button = QPushButton("🖨️ Imprimer")
        print_button.clicked.connect(self.print_invoice)
        buttons.addWidget(print_button)
        
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.accept)
        buttons.addWidget(close_button)
        
        main_layout.addLayout(buttons)
    
    def print_invoice(self):
        """Imprime la facture"""
        QMessageBox.information(self, "Impression", "Fonction d'impression à implémenter")