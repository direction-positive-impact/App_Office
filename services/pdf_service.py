import os
import sys
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import sqlite3

class PDFService:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.styles = getSampleStyleSheet()
        
        # Créer le dossier invoices s'il n'existe pas
        self.invoice_folder = "invoices"
        if not os.path.exists(self.invoice_folder):
            os.makedirs(self.invoice_folder)
        
        # Style personnalisé pour le titre
        self.styles.add(ParagraphStyle(
            name='CenterTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2196F3'),
            alignment=TA_CENTER,
            spaceAfter=20
        ))
        
        # Style pour le texte normal centré
        self.styles.add(ParagraphStyle(
            name='Center',
            parent=self.styles['Normal'],
            alignment=TA_CENTER,
            fontSize=10
        ))
        
        # Style pour le texte à droite
        self.styles.add(ParagraphStyle(
            name='RightAlign',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT,
            fontSize=10
        ))
        
        # Style pour le texte en gras
        self.styles.add(ParagraphStyle(
            name='BoldText',
            parent=self.styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10
        ))
    
    def get_settings(self):
        """Récupère les paramètres de la boutique"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM settings WHERE id = 1")
                return cursor.fetchone()
        except:
            return None
    
    def generate_invoice_pdf(self, sale, sale_items):
        """Génère un PDF de facture"""
        try:
            # Nom du fichier
            filename = f"facture_{sale.invoice_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = os.path.join(self.invoice_folder, filename)
            
            # Récupérer les paramètres
            settings = self.get_settings()
            
            # Création du document PDF
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=20*mm,
                leftMargin=20*mm,
                topMargin=20*mm,
                bottomMargin=20*mm
            )
            
            # Conteneur pour les éléments
            elements = []
            
            # En-tête avec logo et informations boutique
            header_data = [[], []]
            
            # Logo (si existe)
            if settings and settings['logo_path'] and os.path.exists(settings['logo_path']):
                try:
                    logo = Image(settings['logo_path'], width=50*mm, height=25*mm)
                    header_data[0].append(logo)
                except:
                    header_data[0].append(Paragraph("🏪", self.styles['CenterTitle']))
            else:
                header_data[0].append(Paragraph("🏪", self.styles['CenterTitle']))
            
            # Informations boutique (sans HTML)
            shop_lines = []
            if settings:
                shop_lines.append(f"{settings['shop_name']}")
                if settings['shop_address']:
                    shop_lines.append(settings['shop_address'])
                if settings['shop_phone']:
                    shop_lines.append(f"Tél: {settings['shop_phone']}")
                if settings['shop_email']:
                    shop_lines.append(settings['shop_email'])
            else:
                shop_lines = ["Ma Boutique"]
            
            shop_text = "<br/>".join(shop_lines)
            header_data[0].append(Paragraph(shop_text, self.styles['RightAlign']))
            
            # Tableau d'en-tête
            header_table = Table(header_data, colWidths=[80*mm, 80*mm])
            header_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
            ]))
            elements.append(header_table)
            elements.append(Spacer(1, 10*mm))
            
            # Titre FACTURE
            elements.append(Paragraph("FACTURE", self.styles['CenterTitle']))
            elements.append(Spacer(1, 5*mm))
            
            # Informations facture (sans HTML)
            info_data = [
                [f"Numéro: {sale.invoice_number}", f"Date: {sale.created_at.strftime('%d/%m/%Y %H:%M')}"],
                [f"Client: {sale.customer_name}", f"Vendeur: {sale.user_name}"],
            ]
            
            info_table = Table(info_data, colWidths=[80*mm, 80*mm])
            info_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ]))
            elements.append(info_table)
            elements.append(Spacer(1, 10*mm))
            
            # Tableau des articles
            table_data = [['Description', 'Prix unitaire', 'Quantité', 'Total']]
            
            for item in sale_items:
                table_data.append([
                    item.product_name,
                    f"{item.unit_price:.2f} XAF",
                    str(item.quantity),
                    f"{item.total_price:.2f} XAF"
                ])
            
            # Ligne de total
            table_data.append(['', '', 'TOTAL', f"{sale.total_amount:.2f} XAF"])
            
            # Style du tableau
            table = Table(table_data, colWidths=[80*mm, 30*mm, 25*mm, 35*mm])
            table.setStyle(TableStyle([
                # En-tête
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2196F3')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                
                # Corps du tableau
                ('ALIGN', (1, 1), (-2, -2), 'RIGHT'),
                ('ALIGN', (2, 1), (2, -2), 'CENTER'),
                ('ALIGN', (3, 1), (3, -2), 'RIGHT'),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 10),
                
                # Ligne de total
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e3f2fd')),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('BOX', (0, -1), (-1, -1), 2, colors.HexColor('#2196F3')),
                
                # Grille
                ('GRID', (0, 0), (-1, -2), 1, colors.HexColor('#E0E0E0')),
                ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#2196F3')),
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 5*mm))
            
            # Mode de paiement
            payment_text = f"Mode de paiement: {sale.payment_method}"
            elements.append(Paragraph(payment_text, self.styles['BoldText']))
            elements.append(Spacer(1, 3*mm))
            
            # Notes
            if sale.notes:
                elements.append(Paragraph(f"Notes: {sale.notes}", self.styles['Normal']))
                elements.append(Spacer(1, 5*mm))
            
            # Pied de page
            if settings and settings['invoice_footer']:
                elements.append(Spacer(1, 15*mm))
                footer_text = settings['invoice_footer']
                footer_style = ParagraphStyle(
                    'Footer',
                    parent=self.styles['Normal'],
                    fontSize=9,
                    textColor=colors.grey,
                    alignment=TA_CENTER,
                    borderPadding=5,
                    borderWidth=0.5,
                    borderColor=colors.lightgrey,
                    backColor=colors.HexColor('#F5F5F5')
                )
                elements.append(Paragraph(footer_text, footer_style))
            
            # Signature
            elements.append(Spacer(1, 20*mm))
            signature_data = [['', 'Signature et cachet', '']]
            signature_table = Table(signature_data, colWidths=[80*mm, 40*mm, 40*mm])
            signature_table.setStyle(TableStyle([
                ('ALIGN', (1, 0), (1, 0), 'CENTER'),
                ('LINEABOVE', (1, 0), (1, 0), 1, colors.black),
                ('TOPPADDING', (1, 0), (1, 0), 5),
            ]))
            elements.append(signature_table)
            
            # Générer le PDF
            doc.build(elements)
            
            return True, filepath
            
        except Exception as e:
            print(f"Erreur génération PDF: {e}")
            import traceback
            traceback.print_exc()
            return False, str(e)
    
    def open_pdf(self, filepath):
        """Ouvre le PDF avec l'application par défaut"""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(filepath)
            elif os.name == 'posix':  # macOS et Linux
                if sys.platform == 'darwin':
                    os.system(f'open "{filepath}"')
                else:
                    os.system(f'xdg-open "{filepath}"')
            return True
        except Exception as e:
            print(f"Erreur ouverture PDF: {e}")
            return False