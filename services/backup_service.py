import shutil
import os
from datetime import datetime
import sqlite3
from threading import Timer
import zipfile

class BackupService:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.backup_folder = "backups"
        
        # Créer le dossier de backups s'il n'existe pas
        if not os.path.exists(self.backup_folder):
            os.makedirs(self.backup_folder)
    
    def create_backup(self):
        """Crée une sauvegarde de la base de données"""
        try:
            # Nom du fichier de backup
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp}.db"
            backup_path = os.path.join(self.backup_folder, backup_filename)
            
            # Copier le fichier de base de données
            shutil.copy2(self.db_manager.db_path, backup_path)
            
            # Créer une archive ZIP pour économiser de l'espace
            zip_filename = f"backup_{timestamp}.zip"
            zip_path = os.path.join(self.backup_folder, zip_filename)
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(backup_path, backup_filename)
            
            # Supprimer le fichier .db non compressé
            os.remove(backup_path)
            
            # Nettoyer les anciens backups (garder seulement les 30 derniers)
            self.cleanup_old_backups(30)
            
            return True, zip_path
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            return False, str(e)
    
    def restore_backup(self, backup_path):
        """Restaure une sauvegarde"""
        try:
            # Vérifier si c'est un fichier zip
            if backup_path.endswith('.zip'):
                # Extraire le fichier
                with zipfile.ZipFile(backup_path, 'r') as zipf:
                    # Trouver le fichier .db dans le zip
                    db_files = [f for f in zipf.namelist() if f.endswith('.db')]
                    if not db_files:
                        return False, "Aucun fichier de base de données trouvé dans l'archive"
                    
                    # Extraire dans un dossier temporaire
                    temp_dir = os.path.join(self.backup_folder, "temp")
                    if not os.path.exists(temp_dir):
                        os.makedirs(temp_dir)
                    
                    zipf.extract(db_files[0], temp_dir)
                    extracted_db = os.path.join(temp_dir, db_files[0])
                    
                    # Remplacer la base de données actuelle
                    shutil.copy2(extracted_db, self.db_manager.db_path)
                    
                    # Nettoyer
                    shutil.rmtree(temp_dir)
            else:
                # C'est déjà un fichier .db
                shutil.copy2(backup_path, self.db_manager.db_path)
            
            return True, "Restauration réussie"
        except Exception as e:
            print(f"Erreur lors de la restauration: {e}")
            return False, str(e)
    
    def get_backups_list(self):
        """Récupère la liste des sauvegardes disponibles"""
        backups = []
        for file in os.listdir(self.backup_folder):
            if file.startswith("backup_") and (file.endswith('.zip') or file.endswith('.db')):
                file_path = os.path.join(self.backup_folder, file)
                stat = os.stat(file_path)
                
                # Extraire la date du nom du fichier
                date_str = file.replace("backup_", "").replace(".zip", "").replace(".db", "")
                try:
                    backup_date = datetime.strptime(date_str, "%Y%m%d_%H%M%S")
                except:
                    backup_date = datetime.fromtimestamp(stat.st_mtime)
                
                backups.append({
                    'filename': file,
                    'path': file_path,
                    'date': backup_date,
                    'size': stat.st_size,
                    'type': 'ZIP' if file.endswith('.zip') else 'DB'
                })
        
        # Trier par date (plus récent d'abord)
        backups.sort(key=lambda x: x['date'], reverse=True)
        return backups
    
    def cleanup_old_backups(self, keep_count):
        """Supprime les anciennes sauvegardes"""
        backups = self.get_backups_list()
        
        if len(backups) > keep_count:
            for backup in backups[keep_count:]:
                try:
                    os.remove(backup['path'])
                    print(f"Ancien backup supprimé: {backup['filename']}")
                except Exception as e:
                    print(f"Erreur lors de la suppression: {e}")
    
    def schedule_auto_backup(self):
        """Planifie une sauvegarde automatique quotidienne"""
        def backup_job():
            self.create_backup()
            # Reprogrammer pour le lendemain
            self.schedule_auto_backup()
        
        # Calculer le temps jusqu'à minuit
        now = datetime.now()
        midnight = datetime(now.year, now.month, now.day, 23, 59, 59)
        if now > midnight:
            midnight = datetime(now.year, now.month, now.day + 1, 23, 59, 59)
        
        seconds_until_midnight = (midnight - now).total_seconds()
        
        # Programmer la sauvegarde
        timer = Timer(seconds_until_midnight, backup_job)
        timer.daemon = True
        timer.start()