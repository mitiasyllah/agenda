import streamlit as st
import json
import os
import datetime
from models import Devoir, Matiere, RenduDevoir, StatutDevoir
import shutil

class DevoirManager:
    def __init__(self, user_manager=None):
        self.devoirs = []
        self.user_manager = user_manager
        self.data_file = "devoirs_data.json"
        self.consignes_dir = "devoirs_consignes"
        self.rendus_dir = "devoirs_rendus"
        
        # Créer les dossiers nécessaires
        os.makedirs(self.consignes_dir, exist_ok=True)
        os.makedirs(self.rendus_dir, exist_ok=True)
        
        self.load_devoirs()
    
    def load_devoirs(self):
        """Charge les devoirs depuis le fichier JSON"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                self.devoirs = []
                for devoir_data in data:
                    # Reconstruction des objets Matiere et Devoir
                    matiere_data = devoir_data['matiere']
                    matiere = Matiere(
                        matiere_data['nom'],
                        matiere_data['professeur'],
                        matiere_data['salle'],
                        matiere_data.get('couleur', '#3498db')
                    )
                    
                    devoir = Devoir(
                        devoir_data['titre'],
                        devoir_data['description'],
                        matiere,
                        datetime.datetime.fromisoformat(devoir_data['date_publication']),
                        datetime.datetime.fromisoformat(devoir_data['date_limite']),
                        devoir_data.get('fichier_consigne_path', ''),
                        devoir_data.get('created_by', '')
                    )
                    
                    devoir.created_at = datetime.datetime.fromisoformat(devoir_data['created_at'])
                    devoir.points_max = devoir_data.get('points_max', 20)
                    devoir.visible = devoir_data.get('visible', True)
                    
                    # Reconstruction des rendus
                    for rendu_data in devoir_data.get('rendus', []):
                        rendu = RenduDevoir(
                            rendu_data['username'],
                            rendu_data.get('fichier_path', ''),
                            rendu_data.get('commentaire', ''),
                            datetime.datetime.fromisoformat(rendu_data['timestamp'])
                        )
                        rendu.note = rendu_data.get('note')
                        rendu.commentaire_prof = rendu_data.get('commentaire_prof', '')
                        if rendu_data.get('date_correction'):
                            rendu.date_correction = datetime.datetime.fromisoformat(rendu_data['date_correction'])
                        
                        devoir.rendus.append(rendu)
                    
                    self.devoirs.append(devoir)
        except Exception as e:
            print(f"Erreur lors du chargement des devoirs: {e}")
            self.devoirs = []
    
    def save_devoirs(self):
        """Sauvegarde les devoirs dans le fichier JSON"""
        try:
            data = [devoir.to_dict() for devoir in self.devoirs]
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur lors de la sauvegarde des devoirs: {e}")
    
    def ajouter_devoir(self, titre, description, matiere, date_publication, date_limite, 
                      fichier_consigne=None, created_by=""):
        """Ajoute un nouveau devoir"""
        fichier_consigne_path = ""
        
        if fichier_consigne is not None:
            # Sauvegarder le fichier de consigne
            fichier_consigne_path = os.path.join(
                self.consignes_dir, 
                f"{len(self.devoirs)}_{fichier_consigne.name}"
            )
            with open(fichier_consigne_path, "wb") as f:
                f.write(fichier_consigne.getbuffer())
        
        devoir = Devoir(
            titre, description, matiere, date_publication, date_limite,
            fichier_consigne_path, created_by
        )
        
        self.devoirs.append(devoir)
        self.save_devoirs()
        return devoir
    
    def get_devoirs_pour_eleve(self, username):
        """Récupère les devoirs visibles pour un élève"""
        now = datetime.datetime.now()
        devoirs_visibles = []
        
        for devoir in self.devoirs:
            if devoir.visible and devoir.date_publication <= now:
                devoirs_visibles.append(devoir)
        
        return devoirs_visibles
    
    def get_devoirs_par_professeur(self, username):
        """Récupère les devoirs créés par un professeur"""
        return [d for d in self.devoirs if d.created_by == username]
    
    def rendre_devoir(self, devoir_index, username, fichier_rendu=None, commentaire=""):
        """Permet à un élève de rendre un devoir"""
        if 0 <= devoir_index < len(self.devoirs):
            devoir = self.devoirs[devoir_index]
            fichier_path = ""
            
            if fichier_rendu is not None:
                # Créer un dossier pour ce devoir s'il n'existe pas
                devoir_dir = os.path.join(self.rendus_dir, f"devoir_{devoir_index}")
                os.makedirs(devoir_dir, exist_ok=True)
                
                # Sauvegarder le fichier rendu
                fichier_path = os.path.join(
                    devoir_dir,
                    f"{username}_{fichier_rendu.name}"
                )
                with open(fichier_path, "wb") as f:
                    f.write(fichier_rendu.getbuffer())
            
            devoir.ajouter_rendu(username, fichier_path, commentaire)
            self.save_devoirs()
            return True
        return False
    
    def noter_devoir(self, devoir_index, username, note, commentaire_prof=""):
        """Permet au professeur de noter un devoir"""
        if 0 <= devoir_index < len(self.devoirs):
            devoir = self.devoirs[devoir_index]
            rendu = devoir.get_rendu_eleve(username)
            
            if rendu:
                rendu.note = note
                rendu.commentaire_prof = commentaire_prof
                rendu.date_correction = datetime.datetime.now()
                self.save_devoirs()
                return True
        return False
    
    def supprimer_devoir(self, devoir_index):
        """Supprime un devoir et ses fichiers associés"""
        if 0 <= devoir_index < len(self.devoirs):
            devoir = self.devoirs[devoir_index]
            
            # Supprimer le fichier de consigne
            if devoir.fichier_consigne_path and os.path.exists(devoir.fichier_consigne_path):
                os.remove(devoir.fichier_consigne_path)
            
            # Supprimer le dossier des rendus
            devoir_dir = os.path.join(self.rendus_dir, f"devoir_{devoir_index}")
            if os.path.exists(devoir_dir):
                shutil.rmtree(devoir_dir)
            
            del self.devoirs[devoir_index]
            self.save_devoirs()
            return True
        return False
    
    def get_statistiques_globales(self):
        """Retourne les statistiques globales des devoirs"""
        total_devoirs = len(self.devoirs)
        devoirs_actifs = len([d for d in self.devoirs if d.date_limite > datetime.datetime.now()])
        devoirs_expires = total_devoirs - devoirs_actifs
        
        return {
            'total': total_devoirs,
            'actifs': devoirs_actifs,
            'expires': devoirs_expires
        }