#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script de chargement de données de démonstration
À exécuter après avoir créé la base de données
"""

import sys
import os
import sqlite3
import random
from datetime import datetime, timedelta
import hashlib

# Ajouter le chemin parent pour les imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager
from database.models import Product, Category, User
from services.product_service import ProductService
from services.auth_service import AuthService
from services.sale_service import SaleService

class DemoDataLoader:
    def __init__(self):
        self.db_manager = DatabaseManager()
        
        # Initialiser la base de données d'abord
        print("🔄 Initialisation de la structure de la base de données...")
        self.db_manager.initialize_database()
        
        self.product_service = ProductService(self.db_manager)
        self.auth_service = AuthService(self.db_manager)
        self.sale_service = SaleService(self.db_manager)
        
        # Données de démonstration
        self.categories_demo = [
            {"name": "Électronique", "description": "Appareils électroniques et accessoires"},
            {"name": "Vêtements", "description": "Vêtements homme, femme et enfant"},
            {"name": "Alimentation", "description": "Produits alimentaires et boissons"},
            {"name": "Maison", "description": "Articles pour la maison et décoration"},
            {"name": "Sports", "description": "Équipements sportifs et vêtements de sport"},
            {"name": "Livres", "description": "Livres, magazines et papeterie"},
            {"name": "Beauté", "description": "Produits de beauté et soins"},
            {"name": "Jouets", "description": "Jeux et jouets pour enfants"}
        ]
        
        self.products_demo = [
            # Électronique
            {"name": "Smartphone Galaxy S23", "category": "Électronique", "price": 899.99, "stock": 15, "min_stock": 5},
            {"name": "iPhone 15 Pro", "category": "Électronique", "price": 1299.99, "stock": 8, "min_stock": 3},
            {"name": "Ordinateur Portable Dell XPS", "category": "Électronique", "price": 1499.99, "stock": 5, "min_stock": 2},
            {"name": "Tablette Samsung Tab S9", "category": "Électronique", "price": 699.99, "stock": 10, "min_stock": 3},
            {"name": "Écouteurs Sans Fil Sony", "category": "Électronique", "price": 199.99, "stock": 25, "min_stock": 8},
            {"name": "Montre Connectée Apple Watch", "category": "Électronique", "price": 449.99, "stock": 12, "min_stock": 4},
            {"name": "Enceinte Bluetooth JBL", "category": "Électronique", "price": 89.99, "stock": 30, "min_stock": 10},
            
            # Vêtements
            {"name": "Jean Levi's 501", "category": "Vêtements", "price": 89.99, "stock": 45, "min_stock": 15},
            {"name": "T-shirt Basic Blanc", "category": "Vêtements", "price": 14.99, "stock": 120, "min_stock": 30},
            {"name": "Robe d'été fleurie", "category": "Vêtements", "price": 49.99, "stock": 18, "min_stock": 5},
            {"name": "Veste en cuir noire", "category": "Vêtements", "price": 199.99, "stock": 7, "min_stock": 3},
            {"name": "Chaussures de sport Nike", "category": "Vêtements", "price": 129.99, "stock": 22, "min_stock": 8},
            {"name": "Pull en laine", "category": "Vêtements", "price": 59.99, "stock": 15, "min_stock": 5},
            
            # Alimentation
            {"name": "Café en grains", "category": "Alimentation", "price": 12.99, "stock": 50, "min_stock": 15},
            {"name": "Thé vert bio", "category": "Alimentation", "price": 8.99, "stock": 35, "min_stock": 10},
            {"name": "Chocolat noir 70%", "category": "Alimentation", "price": 3.99, "stock": 80, "min_stock": 20},
            {"name": "Huile d'olive extra vierge", "category": "Alimentation", "price": 15.99, "stock": 25, "min_stock": 8},
            {"name": "Pâtes artisanales", "category": "Alimentation", "price": 4.99, "stock": 60, "min_stock": 15},
            
            # Maison
            {"name": "Lampe de bureau LED", "category": "Maison", "price": 39.99, "stock": 18, "min_stock": 5},
            {"name": "Coussin décoratif", "category": "Maison", "price": 24.99, "stock": 30, "min_stock": 8},
            {"name": "Set de couverts 24pcs", "category": "Maison", "price": 79.99, "stock": 12, "min_stock": 4},
            {"name": "Draps en coton", "category": "Maison", "price": 49.99, "stock": 15, "min_stock": 5},
            {"name": "Serviette de bain", "category": "Maison", "price": 19.99, "stock": 40, "min_stock": 12},
            
            # Sports
            {"name": "Tapis de yoga", "category": "Sports", "price": 29.99, "stock": 22, "min_stock": 6},
            {"name": "Haltères 5kg x2", "category": "Sports", "price": 39.99, "stock": 15, "min_stock": 5},
            {"name": "Ballon de football", "category": "Sports", "price": 24.99, "stock": 20, "min_stock": 6},
            {"name": "Raquette de tennis", "category": "Sports", "price": 89.99, "stock": 8, "min_stock": 3},
            
            # Livres
            {"name": "Le Petit Prince", "category": "Livres", "price": 9.99, "stock": 30, "min_stock": 8},
            {"name": "1984 - George Orwell", "category": "Livres", "price": 12.99, "stock": 25, "min_stock": 7},
            {"name": "Cahier A4 96p", "category": "Livres", "price": 3.99, "stock": 100, "min_stock": 25},
            {"name": "Stylo bille", "category": "Livres", "price": 1.99, "stock": 200, "min_stock": 50},
            
            # Beauté
            {"name": "Crème hydratante", "category": "Beauté", "price": 19.99, "stock": 28, "min_stock": 8},
            {"name": "Shampooing bio", "category": "Beauté", "price": 12.99, "stock": 35, "min_stock": 10},
            {"name": "Parfum homme", "category": "Beauté", "price": 59.99, "stock": 12, "min_stock": 4},
            {"name": "Vernis à ongles", "category": "Beauté", "price": 7.99, "stock": 45, "min_stock": 12},
            
            # Jouets
            {"name": "Lego Classic", "category": "Jouets", "price": 49.99, "stock": 15, "min_stock": 5},
            {"name": "Peluche ours", "category": "Jouets", "price": 24.99, "stock": 18, "min_stock": 5},
            {"name": "Jeu de société Monopoly", "category": "Jouets", "price": 34.99, "stock": 12, "min_stock": 4}
        ]
        
        self.users_demo = [
            {"username": "admin", "password": "admin123", "role": "Admin", "full_name": "Administrateur", "email": "admin@boutique.com"},
            {"username": "jean", "password": "employe123", "role": "Employé", "full_name": "Jean Dupont", "email": "jean@boutique.com"},
            {"username": "marie", "password": "employe123", "role": "Employé", "full_name": "Marie Martin", "email": "marie@boutique.com"},
            {"username": "pierre", "password": "employe123", "role": "Employé", "full_name": "Pierre Durand", "email": "pierre@boutique.com"},
            {"username": "sophie", "password": "employe123", "role": "Employé", "full_name": "Sophie Leroy", "email": "sophie@boutique.com"}
        ]
        
        self.clients_demo = [
            "Client particulier", "SARL Dupont", "Entreprise Martin", "Mme Legrand",
            "M. Bernard", "Société Fnac", "Amazon SAS", "Cdiscount",
            "Bureau Vallée", "Leroy Merlin", "Decathlon", "Carrefour"
        ]
        
        self.payment_methods = ["Espèces", "Carte bancaire", "Chèque", "Virement"]
    
    def clean_database(self):
        """Nettoie la base de données avant de charger les nouvelles données"""
        print("🧹 Nettoyage de la base de données...")
        
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Vérifier quelles tables existent
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [row[0] for row in cursor.fetchall()]
                print(f"Tables trouvées: {tables}")
                
                # Désactiver les contraintes de clés étrangères temporairement
                cursor.execute("PRAGMA foreign_keys = OFF")
                
                # Supprimer les données dans l'ordre (enfants d'abord)
                if 'sale_items' in tables:
                    cursor.execute("DELETE FROM sale_items")
                    print("  ✓ Table sale_items vidée")
                
                if 'sales' in tables:
                    cursor.execute("DELETE FROM sales")
                    print("  ✓ Table sales vidée")
                
                if 'stock_history' in tables:
                    cursor.execute("DELETE FROM stock_history")
                    print("  ✓ Table stock_history vidée")
                
                if 'products' in tables:
                    cursor.execute("DELETE FROM products")
                    print("  ✓ Table products vidée")
                
                if 'categories' in tables:
                    cursor.execute("DELETE FROM categories")
                    print("  ✓ Table categories vidée")
                
                # Garder l'admin par défaut mais supprimer les autres utilisateurs
                if 'users' in tables:
                    cursor.execute("DELETE FROM users WHERE username != 'admin'")
                    print("  ✓ Utilisateurs (hors admin) supprimés")
                
                if 'settings' in tables:
                    cursor.execute("DELETE FROM settings WHERE id > 1")
                    print("  ✓ Paramètres supplémentaires supprimés")
                
                # Réinitialiser les séquences d'auto-incrément
                try:
                    cursor.execute("DELETE FROM sqlite_sequence")
                    print("  ✓ Séquences réinitialisées")
                except:
                    pass  # La table sqlite_sequence peut ne pas exister
                
                # Réactiver les contraintes
                cursor.execute("PRAGMA foreign_keys = ON")
            
            print("✅ Base de données nettoyée")
            
        except Exception as e:
            print(f"⚠ Erreur lors du nettoyage: {e}")
            # Continuer quand même
    
    def load_categories(self):
        """Charge les catégories de démonstration"""
        print("📑 Chargement des catégories...")
        
        count = 0
        for cat_data in self.categories_demo:
            try:
                self.product_service.create_category(cat_data["name"], cat_data["description"])
                count += 1
                print(f"  ✓ {cat_data['name']}")
            except Exception as e:
                print(f"  ✗ Erreur pour {cat_data['name']}: {e}")
        
        print(f"✅ {count} catégories chargées")
        return count
    
    def load_products(self):
        """Charge les produits de démonstration"""
        print("📦 Chargement des produits...")
        
        # Récupérer les catégories pour faire le lien
        categories = {c.name: c.id for c in self.product_service.get_categories()}
        
        count = 0
        for prod_data in self.products_demo:
            try:
                category_id = categories.get(prod_data["category"])
                
                product = Product(
                    name=prod_data["name"],
                    category_id=category_id,
                    unit_price=prod_data["price"],
                    quantity=prod_data["stock"],
                    min_stock=prod_data["min_stock"],
                    description=f"Produit de démonstration : {prod_data['name']}"
                )
                
                # Générer un code produit
                product.code = f"PROD{count+1:04d}"
                
                # Utilisateur admin pour la création (ID 1)
                self.product_service.create_product(product, 1)
                
                count += 1
                print(f"  ✓ {prod_data['name']} - {prod_data['price']}€")
                
            except Exception as e:
                print(f"  ✗ Erreur pour {prod_data['name']}: {e}")
        
        print(f"✅ {count} produits chargés")
        return count
    
    def load_users(self):
        """Charge les utilisateurs de démonstration"""
        print("👥 Chargement des utilisateurs...")
        
        count = 0
        for user_data in self.users_demo:
            # Vérifier si l'utilisateur existe déjà
            existing_users = self.auth_service.get_all_users()
            if any(u.username == user_data["username"] for u in existing_users):
                print(f"  ℹ {user_data['username']} existe déjà")
                continue
            
            try:
                user = User(
                    username=user_data["username"],
                    role=user_data["role"],
                    full_name=user_data["full_name"],
                    email=user_data["email"],
                    is_active=True
                )
                
                self.auth_service.create_user(user, user_data["password"])
                count += 1
                print(f"  ✓ {user_data['username']} ({user_data['role']})")
                
            except Exception as e:
                print(f"  ✗ Erreur pour {user_data['username']}: {e}")
        
        print(f"✅ {count} utilisateurs chargés")
        return count
    
    def generate_sales(self, days=90, min_sales_per_day=2, max_sales_per_day=8):
        """Génère des ventes historiques aléatoires"""
        print(f"💰 Génération des ventes sur {days} jours...")
        
        # Récupérer tous les produits
        products = self.product_service.get_all_products()
        if not products:
            print("  ⚠ Aucun produit disponible pour générer des ventes")
            return 0
        
        # Récupérer les utilisateurs (vendeurs)
        users = self.auth_service.get_all_users()
        if not users:
            print("  ⚠ Aucun utilisateur disponible")
            return 0
        
        total_sales = 0
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        current_date = start_date
        while current_date <= end_date:
            # Nombre de ventes pour ce jour
            num_sales = random.randint(min_sales_per_day, max_sales_per_day)
            
            for _ in range(num_sales):
                # Sélectionner aléatoirement des produits pour cette vente
                num_items = random.randint(1, 5)
                cart_items = []
                
                # Copie de la liste des produits pour éviter les doublons dans la même vente
                available_products = products.copy()
                
                for _ in range(min(num_items, len(available_products))):
                    product = random.choice(available_products)
                    available_products.remove(product)
                    
                    # Quantité aléatoire (1-3)
                    quantity = random.randint(1, 3)
                    
                    # Vérifier que le stock est suffisant (sinon prendre moins)
                    max_qty = min(quantity, product.quantity + 5)  # Permettre un peu de stock négatif pour les tests
                    if max_qty > 0:
                        quantity = random.randint(1, max_qty)
                        cart_items.append((product, quantity))
                
                if not cart_items:
                    continue
                
                # Créer la vente
                from database.models import Sale
                
                # Montant total
                total = sum(p.unit_price * q for p, q in cart_items)
                
                # Ajouter une variation saisonnière
                day_of_week = current_date.weekday()
                if day_of_week >= 5:  # Week-end
                    total *= random.uniform(1.2, 1.5)
                
                if current_date.month == 12:
                    total *= random.uniform(1.3, 1.8)
                elif current_date.month in [7, 8]:  # Été
                    total *= random.uniform(0.8, 1.1)
                
                total = round(total, 2)
                
                sale = Sale(
                    customer_name=random.choice(self.clients_demo),
                    total_amount=total,
                    payment_method=random.choice(self.payment_methods),
                    notes=f"Vente du {current_date.strftime('%d/%m/%Y')}"
                )
                
                seller = random.choice(users)
                
                # Créer la vente
                success, result = self.sale_service.create_sale(sale, cart_items, seller.id)
                
                if success:
                    total_sales += 1
                    
                    # Modifier la date dans la base de données
                    with self.db_manager.get_connection() as conn:
                        cursor = conn.cursor()
                        
                        cursor.execute("SELECT last_insert_rowid()")
                        sale_id = cursor.fetchone()[0]
                        
                        cursor.execute('''
                            UPDATE sales 
                            SET created_at = ? 
                            WHERE id = ?
                        ''', (current_date.strftime('%Y-%m-%d %H:%M:%S'), sale_id))
                        
                        cursor.execute('''
                            UPDATE stock_history 
                            SET created_at = ? 
                            WHERE reference = ?
                        ''', (current_date.strftime('%Y-%m-%d %H:%M:%S'), result))
            
            if total_sales % 50 == 0 and total_sales > 0:
                print(f"  ... {total_sales} ventes générées")
            
            current_date += timedelta(days=1)
        
        print(f"✅ {total_sales} ventes générées sur {days} jours")
        return total_sales
    
    def update_settings(self):
        """Met à jour les paramètres de la boutique"""
        print("⚙️ Configuration des paramètres...")
        
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Vérifier si les paramètres existent
                cursor.execute("SELECT COUNT(*) FROM settings")
                if cursor.fetchone()[0] == 0:
                    cursor.execute('''
                        INSERT INTO settings (
                            shop_name, shop_address, shop_phone, shop_email,
                            tax_rate, currency, low_stock_threshold,
                            backup_enabled, backup_time, theme_color,
                            invoice_footer
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        "Ma Boutique Démo",
                        "123 Rue du Commerce, 75001 Paris",
                        "01 23 45 67 89",
                        "contact@boutique-demo.fr",
                        20.0,
                        "€",
                        5,
                        1,
                        "23:00",
                        "#2196F3",
                        "Merci de votre visite ! À bientôt"
                    ))
                else:
                    cursor.execute('''
                        UPDATE settings SET
                            shop_name = ?,
                            shop_address = ?,
                            shop_phone = ?,
                            shop_email = ?,
                            tax_rate = ?,
                            currency = ?,
                            low_stock_threshold = ?,
                            backup_enabled = ?,
                            backup_time = ?,
                            theme_color = ?,
                            invoice_footer = ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = 1
                    ''', (
                        "Ma Boutique Démo",
                        "123 Rue du Commerce, 75001 Paris",
                        "01 23 45 67 89",
                        "contact@boutique-demo.fr",
                        20.0,
                        "€",
                        5,
                        1,
                        "23:00",
                        "#2196F3",
                        "Merci de votre visite ! À bientôt"
                    ))
            
            print("✅ Paramètres configurés")
            return True
            
        except Exception as e:
            print(f"✗ Erreur configuration paramètres: {e}")
            return False
    
    def create_low_stock_alert(self):
        """Crée volontairement quelques produits en stock faible pour tester les alertes"""
        print("⚠️ Création de produits en stock faible pour les tests...")
        
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Sélectionner quelques produits aléatoires et réduire leur stock
                cursor.execute('''
                    UPDATE products 
                    SET quantity = 2, min_stock = 5
                    WHERE id IN (
                        SELECT id FROM products ORDER BY RANDOM() LIMIT 5
                    )
                ''')
                
                # Mettre certains produits à 0 pour tester le statut inactif
                cursor.execute('''
                    UPDATE products 
                    SET quantity = 0, is_active = 0
                    WHERE id IN (
                        SELECT id FROM products ORDER BY RANDOM() LIMIT 3
                    )
                ''')
            
            print("✅ Alertes de stock faible configurées")
        except Exception as e:
            print(f"⚠ Erreur lors de la création des alertes: {e}")
    
    def load_all(self):
        """Charge toutes les données de démonstration"""
        print("=" * 60)
        print("🚀 CHARGEMENT DES DONNÉES DE DÉMONSTRATION")
        print("=" * 60)
        
        # Nettoyer la base (si les tables existent)
        self.clean_database()
        
        # Charger les données
        categories = self.load_categories()
        products = self.load_products()
        users = self.load_users()
        
        # Configurer les paramètres
        self.update_settings()
        
        # Créer des alertes de stock faible
        self.create_low_stock_alert()
        
        # Générer les ventes historiques
        sales = self.generate_sales(days=90, min_sales_per_day=3, max_sales_per_day=10)
        
        print("=" * 60)
        print("📊 RÉSUMÉ DU CHARGEMENT")
        print("=" * 60)
        print(f"Catégories : {categories}")
        print(f"Produits   : {products}")
        print(f"Utilisateurs : {users}")
        print(f"Ventes générées : {sales}")
        print("=" * 60)
        print("✅ DONNÉES DE DÉMONSTRATION CHARGÉES AVEC SUCCÈS !")
        print("=" * 60)
        print("\nIdentifiants de connexion :")
        print("  Admin  : admin / admin123")
        print("  Employé: jean / employe123")
        print("  Employé: marie / employe123")
        print("=" * 60)


def main():
    """Point d'entrée principal"""
    loader = DemoDataLoader()
    loader.load_all()


if __name__ == "__main__":
    main()