#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script d'installation et de configuration rapide de l'application
"""

import os
import sys
import subprocess
import shutil

def create_directories():
    """Crée la structure de dossiers nécessaire"""
    print("📁 Création des dossiers...")
    
    directories = [
        "assets",
        "backups",
        "exports",
        "database",
        "services",
        "ui",
        "scripts"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"  ✓ {directory}/")
        else:
            print(f"  ℹ {directory}/ existe déjà")
    
    # Créer un fichier __init__.py dans chaque dossier Python
    for directory in ["database", "services", "ui", "scripts"]:
        init_file = os.path.join(directory, "__init__.py")
        if not os.path.exists(init_file):
            with open(init_file, "w") as f:
                f.write("# Fichier d'initialisation du module\n")
            print(f"  ✓ {init_file}")


def install_dependencies():
    """Installe les dépendances Python"""
    print("\n📦 Installation des dépendances...")
    
    dependencies = [
        "PyQt6",
        "matplotlib",
        "openpyxl",
        "pyinstaller"
    ]
    
    for dep in dependencies:
        try:
            print(f"  Installation de {dep}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"  ✓ {dep} installé")
        except subprocess.CalledProcessError as e:
            print(f"  ✗ Erreur installation {dep}: {e}")


def create_default_logo():
    """Crée un logo par défaut simple"""
    print("\n🖼️ Création du logo par défaut...")
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Créer une image simple
        img = Image.new('RGB', (200, 200), color='#2196F3')
        draw = ImageDraw.Draw(img)
        
        # Dessiner un carré blanc
        draw.rectangle([40, 40, 160, 160], fill='white', outline=None)
        
        # Ajouter du texte
        try:
            font = ImageFont.truetype("arial.ttf", 60)
        except:
            font = ImageFont.load_default()
        
        draw.text((70, 70), "🏪", fill='#2196F3', font=font)
        
        # Sauvegarder
        img.save('assets/logo.png')
        print("  ✓ Logo créé dans assets/logo.png")
        
        # Créer aussi une icône pour l'application
        icon_sizes = [(16,16), (32,32), (48,48), (64,64), (128,128)]
        icons = []
        
        for size in icon_sizes:
            icon = Image.new('RGBA', size, color='#2196F3')
            icons.append(icon)
        
        # Sauvegarder comme .ico
        img.save('assets/app_icon.ico', format='ICO', sizes=icon_sizes)
        print("  ✓ Icône créée dans assets/app_icon.ico")
        
    except ImportError:
        print("  ⚠ PIL/Pillow non installé, création d'un logo texte")
        with open('assets/logo.txt', 'w') as f:
            f.write("Logo par défaut - Installez Pillow pour générer une image")
        print("  ℹ Fichier texte créé à la place")
    except Exception as e:
        print(f"  ✗ Erreur création logo: {e}")


def init_database():
    """Initialise la base de données"""
    print("\n🗄️ Initialisation de la base de données...")
    
    try:
        # Importer et exécuter le script de chargement des données
        sys.path.append('.')
        from scripts.load_demo_data import DemoDataLoader
        
        loader = DemoDataLoader()
        loader.load_all()
        
    except ImportError as e:
        print(f"  ✗ Erreur import: {e}")
        print("  ℹ Assurez-vous que le fichier scripts/load_demo_data.py existe")
    except Exception as e:
        print(f"  ✗ Erreur initialisation: {e}")


def create_readme():
    """Crée un fichier README.md"""
    print("\n📝 Création du fichier README...")
    
    readme_content = """# Application de Gestion de Boutique

Application desktop professionnelle de gestion de boutique développée en Python avec PyQt6.

## 🚀 Fonctionnalités

- 🔐 Authentification multi-utilisateurs (Admin/Employé)
- 📊 Tableau de bord avec graphiques dynamiques
- 📦 Gestion complète des produits et catégories
- 💰 Interface de vente avec génération de factures
- 📈 Statistiques et rapports
- 📤 Export Excel
- 💾 Sauvegarde automatique
- 🎨 Personnalisation (logo, thème, etc.)

## 📋 Prérequis

- Python 3.8 ou supérieur
- PyQt6
- matplotlib
- openpyxl

## 🔧 Installation

1. Clonez le dépôt ou extrayez les fichiers
2. Exécutez le script d'installation :
   ```bash
   python setup.py