import datetime
from enum import Enum

class StatutReponse(Enum):
    NON_REPONDU = "non_repondu"
    J_Y_VAIS = "j_y_vais"
    J_Y_VAIS_PAS = "j_y_vais_pas"

class StatutDevoir(Enum):
    EN_ATTENTE = "en_attente"
    RENDU = "rendu"
    EN_RETARD = "en_retard"
    NOTE = "note"

class Matiere:
    def __init__(self, nom: str, professeur: str, salle: str, couleur: str = "#3498db"):
        self.nom = nom
        self.professeur = professeur
        self.salle = salle
        self.couleur = couleur

    def to_dict(self):
        return {
            "nom": self.nom,
            "professeur": self.professeur,
            "salle": self.salle,
            "couleur": self.couleur
        }

class ReponseEleve:
    def __init__(self, username: str, statut: StatutReponse = StatutReponse.NON_REPONDU, 
                 timestamp: datetime.datetime = None):
        self.username = username
        self.statut = statut
        self.timestamp = timestamp or datetime.datetime.now()

    def to_dict(self):
        return {
            "username": self.username,
            "statut": self.statut.value,
            "timestamp": self.timestamp.isoformat()
        }

class RenduDevoir:
    """Représente le rendu d'un devoir par un élève"""
    def __init__(self, username: str, fichier_path: str = "", 
                 commentaire: str = "", timestamp: datetime.datetime = None):
        self.username = username
        self.fichier_path = fichier_path
        self.commentaire = commentaire
        self.timestamp = timestamp or datetime.datetime.now()
        self.note = None
        self.commentaire_prof = ""
        self.date_correction = None

    def to_dict(self):
        return {
            "username": self.username,
            "fichier_path": self.fichier_path,
            "commentaire": self.commentaire,
            "timestamp": self.timestamp.isoformat(),
            "note": self.note,
            "commentaire_prof": self.commentaire_prof,
            "date_correction": self.date_correction.isoformat() if self.date_correction else None
        }

class Devoir:
    """Représente un devoir assigné par un professeur"""
    def __init__(self, titre: str, description: str, matiere: Matiere,
                 date_publication: datetime.datetime, date_limite: datetime.datetime,
                 fichier_consigne_path: str = "", created_by: str = ""):
        self.titre = titre
        self.description = description
        self.matiere = matiere
        self.date_publication = date_publication
        self.date_limite = date_limite
        self.fichier_consigne_path = fichier_consigne_path
        self.created_by = created_by
        self.created_at = datetime.datetime.now()
        self.rendus = []  # Liste de RenduDevoir
        self.points_max = 20
        self.visible = True

    def get_rendu_eleve(self, username: str):
        """Récupère le rendu d'un élève spécifique"""
        for rendu in self.rendus:
            if rendu.username == username:
                return rendu
        return None

    def ajouter_rendu(self, username: str, fichier_path: str = "", commentaire: str = ""):
        """Ajoute ou met à jour le rendu d'un élève"""
        rendu_existant = self.get_rendu_eleve(username)
        if rendu_existant:
            rendu_existant.fichier_path = fichier_path
            rendu_existant.commentaire = commentaire
            rendu_existant.timestamp = datetime.datetime.now()
        else:
            nouveau_rendu = RenduDevoir(username, fichier_path, commentaire)
            self.rendus.append(nouveau_rendu)

    def get_statut_pour_eleve(self, username: str):
        """Détermine le statut du devoir pour un élève donné"""
        rendu = self.get_rendu_eleve(username)
        now = datetime.datetime.now()
        
        if rendu and rendu.note is not None:
            return StatutDevoir.NOTE
        elif rendu and rendu.fichier_path:
            if rendu.timestamp > self.date_limite:
                return StatutDevoir.EN_RETARD
            else:
                return StatutDevoir.RENDU
        elif now > self.date_limite:
            return StatutDevoir.EN_RETARD
        else:
            return StatutDevoir.EN_ATTENTE

    def get_statistiques_rendus(self):
        """Retourne les statistiques des rendus"""
        stats = {
            StatutDevoir.EN_ATTENTE: 0,
            StatutDevoir.RENDU: 0,
            StatutDevoir.EN_RETARD: 0,
            StatutDevoir.NOTE: 0
        }
        
        # Il faudrait connaître la liste des élèves pour calculer correctement
        # Pour l'instant on compte juste les rendus existants
        for rendu in self.rendus:
            if rendu.note is not None:
                stats[StatutDevoir.NOTE] += 1
            elif rendu.fichier_path:
                if rendu.timestamp > self.date_limite:
                    stats[StatutDevoir.EN_RETARD] += 1
                else:
                    stats[StatutDevoir.RENDU] += 1
        
        return stats

    def to_dict(self):
        return {
            "titre": self.titre,
            "description": self.description,
            "matiere": self.matiere.to_dict(),
            "date_publication": self.date_publication.isoformat(),
            "date_limite": self.date_limite.isoformat(),
            "fichier_consigne_path": self.fichier_consigne_path,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
            "rendus": [r.to_dict() for r in self.rendus],
            "points_max": self.points_max,
            "visible": self.visible
        }

class Evenement:
    def __init__(self, matiere: Matiere, date_debut: datetime.datetime,
                 date_fin: datetime.datetime, description: str = "", 
                 reponses_eleves: list = None, created_by: str = ""):
        self.matiere = matiere
        self.date_debut = date_debut
        self.date_fin = date_fin
        self.description = description
        self.reponses_eleves = reponses_eleves or []  # Liste de ReponseEleve
        self.created_by = created_by  # Professeur qui a créé l'événement
        self.created_at = datetime.datetime.now()

    def get_reponse_eleve(self, username: str):
        for reponse in self.reponses_eleves:
            if reponse.username == username:
                return reponse
        return None

    def set_reponse_eleve(self, username: str, statut: StatutReponse):
        # Chercher si l'élève a déjà répondu
        for i, reponse in enumerate(self.reponses_eleves):
            if reponse.username == username:
                self.reponses_eleves[i] = ReponseEleve(username, statut)
                return
        # Si pas de réponse existante, en créer une nouvelle
        self.reponses_eleves.append(ReponseEleve(username, statut))

    def get_statistiques_reponses(self):
        stats = {
            StatutReponse.J_Y_VAIS: 0,
            StatutReponse.J_Y_VAIS_PAS: 0,
            StatutReponse.NON_REPONDU: 0
        }
        for reponse in self.reponses_eleves:
            stats[reponse.statut] += 1
        return stats

    def to_dict(self):
        return {
            "matiere": self.matiere.to_dict(),
            "date_debut": self.date_debut.isoformat(),
            "date_fin": self.date_fin.isoformat(),
            "description": self.description,
            "reponses_eleves": [r.to_dict() for r in self.reponses_eleves],
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat()
        }

class Notification:
    def __init__(self, message: str, type_notif: str = "info", 
                 destinataire: str = "", timestamp: datetime.datetime = None,
                 evenement_id: str = None):
        self.message = message
        self.type_notif = type_notif  # "info", "warning", "success", "error"
        self.destinataire = destinataire
        self.timestamp = timestamp or datetime.datetime.now()
        self.lu = False
        self.evenement_id = evenement_id

    def to_dict(self):
        return {
            "message": self.message,
            "type_notif": self.type_notif,
            "destinataire": self.destinataire,
            "timestamp": self.timestamp.isoformat(),
            "lu": self.lu,
            "evenement_id": self.evenement_id
        }