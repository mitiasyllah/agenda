import hashlib
import json
import os
import base64
from PIL import Image
import io

class UserManager:
    def __init__(self):
        self.users_file = "users.json"
        self.profile_images_dir = "profile_images"
        self.create_profile_images_dir()
        self.load_users()
    
    def create_profile_images_dir(self):
        if not os.path.exists(self.profile_images_dir):
            os.makedirs(self.profile_images_dir)
    
    def load_users(self):
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r', encoding='utf-8') as f:
                self.users = json.load(f)
        else:
            # Utilisateurs par défaut
            self.users = {
                "admin": {
                    "password": self.hash_password("admin123"),
                    "role": "admin",
                    "profile_image": None,
                    "full_name": "Administrateur",
                    "email": "admin@school.com"
                },
                "prof1": {
                    "password": self.hash_password("prof123"),
                    "role": "professeur",
                    "profile_image": None,
                    "full_name": "Professeur Martin",
                    "email": "martin@school.com"
                },
                "eleve1": {
                    "password": self.hash_password("eleve123"),
                    "role": "eleve",
                    "profile_image": None,
                    "full_name": "Élève Dupont",
                    "email": "dupont@school.com"
                }
            }
            self.save_users()
    
    def save_users(self):
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, indent=2, ensure_ascii=False)
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_user(self, username, password):
        if username in self.users:
            return self.users[username]["password"] == self.hash_password(password)
        return False
    
    def add_user(self, username, password, role="eleve", full_name="", email=""):
        if username not in self.users:
            self.users[username] = {
                "password": self.hash_password(password),
                "role": role,
                "profile_image": None,
                "full_name": full_name or username,
                "email": email
            }
            self.save_users()
            return True
        return False

    def get_user_info(self, username):
        return self.users.get(username, {})

    def update_profile_image(self, username, image_file):
        """Sauvegarde une image de profil pour un utilisateur"""
        try:
            # Ouvrir et redimensionner l'image
            image = Image.open(image_file)
            # Redimensionner à 150x150 pixels
            image = image.resize((150, 150), Image.Resampling.LANCZOS)
            
            # Convertir en RGB si nécessaire
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Sauvegarder l'image
            image_path = os.path.join(self.profile_images_dir, f"{username}_profile.jpg")
            image.save(image_path, "JPEG", quality=85)
            
            # Mettre à jour les données utilisateur
            if username in self.users:
                self.users[username]["profile_image"] = image_path
                self.save_users()
                return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde de l'image: {e}")
        return False

    def get_profile_image_path(self, username):
        """Retourne le chemin de l'image de profil d'un utilisateur"""
        user_info = self.get_user_info(username)
        return user_info.get("profile_image")

    def get_users_by_role(self, role):
        """Retourne tous les utilisateurs d'un rôle donné"""
        return {username: info for username, info in self.users.items() 
                if info.get("role") == role}

    def update_user_info(self, username, full_name=None, email=None):
        """Met à jour les informations d'un utilisateur"""
        if username in self.users:
            if full_name is not None:
                self.users[username]["full_name"] = full_name
            if email is not None:
                self.users[username]["email"] = email
            self.save_users()
            return True
        return False