from database.db_manager import DatabaseManager
from database.models import Product, Category, StockMovement
from datetime import datetime
from typing import Optional, List

class ProductService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def get_all_products(self, include_inactive: bool = False) -> List[Product]:
        """Récupère tous les produits"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            query = '''
                SELECT p.*, c.name as category_name 
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
            '''
            if not include_inactive:
                query += ' WHERE p.is_active = 1'
            query += ' ORDER BY p.name'
            
            cursor.execute(query)
            return [self._row_to_product(row) for row in cursor.fetchall()]
    
    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """Récupère un produit par son ID"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT p.*, c.name as category_name 
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.id = ?
            ''', (product_id,))
            
            row = cursor.fetchone()
            return self._row_to_product(row) if row else None
    
    def get_low_stock_products(self, threshold: int = None) -> List[Product]:
        """Récupère les produits avec stock faible"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT p.*, c.name as category_name 
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.quantity <= p.min_stock AND p.is_active = 1
                ORDER BY p.quantity ASC
            ''')
            return [self._row_to_product(row) for row in cursor.fetchall()]
    
    def create_product(self, product: Product, user_id: int) -> bool:
        """Crée un nouveau produit"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Générer un code produit si non fourni
                if not product.code:
                    cursor.execute("SELECT COUNT(*) FROM products")
                    count = cursor.fetchone()[0] + 1
                    product.code = f"PROD{count:04d}"
                
                cursor.execute('''
                    INSERT INTO products 
                    (code, name, category_id, description, unit_price, quantity, min_stock)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (product.code, product.name, product.category_id, 
                      product.description, product.unit_price, 
                      product.quantity, product.min_stock))
                
                product_id = cursor.lastrowid
                
                # Enregistrer le mouvement de stock initial
                if product.quantity > 0:
                    self._record_stock_movement(
                        conn, product_id, user_id, 'Réapprovisionnement',
                        0, product.quantity, product.quantity,
                        'Stock initial'
                    )
                
                return True
        except Exception as e:
            print(f"Erreur création produit: {e}")
            return False
    
    def update_product(self, product: Product, user_id: int) -> bool:
        """Met à jour un produit"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Récupérer l'ancienne quantité
                cursor.execute('SELECT quantity FROM products WHERE id = ?', (product.id,))
                old_quantity = cursor.fetchone()['quantity']
                
                cursor.execute('''
                    UPDATE products 
                    SET name=?, category_id=?, description=?, unit_price=?,
                        quantity=?, min_stock=?, updated_at=CURRENT_TIMESTAMP
                    WHERE id=?
                ''', (product.name, product.category_id, product.description,
                      product.unit_price, product.quantity, product.min_stock,
                      product.id))
                
                # Vérifier si le stock a changé
                if old_quantity != product.quantity:
                    self._record_stock_movement(
                        conn, product.id, user_id, 'Correction',
                        old_quantity, product.quantity, product.quantity - old_quantity,
                        'Mise à jour manuelle'
                    )
                
                # Mettre à jour le statut actif/inactif basé sur le stock
                self._update_product_status(conn, product.id)
                
                return True
        except Exception as e:
            print(f"Erreur mise à jour produit: {e}")
            return False
    
    def delete_product(self, product_id: int, user_id: int) -> bool:
        """Supprime un produit"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Vérifier si le produit a des ventes
                cursor.execute('''
                    SELECT COUNT(*) FROM sale_items WHERE product_id = ?
                ''', (product_id,))
                
                if cursor.fetchone()[0] > 0:
                    # Si le produit a des ventes, on le désactive seulement
                    cursor.execute('''
                        UPDATE products SET is_active = 0 WHERE id = ?
                    ''', (product_id,))
                else:
                    # Sinon on peut le supprimer
                    cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
                
                return True
        except Exception as e:
            print(f"Erreur suppression produit: {e}")
            return False
    
    def update_stock(self, product_id: int, quantity_change: int, 
                     user_id: int, movement_type: str, reference: str = None) -> bool:
        """Met à jour le stock d'un produit"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Récupérer la quantité actuelle
                cursor.execute('SELECT quantity FROM products WHERE id = ?', (product_id,))
                current = cursor.fetchone()
                if not current:
                    return False
                
                current_qty = current['quantity']
                new_qty = current_qty + quantity_change
                
                # Mettre à jour la quantité
                cursor.execute('''
                    UPDATE products 
                    SET quantity = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (new_qty, product_id))
                
                # Enregistrer le mouvement
                self._record_stock_movement(
                    conn, product_id, user_id, movement_type,
                    current_qty, new_qty, quantity_change, reference
                )
                
                # Mettre à jour le statut
                self._update_product_status(conn, product_id)
                
                return True
        except Exception as e:
            print(f"Erreur mise à jour stock: {e}")
            return False
    
    def _record_stock_movement(self, conn, product_id: int, user_id: int,
                               movement_type: str, old_qty: int, new_qty: int,
                               change: int, reference: str = None):
        """Enregistre un mouvement de stock"""
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO stock_history 
                (product_id, user_id, movement_type, quantity, previous_quantity, 
                 new_quantity, reference, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (product_id, user_id, movement_type, abs(change), old_qty, 
                  new_qty, reference, None))
            print(f"  ✓ Mouvement enregistré: {movement_type} - {abs(change)} unités")  # Debug
        except Exception as e:
            print(f"  ✗ Erreur enregistrement mouvement: {e}")
    
    def _update_product_status(self, conn, product_id: int):
        """Met à jour le statut actif/inactif basé sur le stock"""
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE products 
            SET is_active = CASE 
                WHEN quantity <= 0 THEN 0
                ELSE 1
            END
            WHERE id = ?
        ''', (product_id,))
    
    def get_stock_history(self, product_id: int = None) -> List[StockMovement]:
        """Récupère l'historique des mouvements de stock"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT sh.*, p.name as product_name, u.full_name as user_name
                FROM stock_history sh
                JOIN products p ON sh.product_id = p.id
                JOIN users u ON sh.user_id = u.id
            '''
            params = []
            
            if product_id:
                query += ' WHERE sh.product_id = ?'
                params.append(product_id)
            
            query += ' ORDER BY sh.created_at DESC'
            
            cursor.execute(query, params)
            return [self._row_to_movement(row) for row in cursor.fetchall()]
    
    def get_categories(self) -> List[Category]:
        """Récupère toutes les catégories"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM categories ORDER BY name')
            return [self._row_to_category(row) for row in cursor.fetchall()]
    
    def create_category(self, name: str, description: str = None) -> bool:
        """Crée une nouvelle catégorie"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO categories (name, description)
                    VALUES (?, ?)
                ''', (name, description))
                return True
        except Exception as e:
            print(f"Erreur création catégorie: {e}")
            return False
    
    def _row_to_product(self, row) -> Product:
        return Product(
            id=row['id'],
            code=row['code'],
            name=row['name'],
            category_id=row['category_id'],
            category_name=row['category_name'] if 'category_name' in row.keys() else None,
            description=row['description'],
            unit_price=row['unit_price'],
            quantity=row['quantity'],
            min_stock=row['min_stock'],
            is_active=bool(row['is_active']),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
    
    def _row_to_movement(self, row) -> StockMovement:
        return StockMovement(
            id=row['id'],
            product_id=row['product_id'],
            product_name=row['product_name'],
            user_id=row['user_id'],
            user_name=row['user_name'],
            movement_type=row['movement_type'],
            quantity=row['quantity'],
            previous_quantity=row['previous_quantity'],
            new_quantity=row['new_quantity'],
            reference=row['reference'],
            notes=row['notes'],
            created_at=row['created_at']
        )
    
    def _row_to_category(self, row) -> Category:
        return Category(
            id=row['id'],
            name=row['name'],
            description=row['description'],
            created_at=row['created_at']
        )