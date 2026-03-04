#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script de mise à jour de la base de données pour ajouter les colonnes SMTP
"""

import sqlite3
import os
import sys

def update_database():
    """Ajoute les colonnes SMTP à la table settings"""
    
    db_path = 'boutique.db'
    
    if not os.path.exists(db_path):
        print(f"❌ Base de données non trouvée: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Vérifier les colonnes existantes
        cursor.execute("PRAGMA table_info(settings)")
        columns = [col[1] for col in cursor.fetchall()]
        
        print("📊 Colonnes actuelles:", columns)
        
        # Ajouter les colonnes manquantes une par une
        new_columns = [
            ('smtp_server', 'TEXT DEFAULT "smtp.gmail.com"'),
            ('smtp_port', 'INTEGER DEFAULT 587'),
            ('sender_email', 'TEXT'),
            ('sender_password', 'TEXT')
        ]
        
        for col_name, col_type in new_columns:
            if col_name not in columns:
                try:
                    cursor.execute(f"ALTER TABLE settings ADD COLUMN {col_name} {col_type}")
                    print(f"✅ Colonne '{col_name}' ajoutée avec succès")
                except Exception as e:
                    print(f"❌ Erreur ajout colonne '{col_name}': {e}")
            else:
                print(f"ℹ️ Colonne '{col_name}' existe déjà")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Mise à jour de la base de données terminée!")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la mise à jour: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🔧 MISE À JOUR DE LA BASE DE DONNÉES")
    print("=" * 50)
    update_database()