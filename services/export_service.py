import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
import os

class ExportService:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.export_folder = "exports"
        
        if not os.path.exists(self.export_folder):
            os.makedirs(self.export_folder)
    
    def export_products(self):
        """Exporte la liste des produits vers Excel"""
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Produits"
            
            # Styles
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="4CAF50", end_color="4CAF50", fill_type="solid")
            center_alignment = Alignment(horizontal="center", vertical="center")
            border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
            
            # En-têtes
            headers = ["Code", "Nom", "Catégorie", "Prix Unitaire", "Stock", "Stock Min", "Statut"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = center_alignment
                cell.border = border
            
            # Données
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT p.code, p.name, COALESCE(c.name, 'Sans catégorie') as category,
                           p.unit_price, p.quantity, p.min_stock,
                           CASE WHEN p.is_active = 1 THEN 'Actif' ELSE 'Inactif' END as status
                    FROM products p
                    LEFT JOIN categories c ON p.category_id = c.id
                    ORDER BY p.name
                ''')
                
                rows = cursor.fetchall()
                
                for row_idx, row in enumerate(rows, 2):
                    for col_idx, value in enumerate(row, 1):
                        cell = ws.cell(row=row_idx, column=col_idx, value=value)
                        cell.border = border
                        
                        # Format monétaire pour le prix
                        if col_idx == 4:
                            cell.number_format = '#,##0.00 €'
                            cell.alignment = Alignment(horizontal="right")
                        
                        # Alignement centré pour certains
                        if col_idx in [1, 5, 6, 7]:
                            cell.alignment = center_alignment
            
            # Ajuster la largeur des colonnes
            ws.column_dimensions['A'].width = 15  # Code
            ws.column_dimensions['B'].width = 30  # Nom
            ws.column_dimensions['C'].width = 20  # Catégorie
            ws.column_dimensions['D'].width = 15  # Prix
            ws.column_dimensions['E'].width = 10  # Stock
            ws.column_dimensions['F'].width = 10  # Stock Min
            ws.column_dimensions['G'].width = 10  # Statut
            
            # Sauvegarder
            filename = f"produits_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = os.path.join(self.export_folder, filename)
            wb.save(filepath)
            
            return True, filepath
        
        except Exception as e:
            print(f"Erreur export produits: {e}")
            return False, str(e)
    
    def export_sales(self, start_date=None, end_date=None):
        """Exporte la liste des ventes vers Excel"""
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Ventes"
            
            # Styles
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="2196F3", end_color="2196F3", fill_type="solid")
            center_alignment = Alignment(horizontal="center", vertical="center")
            border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
            
            # En-têtes
            headers = ["N° Facture", "Date", "Client", "Vendeur", "Total", "Paiement", "Notes"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = center_alignment
                cell.border = border
            
            # Données
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                query = '''
                    SELECT s.invoice_number, s.created_at, 
                           COALESCE(s.customer_name, 'Client particulier') as customer,
                           COALESCE(u.full_name, u.username) as seller,
                           s.total_amount, s.payment_method, 
                           COALESCE(s.notes, '') as notes
                    FROM sales s
                    LEFT JOIN users u ON s.user_id = u.id
                '''
                
                params = []
                if start_date and end_date:
                    query += ' WHERE DATE(s.created_at) BETWEEN DATE(?) AND DATE(?)'
                    params = [start_date, end_date]
                
                query += ' ORDER BY s.created_at DESC'
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                for row_idx, row in enumerate(rows, 2):
                    for col_idx, value in enumerate(row, 1):
                        cell = ws.cell(row=row_idx, column=col_idx, value=value)
                        cell.border = border
                        
                        # Format date
                        if col_idx == 2 and value:
                            if isinstance(value, str):
                                try:
                                    date_obj = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
                                    cell.value = date_obj
                                except:
                                    pass
                            cell.number_format = 'dd/mm/yyyy hh:mm'
                        
                        # Format monétaire
                        if col_idx == 5:
                            cell.number_format = '#,##0.00 €'
                            cell.alignment = Alignment(horizontal="right")
                        
                        # Alignement centré pour certains
                        if col_idx in [1, 6]:
                            cell.alignment = center_alignment
            
            # Ajuster la largeur des colonnes
            ws.column_dimensions['A'].width = 20  # N° Facture
            ws.column_dimensions['B'].width = 18  # Date
            ws.column_dimensions['C'].width = 25  # Client
            ws.column_dimensions['D'].width = 20  # Vendeur
            ws.column_dimensions['E'].width = 12  # Total
            ws.column_dimensions['F'].width = 15  # Paiement
            ws.column_dimensions['G'].width = 30  # Notes
            
            # Sauvegarder
            filename = f"ventes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = os.path.join(self.export_folder, filename)
            wb.save(filepath)
            
            return True, filepath
        
        except Exception as e:
            print(f"Erreur export ventes: {e}")
            return False, str(e)
    
    def export_sales_history(self, start_date=None, end_date=None):
        """Exporte l'historique détaillé des ventes avec les articles"""
        try:
            wb = openpyxl.Workbook()
            
            # Feuille résumé des ventes
            ws_summary = wb.active
            ws_summary.title = "Résumé ventes"
            
            # Styles
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")
            center_alignment = Alignment(horizontal="center", vertical="center")
            border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
            
            # En-têtes résumé
            headers = ["N° Facture", "Date", "Client", "Vendeur", "Total", "Paiement"]
            for col, header in enumerate(headers, 1):
                cell = ws_summary.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = center_alignment
                cell.border = border
            
            # Données résumé
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                query = '''
                    SELECT s.invoice_number, s.created_at, 
                           COALESCE(s.customer_name, 'Client particulier') as customer,
                           COALESCE(u.full_name, u.username) as seller,
                           s.total_amount, s.payment_method
                    FROM sales s
                    LEFT JOIN users u ON s.user_id = u.id
                '''
                
                params = []
                if start_date and end_date:
                    query += ' WHERE DATE(s.created_at) BETWEEN DATE(?) AND DATE(?)'
                    params = [start_date, end_date]
                
                query += ' ORDER BY s.created_at DESC'
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                for row_idx, row in enumerate(rows, 2):
                    for col_idx, value in enumerate(row, 1):
                        cell = ws_summary.cell(row=row_idx, column=col_idx, value=value)
                        cell.border = border
                        
                        # Format date
                        if col_idx == 2 and value:
                            if isinstance(value, str):
                                try:
                                    date_obj = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
                                    cell.value = date_obj
                                except:
                                    pass
                            cell.number_format = 'dd/mm/yyyy hh:mm'
                        
                        # Format monétaire
                        if col_idx == 5:
                            cell.number_format = '#,##0.00 €'
            
            # Feuille détails des articles vendus
            ws_details = wb.create_sheet("Articles vendus")
            
            # En-têtes détails
            detail_headers = ["N° Facture", "Date", "Produit", "Quantité", "Prix unitaire", "Total", "Client"]
            for col, header in enumerate(detail_headers, 1):
                cell = ws_details.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = center_alignment
                cell.border = border
            
            # Données détails
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                query = '''
                    SELECT s.invoice_number, s.created_at, p.name as product_name,
                           si.quantity, si.unit_price, si.total_price,
                           COALESCE(s.customer_name, 'Client particulier') as customer
                    FROM sale_items si
                    JOIN sales s ON si.sale_id = s.id
                    JOIN products p ON si.product_id = p.id
                '''
                
                if start_date and end_date:
                    query += ' WHERE DATE(s.created_at) BETWEEN DATE(?) AND DATE(?)'
                
                query += ' ORDER BY s.created_at DESC, s.invoice_number'
                
                cursor.execute(query, params)
                detail_rows = cursor.fetchall()
                
                for row_idx, row in enumerate(detail_rows, 2):
                    for col_idx, value in enumerate(row, 1):
                        cell = ws_details.cell(row=row_idx, column=col_idx, value=value)
                        cell.border = border
                        
                        # Format date
                        if col_idx == 2 and value:
                            if isinstance(value, str):
                                try:
                                    date_obj = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
                                    cell.value = date_obj
                                except:
                                    pass
                            cell.number_format = 'dd/mm/yyyy hh:mm'
                        
                        # Format monétaire
                        if col_idx in [5, 6]:
                            cell.number_format = '#,##0.00 €'
            
            # Ajuster la largeur des colonnes
            for ws in [ws_summary, ws_details]:
                for col in range(1, 8):
                    ws.column_dimensions[get_column_letter(col)].width = 18
            
            # Sauvegarder
            filename = f"historique_ventes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = os.path.join(self.export_folder, filename)
            wb.save(filepath)
            
            return True, filepath
            
        except Exception as e:
            print(f"Erreur export historique ventes: {e}")
            return False, str(e)