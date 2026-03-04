#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager

def check_stock_history():
    db_manager = DatabaseManager()
    
    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        
        # Vérifier si la table stock_history existe
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='stock_history'")
        if not cursor.fetchone():
            print("❌ La table stock_history n'existe pas!")
            return
        
        # Compter les entrées
        cursor.execute("SELECT COUNT(*) FROM stock_history")
        count = cursor.fetchone()[0]
        print(f"📊 Nombre d'entrées dans stock_history: {count}")
        
        if count > 0:
            # Afficher quelques exemples
            cursor.execute('''
                SELECT sh.*, p.name as product_name, u.username 
                FROM stock_history sh
                LEFT JOIN products p ON sh.product_id = p.id
                LEFT JOIN users u ON sh.user_id = u.id
                ORDER BY sh.created_at DESC
                LIMIT 5
            ''')
            
            rows = cursor.fetchall()
            print("\n📋 Dernières 5 entrées:")
            for row in rows:
                print(f"  - {row['created_at']} | {row['product_name']} | {row['movement_type']} | {row['quantity']} | {row['username']}")
        else:
            print("\n⚠️ Aucune donnée dans stock_history!")
            
            # Vérifier s'il y a des ventes
            cursor.execute("SELECT COUNT(*) FROM sales")
            sales_count = cursor.fetchone()[0]
            print(f"📊 Nombre de ventes: {sales_count}")
            
            if sales_count > 0:
                print("✅ Des ventes existent mais pas d'historique de stock!")
                
                # Vérifier la structure de la table
                cursor.execute("PRAGMA table_info(stock_history)")
                columns = cursor.fetchall()
                print("\n🏗️ Structure de stock_history:")
                for col in columns:
                    print(f"  - {col['name']} ({col['type']})")

if __name__ == "__main__":
    check_stock_history()