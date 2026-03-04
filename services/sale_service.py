from database.db_manager import DatabaseManager
from database.models import Sale, SaleItem, Product
from datetime import datetime
from typing import List, Tuple, Optional
import random
import string

class SaleService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def generate_invoice_number(self) -> str:
        """Génère un numéro de facture unique"""
        date_str = datetime.now().strftime('%Y%m%d')
        random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"FACT-{date_str}-{random_str}"
    
    def create_sale(self, sale: Sale, cart_items: List[Tuple[Product, int]], user_id: int) -> Tuple[bool, str]:
        """
        Crée une nouvelle vente
        Retourne: (succès, message ou numéro de facture)
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Vérifier le stock pour tous les produits
                for product, quantity in cart_items:
                    if product.quantity < quantity:
                        return False, f"Stock insuffisant pour {product.name} (disponible: {product.quantity})"
                
                # Générer le numéro de facture
                invoice_number = self.generate_invoice_number()
                
                # Insérer la vente
                cursor.execute('''
                    INSERT INTO sales 
                    (invoice_number, user_id, customer_name, total_amount, payment_method, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (invoice_number, user_id, sale.customer_name, 
                      sale.total_amount, sale.payment_method, sale.notes))
                
                sale_id = cursor.lastrowid
                
                # Insérer les détails et mettre à jour le stock
                for product, quantity in cart_items:
                    # Calculer le prix total
                    total_price = product.unit_price * quantity
                    
                    # Insérer le détail
                    cursor.execute('''
                        INSERT INTO sale_items 
                        (sale_id, product_id, quantity, unit_price, total_price)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (sale_id, product.id, quantity, product.unit_price, total_price))
                    
                    # Mettre à jour le stock
                    new_quantity = product.quantity - quantity
                    cursor.execute('''
                        UPDATE products 
                        SET quantity = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (new_quantity, product.id))
                    
                    # Enregistrer le mouvement de stock
                    cursor.execute('''
                        INSERT INTO stock_history 
                        (product_id, user_id, movement_type, quantity, previous_quantity, 
                         new_quantity, reference)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (product.id, user_id, 'Vente', quantity, product.quantity,
                          new_quantity, invoice_number))
                    
                    # Mettre à jour le statut du produit (actif/inactif basé sur stock)
                    cursor.execute('''
                        UPDATE products 
                        SET is_active = CASE 
                            WHEN quantity <= 0 THEN 0
                            ELSE 1
                        END
                        WHERE id = ?
                    ''', (product.id,))
                
                return True, invoice_number
                
        except Exception as e:
            print(f"Erreur création vente: {e}")
            return False, str(e)
    
    def get_sales(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Sale]:
        """Récupère toutes les ventes avec filtre de date optionnel"""
        sales = []
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT s.*, u.full_name as user_name,
                       COUNT(si.id) as item_count
                FROM sales s
                JOIN users u ON s.user_id = u.id
                LEFT JOIN sale_items si ON s.id = si.sale_id
            '''
            
            params = []
            if start_date and end_date:
                query += ' WHERE DATE(s.created_at) BETWEEN DATE(?) AND DATE(?)'
                params = [start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')]
            
            query += ' GROUP BY s.id ORDER BY s.created_at DESC'
            
            cursor.execute(query, params)
            
            for row in cursor.fetchall():
                sale = Sale(
                    id=row['id'],
                    invoice_number=row['invoice_number'],
                    user_id=row['user_id'],
                    user_name=row['user_name'],
                    customer_name=row['customer_name'],
                    total_amount=row['total_amount'],
                    payment_method=row['payment_method'],
                    notes=row['notes'],
                    created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S') if row['created_at'] else None
                )
                sales.append(sale)
        
        return sales
    
    def get_sale_by_id(self, sale_id: int) -> Optional[Sale]:
        """Récupère une vente par son ID avec ses détails"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Récupérer la vente
            cursor.execute('''
                SELECT s.*, u.full_name as user_name
                FROM sales s
                JOIN users u ON s.user_id = u.id
                WHERE s.id = ?
            ''', (sale_id,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            sale = Sale(
                id=row['id'],
                invoice_number=row['invoice_number'],
                user_id=row['user_id'],
                user_name=row['user_name'],
                customer_name=row['customer_name'],
                total_amount=row['total_amount'],
                payment_method=row['payment_method'],
                notes=row['notes'],
                created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S') if row['created_at'] else None
            )
            
            # Récupérer les articles
            cursor.execute('''
                SELECT si.*, p.name as product_name
                FROM sale_items si
                JOIN products p ON si.product_id = p.id
                WHERE si.sale_id = ?
            ''', (sale_id,))
            
            sale.items = []
            for item_row in cursor.fetchall():
                item = SaleItem(
                    id=item_row['id'],
                    sale_id=item_row['sale_id'],
                    product_id=item_row['product_id'],
                    product_name=item_row['product_name'],
                    quantity=item_row['quantity'],
                    unit_price=item_row['unit_price'],
                    total_price=item_row['total_price']
                )
                sale.items.append(item)
            
            return sale
    
    def get_sale_by_invoice(self, invoice_number: str) -> Optional[Sale]:
        """Récupère une vente par son numéro de facture"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM sales WHERE invoice_number = ?', (invoice_number,))
            row = cursor.fetchone()
            
            if row:
                return self.get_sale_by_id(row['id'])
            return None
    
    def get_daily_revenue(self, days: int = 30) -> List[Tuple[str, float]]:
        """Récupère le revenu quotidien pour les X derniers jours"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DATE(created_at) as date, 
                       COALESCE(SUM(total_amount), 0) as total
                FROM sales
                WHERE created_at >= DATE('now', ?)
                GROUP BY DATE(created_at)
                ORDER BY date
            ''', (f'-{days} days',))
            
            results = []
            for row in cursor.fetchall():
                results.append((row['date'], float(row['total'])))
            
            return results
    
    def get_monthly_revenue(self, months: int = 12) -> List[Tuple[str, float]]:
        """Récupère le revenu mensuel pour les X derniers mois"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT strftime('%Y-%m', created_at) as month,
                       COALESCE(SUM(total_amount), 0) as total
                FROM sales
                WHERE created_at >= DATE('now', ?)
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY month
            ''', (f'-{months} months',))
            
            results = []
            for row in cursor.fetchall():
                results.append((row['month'], float(row['total'])))
            
            return results
    
    def get_top_products(self, limit: int = 5) -> List[Tuple[str, int, float]]:
        """Récupère les produits les plus vendus"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT p.name, 
                       SUM(si.quantity) as total_quantity,
                       SUM(si.total_price) as total_revenue
                FROM sale_items si
                JOIN products p ON si.product_id = p.id
                GROUP BY si.product_id
                ORDER BY total_quantity DESC
                LIMIT ?
            ''', (limit,))
            
            results = []
            for row in cursor.fetchall():
                results.append((row['name'], int(row['total_quantity']), float(row['total_revenue'])))
            
            return results
    
    def get_daily_sales_summary(self, date: Optional[datetime] = None) -> dict:
        """Résumé des ventes pour une journée spécifique"""
        if date is None:
            date = datetime.now()
        
        date_str = date.strftime('%Y-%m-%d')
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Nombre de ventes et total
            cursor.execute('''
                SELECT COUNT(*) as count, COALESCE(SUM(total_amount), 0) as total
                FROM sales
                WHERE DATE(created_at) = ?
            ''', (date_str,))
            
            row = cursor.fetchone()
            
            # Paiements par méthode
            cursor.execute('''
                SELECT payment_method, COUNT(*) as count, SUM(total_amount) as total
                FROM sales
                WHERE DATE(created_at) = ?
                GROUP BY payment_method
            ''', (date_str,))
            
            payments = {}
            for pm_row in cursor.fetchall():
                payments[pm_row['payment_method']] = {
                    'count': pm_row['count'],
                    'total': float(pm_row['total'])
                }
            
            return {
                'date': date_str,
                'total_sales': row['count'] if row else 0,
                'total_revenue': float(row['total']) if row else 0.0,
                'payment_methods': payments
            }
    
    def get_sales_statistics(self, start_date: datetime, end_date: datetime) -> dict:
        """Statistiques détaillées sur une période"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Statistiques générales
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_sales,
                    COALESCE(SUM(total_amount), 0) as total_revenue,
                    COALESCE(AVG(total_amount), 0) as avg_sale,
                    COALESCE(MAX(total_amount), 0) as max_sale,
                    COALESCE(MIN(total_amount), 0) as min_sale
                FROM sales
                WHERE DATE(created_at) BETWEEN DATE(?) AND DATE(?)
            ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
            
            stats_row = cursor.fetchone()
            
            # Ventes par jour
            cursor.execute('''
                SELECT DATE(created_at) as date, COUNT(*) as count, SUM(total_amount) as total
                FROM sales
                WHERE DATE(created_at) BETWEEN DATE(?) AND DATE(?)
                GROUP BY DATE(created_at)
                ORDER BY date
            ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
            
            daily_sales = []
            for row in cursor.fetchall():
                daily_sales.append({
                    'date': row['date'],
                    'count': row['count'],
                    'total': float(row['total'])
                })
            
            # Meilleur jour
            best_day = max(daily_sales, key=lambda x: x['total']) if daily_sales else None
            
            return {
                'period': {
                    'start': start_date.strftime('%Y-%m-%d'),
                    'end': end_date.strftime('%Y-%m-%d')
                },
                'total_sales': stats_row['total_sales'],
                'total_revenue': float(stats_row['total_revenue']),
                'average_sale': float(stats_row['avg_sale']),
                'max_sale': float(stats_row['max_sale']),
                'min_sale': float(stats_row['min_sale']),
                'daily_breakdown': daily_sales,
                'best_day': best_day
            }
    
    def cancel_sale(self, sale_id: int, user_id: int) -> Tuple[bool, str]:
        """
        Annule une vente et remet les produits en stock
        (Fonctionnalité avancée - à utiliser avec précaution)
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Récupérer la vente avec ses détails
                sale = self.get_sale_by_id(sale_id)
                if not sale:
                    return False, "Vente non trouvée"
                
                # Vérifier que la vente n'est pas déjà annulée
                cursor.execute('SELECT status FROM sales WHERE id = ?', (sale_id,))
                status = cursor.fetchone()
                
                # Si vous avez un champ status dans votre table sales
                # if status and status['status'] == 'annulée':
                #     return False, "Cette vente est déjà annulée"
                
                # Remettre les produits en stock
                for item in sale.items:
                    cursor.execute('''
                        UPDATE products 
                        SET quantity = quantity + ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (item.quantity, item.product_id))
                    
                    # Enregistrer le mouvement de stock (annulation)
                    cursor.execute('''
                        INSERT INTO stock_history 
                        (product_id, user_id, movement_type, quantity, previous_quantity, 
                         new_quantity, reference)
                        SELECT ?, ?, 'Correction', ?, quantity, quantity + ?, ?
                        FROM products WHERE id = ?
                    ''', (item.product_id, user_id, item.quantity, item.quantity, 
                          f"Annulation facture {sale.invoice_number}", item.product_id))
                
                # Marquer la vente comme annulée (si vous avez un champ status)
                # cursor.execute('UPDATE sales SET status = ? WHERE id = ?', ('annulée', sale_id))
                
                return True, "Vente annulée avec succès"
                
        except Exception as e:
            print(f"Erreur annulation vente: {e}")
            return False, str(e)