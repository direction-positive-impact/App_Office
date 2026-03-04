import sqlite3
import hashlib
import os
from datetime import datetime
from contextlib import contextmanager
import sqlite3
import hashlib
import os
import sys
from datetime import datetime
from contextlib import contextmanager
from pathlib import Path
from database.utils import get_db_path, get_backup_folder, get_export_folder, get_invoice_folder
class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            self.db_path = get_db_path()  # Utilise AppData
        else:
            self.db_path = db_path
        
        # Créer les dossiers nécessaires
        self.backup_folder = get_backup_folder()
        self.export_folder = get_export_folder()
        self.invoice_folder = get_invoice_folder()
        
    @contextmanager
    def get_connection(self):
        """Fournit une connexion à la base de données"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def get_setting(self, key, default=None):
        """Récupère un paramètre de configuration"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Mapping des clés vers les colonnes
                key_mapping = {
                    'low_stock_threshold': 'low_stock_threshold',
                    'shop_name': 'shop_name',
                    'shop_address': 'shop_address',
                    'shop_phone': 'shop_phone',
                    'shop_email': 'shop_email',
                    'currency': 'currency',
                    'tax_rate': 'tax_rate',
                    'backup_enabled': 'backup_enabled',
                    'backup_time': 'backup_time',
                    'theme_color': 'theme_color',
                    'logo_path': 'logo_path',
                    'invoice_footer': 'invoice_footer'
                }
                
                if key in key_mapping:
                    column = key_mapping[key]
                    cursor.execute(f"SELECT {column} FROM settings WHERE id = 1")
                    result = cursor.fetchone()
                    if result:
                        return result[0]
                
                return default
        except Exception as e:
            print(f"Erreur récupération paramètre {key}: {e}")
            return default
    
    def initialize_database(self):
        """Crée toutes les tables nécessaires"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Table des utilisateurs
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('Admin', 'Employé')),
                    full_name TEXT,
                    email TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            ''')
            
            # Table des catégories
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Table des produits
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    category_id INTEGER,
                    description TEXT,
                    unit_price REAL NOT NULL,
                    quantity INTEGER DEFAULT 0,
                    min_stock INTEGER DEFAULT 5,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                )
            ''')
            
            # Table de l'historique des stocks
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stock_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    movement_type TEXT NOT NULL CHECK(movement_type IN ('Vente', 'Réapprovisionnement', 'Correction')),
                    quantity INTEGER NOT NULL,
                    previous_quantity INTEGER NOT NULL,
                    new_quantity INTEGER NOT NULL,
                    reference TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products(id),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Table des ventes
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    invoice_number TEXT UNIQUE NOT NULL,
                    user_id INTEGER NOT NULL,
                    customer_name TEXT,
                    total_amount REAL NOT NULL,
                    payment_method TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Table des détails de vente
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sale_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    total_price REAL NOT NULL,
                    FOREIGN KEY (sale_id) REFERENCES sales(id),
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            ''')
            # Table des paramètres (avec les nouvelles colonnes SMTP)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    shop_name TEXT DEFAULT 'Ma Boutique',
                    shop_address TEXT,
                    shop_phone TEXT,
                    shop_email TEXT,
                    tax_rate REAL DEFAULT 0,
                    currency TEXT DEFAULT 'FCFA',
                    low_stock_threshold INTEGER DEFAULT 5,
                    backup_enabled BOOLEAN DEFAULT 1,
                    backup_time TEXT DEFAULT '23:00',
                    theme_color TEXT DEFAULT '#2196F3',
                    logo_path TEXT DEFAULT 'assets/default_logo.png',
                    invoice_footer TEXT,
                    smtp_server TEXT DEFAULT 'smtp.gmail.com',
                    smtp_port INTEGER DEFAULT 587,
                    sender_email TEXT,
                    sender_password TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Table des paramètres
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    shop_name TEXT DEFAULT 'Ma Boutique',
                    shop_address TEXT,
                    shop_phone TEXT,
                    shop_email TEXT,
                    tax_rate REAL DEFAULT 0,
                    currency TEXT DEFAULT '€',
                    low_stock_threshold INTEGER DEFAULT 5,
                    backup_enabled BOOLEAN DEFAULT 1,
                    backup_time TEXT DEFAULT '23:00',
                    theme_color TEXT DEFAULT '#2196F3',
                    logo_path TEXT DEFAULT 'assets/default_logo.png',
                    invoice_footer TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Insertion des données par défaut si nécessaire
            self._insert_default_data(cursor)
    
    def _insert_default_data(self, cursor):
        """Insère les données par défaut"""
        # Vérifier si un admin existe déjà
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'Admin'")
        if cursor.fetchone()[0] == 0:
            # Créer un admin par défaut
            password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            cursor.execute('''
                INSERT INTO users (username, password_hash, role, full_name)
                VALUES (?, ?, ?, ?)
            ''', ('admin', password_hash, 'Admin', 'Administrateur'))
        
        # Vérifier si des paramètres existent
        cursor.execute("SELECT COUNT(*) FROM settings")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO settings (shop_name, low_stock_threshold, theme_color)
                VALUES (?, ?, ?)
            ''', ('Ma Boutique', 5, '#2196F3'))