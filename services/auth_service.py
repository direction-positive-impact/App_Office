import hashlib
from datetime import datetime
from database.db_manager import DatabaseManager
from database.models import User

class AuthService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def _hash_password(self, password: str) -> str:
        """Hache un mot de passe"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username: str, password: str) -> User:
        """Authentifie un utilisateur"""
        password_hash = self._hash_password(password)
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM users 
                WHERE username = ? AND password_hash = ? AND is_active = 1
            ''', (username, password_hash))
            
            row = cursor.fetchone()
            if row:
                # Mettre à jour la dernière connexion
                cursor.execute('''
                    UPDATE users SET last_login = ? WHERE id = ?
                ''', (datetime.now(), row['id']))
                
                return User(
                    id=row['id'],
                    username=row['username'],
                    role=row['role'],
                    full_name=row['full_name'],
                    email=row['email'],
                    is_active=bool(row['is_active']),
                    created_at=row['created_at'],
                    last_login=row['last_login']
                )
            return None
    
    def get_all_users(self) -> list[User]:
        """Récupère tous les utilisateurs"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users ORDER BY username')
            return [self._row_to_user(row) for row in cursor.fetchall()]
    
    def create_user(self, user: User, password: str) -> bool:
        """Crée un nouvel utilisateur"""
        try:
            password_hash = self._hash_password(password)
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (username, password_hash, role, full_name, email, is_active)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (user.username, password_hash, user.role, user.full_name, 
                      user.email, user.is_active))
                return True
        except Exception as e:
            print(f"Erreur création utilisateur: {e}")
            return False
    
    def update_user(self, user: User, new_password: str = None) -> bool:
        """Met à jour un utilisateur"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                if new_password:
                    password_hash = self._hash_password(new_password)
                    cursor.execute('''
                        UPDATE users 
                        SET username=?, role=?, full_name=?, email=?, is_active=?,
                            password_hash=?
                        WHERE id=?
                    ''', (user.username, user.role, user.full_name, user.email,
                          user.is_active, password_hash, user.id))
                else:
                    cursor.execute('''
                        UPDATE users 
                        SET username=?, role=?, full_name=?, email=?, is_active=?
                        WHERE id=?
                    ''', (user.username, user.role, user.full_name, user.email,
                          user.is_active, user.id))
                return True
        except Exception as e:
            print(f"Erreur mise à jour utilisateur: {e}")
            return False
    
    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
                return True
        except Exception as e:
            print(f"Erreur suppression utilisateur: {e}")
            return False
    
    def _row_to_user(self, row) -> User:
        """Convertit une ligne SQL en objet User"""
        return User(
            id=row['id'],
            username=row['username'],
            role=row['role'],
            full_name=row['full_name'],
            email=row['email'],
            is_active=bool(row['is_active']),
            created_at=row['created_at'],
            last_login=row['last_login']
        )