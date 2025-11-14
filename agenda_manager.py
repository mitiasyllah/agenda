import datetime
import json
import os
import calendar
from typing import List, Dict
from models import Matiere, Evenement, ReponseEleve, StatutReponse, Notification, Devoir, RenduDevoir, StatutDevoir

class AgendaManager:
    def __init__(self, user_manager=None):
        self.evenements = []
        self.matieres = []
        self.notifications = []
        self.devoirs = []  # Nouvelle liste pour les devoirs
        self.user_manager = user_manager
        self.charger_donnees()

    def ajouter_matiere(self, nom: str, professeur: str, salle: str, couleur: str):
        matiere = Matiere(nom, professeur, salle, couleur)
        self.matieres.append(matiere)
        self.sauvegarder_donnees()
        return matiere

    def ajouter_evenement(self, matiere: Matiere, date_debut: datetime.datetime,
                          date_fin: datetime.datetime, description: str, created_by: str = ""):
        evenement = Evenement(matiere, date_debut, date_fin, description, created_by=created_by)
        self.evenements.append(evenement)
        
        # Créer une notification pour tous les élèves
        if self.user_manager and created_by:
            self.creer_notification_nouvel_evenement(evenement, created_by)
        
        self.sauvegarder_donnees()
        return evenement

    def creer_notification_nouvel_evenement(self, evenement: Evenement, created_by: str):
        """Crée des notifications pour tous les élèves quand un prof ajoute un événement"""
        eleves = self.user_manager.get_users_by_role("eleve")
        message = f"📚 Nouvel emploi du temps: {evenement.matiere.nom} le {evenement.date_debut.strftime('%d/%m/%Y à %H:%M')} par {created_by}"
        
        for username in eleves:
            notification = Notification(
                message=message,
                type_notif="info",
                destinataire=username,
                evenement_id=str(len(self.evenements) - 1)  # Simple ID basé sur l'index
            )
            self.notifications.append(notification)

    def repondre_evenement(self, evenement_index: int, username: str, statut: StatutReponse):
        """Permet à un élève de répondre à un événement"""
        if 0 <= evenement_index < len(self.evenements):
            self.evenements[evenement_index].set_reponse_eleve(username, statut)
            self.sauvegarder_donnees()
            return True
        return False

    def get_notifications_utilisateur(self, username: str, non_lues_seulement=False):
        """Récupère les notifications d'un utilisateur"""
        notifications = [n for n in self.notifications if n.destinataire == username]
        if non_lues_seulement:
            notifications = [n for n in notifications if not n.lu]
        return sorted(notifications, key=lambda x: x.timestamp, reverse=True)

    def marquer_notification_lue(self, notification_index: int):
        """Marque une notification comme lue"""
        if 0 <= notification_index < len(self.notifications):
            self.notifications[notification_index].lu = True
            self.sauvegarder_donnees()

    def get_statistiques_evenement(self, evenement_index: int):
        """Retourne les statistiques de réponses pour un événement"""
        if 0 <= evenement_index < len(self.evenements):
            return self.evenements[evenement_index].get_statistiques_reponses()
        return {}

    def modifier_evenement(self, index: int, matiere: Matiere = None, date_debut: datetime.datetime = None,
                           date_fin: datetime.datetime = None, description: str = None):
        if 0 <= index < len(self.evenements):
            if matiere:
                self.evenements[index].matiere = matiere
            if date_debut:
                self.evenements[index].date_debut = date_debut
            if date_fin:
                self.evenements[index].date_fin = date_fin
            if description is not None:
                self.evenements[index].description = description
            self.sauvegarder_donnees()

    def supprimer_evenement(self, index: int):
        if 0 <= index < len(self.evenements):
            self.evenements.pop(index)
            self.sauvegarder_donnees()

    def supprimer_matiere(self, index: int):
        if 0 <= index < len(self.matieres):
            # Supprimer aussi les événements associés
            matiere_a_supprimer = self.matieres[index]
            self.evenements = [e for e in self.evenements if e.matiere.nom != matiere_a_supprimer.nom]
            self.matieres.pop(index)
            self.sauvegarder_donnees()

    def get_evenements_par_jour(self, date: datetime.datetime):
        return [e for e in self.evenements if e.date_debut.date() == date.date()]

    def get_evenements_semaine(self, date_reference: datetime.datetime):
        debut_semaine = date_reference - datetime.timedelta(days=date_reference.weekday())
        fin_semaine = debut_semaine + datetime.timedelta(days=6)

        evenements_semaine = []
        for i in range(7):
            jour = debut_semaine + datetime.timedelta(days=i)
            evenements_jour = self.get_evenements_par_jour(jour)
            evenements_semaine.append({
                'date': jour,
                'evenements': sorted(evenements_jour, key=lambda x: x.date_debut)
            })

        return evenements_semaine

    def get_evenements_mois(self, annee: int, mois: int):
        evenements_mois = {}
        cal = calendar.monthcalendar(annee, mois)
        for semaine in cal:
            for jour in semaine:
                if jour != 0:
                    date = datetime.datetime(annee, mois, jour)
                    evenements_mois[jour] = self.get_evenements_par_jour(date)
        return evenements_mois

    def rechercher_evenements(self, query: str):
        query_lower = query.lower()
        return [e for e in self.evenements if query_lower in e.matiere.nom.lower() or
                query_lower in e.matiere.professeur.lower() or
                query_lower in e.description.lower()]

    def sauvegarder_donnees(self):
        data = {
            "matieres": [m.to_dict() for m in self.matieres],
            "evenements": [e.to_dict() for e in self.evenements],
            "notifications": [n.to_dict() for n in self.notifications],
            "devoirs": [d.to_dict() for d in self.devoirs]  # Sauvegarder les devoirs
        }

        with open("agenda_data.json", 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def charger_donnees(self):
        try:
            if os.path.exists("agenda_data.json"):
                with open("agenda_data.json", 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.matieres = []
                self.evenements = []
                self.notifications = []
                self.devoirs = []

                # Charger les matières
                for matiere_data in data.get("matieres", []):
                    matiere = Matiere(
                        matiere_data["nom"],
                        matiere_data["professeur"],
                        matiere_data["salle"],
                        matiere_data.get("couleur", "#3498db")
                    )
                    self.matieres.append(matiere)

                # Charger les événements
                for event_data in data.get("evenements", []):
                    matiere_data = event_data["matiere"]
                    # Trouver la matière correspondante
                    matiere_trouvee = None
                    for m in self.matieres:
                        if (m.nom == matiere_data["nom"] and
                                m.professeur == matiere_data["professeur"]):
                            matiere_trouvee = m
                            break

                    if matiere_trouvee:
                        # Charger les réponses des élèves
                        reponses_eleves = []
                        for reponse_data in event_data.get("reponses_eleves", []):
                            reponse = ReponseEleve(
                                reponse_data["username"],
                                StatutReponse(reponse_data["statut"]),
                                datetime.datetime.fromisoformat(reponse_data["timestamp"])
                            )
                            reponses_eleves.append(reponse)

                        evenement = Evenement(
                            matiere_trouvee,
                            datetime.datetime.fromisoformat(event_data["date_debut"]),
                            datetime.datetime.fromisoformat(event_data["date_fin"]),
                            event_data.get("description", ""),
                            reponses_eleves,
                            event_data.get("created_by", "")
                        )
                        
                        # Restaurer la date de création si disponible
                        if "created_at" in event_data:
                            evenement.created_at = datetime.datetime.fromisoformat(event_data["created_at"])
                        
                        self.evenements.append(evenement)

                # Charger les notifications
                for notif_data in data.get("notifications", []):
                    notification = Notification(
                        notif_data["message"],
                        notif_data["type_notif"],
                        notif_data["destinataire"],
                        datetime.datetime.fromisoformat(notif_data["timestamp"]),
                        notif_data.get("evenement_id")
                    )
                    notification.lu = notif_data.get("lu", False)
                    self.notifications.append(notification)

                # Charger les devoirs
                for devoir_data in data.get("devoirs", []):
                    matiere_data = devoir_data["matiere"]
                    # Trouver la matière correspondante
                    matiere_trouvee = None
                    for m in self.matieres:
                        if (m.nom == matiere_data["nom"] and
                                m.professeur == matiere_data["professeur"]):
                            matiere_trouvee = m
                            break

                    if matiere_trouvee:
                        # Charger les rendus des élèves
                        rendus_eleves = []
                        for rendu_data in devoir_data.get("rendus_eleves", []):
                            rendu = RenduDevoir(
                                rendu_data["username"],
                                rendu_data["fichier_path"],
                                rendu_data.get("commentaire", ""),
                                datetime.datetime.fromisoformat(rendu_data["date_rendu"]),
                                rendu_data.get("note", None),
                                rendu_data.get("commentaire_prof", ""),
                                datetime.datetime.fromisoformat(rendu_data["date_correction"]) if rendu_data.get("date_correction") else None
                            )
                            rendus_eleves.append(rendu)

                        devoir = Devoir(
                            devoir_data["titre"],
                            devoir_data["description"],
                            matiere_trouvee,
                            datetime.datetime.fromisoformat(devoir_data["date_publication"]),
                            datetime.datetime.fromisoformat(devoir_data["date_limite"]),
                            devoir_data.get("fichier_consigne_path", ""),
                            rendus_eleves,
                            devoir_data.get("created_by", "")
                        )
                        
                        # Restaurer la date de création si disponible
                        if "created_at" in devoir_data:
                            devoir.created_at = datetime.datetime.fromisoformat(devoir_data["created_at"])
                        
                        self.devoirs.append(devoir)

        except Exception as e:
            import streamlit as st
            st.error(f"Erreur lors du chargement: {e}")

    def ajouter_devoir(self, titre: str, description: str, matiere: Matiere, 
                      date_publication: datetime.datetime, date_limite: datetime.datetime,
                      fichier_consigne_path: str = "", created_by: str = ""):
        """Ajoute un nouveau devoir"""
        devoir = Devoir(titre, description, matiere, date_publication, date_limite, 
                       fichier_consigne_path, created_by)
        self.devoirs.append(devoir)
        
        # Créer une notification pour tous les élèves
        if self.user_manager and created_by:
            self.creer_notification_nouveau_devoir(devoir, created_by)
        
        self.sauvegarder_donnees()
        return devoir

    def creer_notification_nouveau_devoir(self, devoir: Devoir, created_by: str):
        """Crée des notifications pour tous les élèves quand un prof ajoute un devoir"""
        eleves = self.user_manager.get_users_by_role("eleve")
        message = f"📝 Nouveau devoir: {devoir.titre} en {devoir.matiere.nom} - À rendre avant le {devoir.date_limite.strftime('%d/%m/%Y à %H:%M')}"
        
        for username in eleves:
            notification = Notification(
                message=message,
                type_notif="warning",
                destinataire=username,
                evenement_id=f"devoir_{len(self.devoirs) - 1}"
            )
            self.notifications.append(notification)

    def rendre_devoir(self, devoir_index: int, username: str, fichier_path: str = "", commentaire: str = ""):
        """Permet à un élève de rendre un devoir"""
        if 0 <= devoir_index < len(self.devoirs):
            self.devoirs[devoir_index].ajouter_rendu(username, fichier_path, commentaire)
            
            # Notification au professeur
            prof_username = self.devoirs[devoir_index].created_by
            user_info = self.user_manager.get_user_info(username)
            nom_complet = user_info.get('full_name', username)
            
            notification = Notification(
                message=f"📥 {nom_complet} a rendu le devoir '{self.devoirs[devoir_index].titre}'",
                type_notif="success",
                destinataire=prof_username,
                evenement_id=f"rendu_{devoir_index}_{username}"
            )
            self.notifications.append(notification)
            
            self.sauvegarder_donnees()
            return True
        return False

    def noter_devoir(self, devoir_index: int, username: str, note: float, commentaire_prof: str = ""):
        """Permet au professeur de noter un devoir"""
        if 0 <= devoir_index < len(self.devoirs):
            devoir = self.devoirs[devoir_index]
            rendu = devoir.get_rendu_eleve(username)
            if rendu:
                rendu.note = note
                rendu.commentaire_prof = commentaire_prof
                rendu.date_correction = datetime.datetime.now()
                
                # Notification à l'élève
                user_info = self.user_manager.get_user_info(username)
                notification = Notification(
                    message=f"📊 Votre devoir '{devoir.titre}' a été noté: {note}/{devoir.points_max}",
                    type_notif="info",
                    destinataire=username,
                    evenement_id=f"note_{devoir_index}_{username}"
                )
                self.notifications.append(notification)
                
                self.sauvegarder_donnees()
                return True
        return False

    def get_devoirs_eleve(self, username: str):
        """Récupère tous les devoirs visibles pour un élève"""
        devoirs_eleve = []
        now = datetime.datetime.now()
        
        for devoir in self.devoirs:
            if devoir.visible and devoir.date_publication <= now:
                devoirs_eleve.append(devoir)
        
        return sorted(devoirs_eleve, key=lambda x: x.date_limite)

    def get_devoirs_professeur(self, username: str):
        """Récupère tous les devoirs créés par un professeur"""
        return [d for d in self.devoirs if d.created_by == username]

    def get_devoirs_par_matiere(self, matiere_nom: str):
        """Récupère tous les devoirs d'une matière donnée"""
        return [d for d in self.devoirs if d.matiere.nom == matiere_nom]

    def supprimer_devoir(self, index: int):
        """Supprime un devoir"""
        if 0 <= index < len(self.devoirs):
            devoir = self.devoirs[index]
            # Supprimer les fichiers associés si nécessaire
            # TODO: Gérer la suppression des fichiers physiques
            self.devoirs.pop(index)
            self.sauvegarder_donnees()

    def get_statistiques_cours_professeur(self, username: str):
        """Récupère les statistiques de participation aux cours pour un professeur"""
        stats_cours = {}
        
        for i, event in enumerate(self.evenements):
            if event.created_by == username:
                stats_reponses = event.get_statistiques_reponses()
                eleves = self.user_manager.get_users_by_role("eleve") if self.user_manager else []
                
                stats_cours[i] = {
                    'event': event,
                    'stats': stats_reponses,
                    'total_eleves': len(eleves),
                    'taux_participation': len(event.reponses_eleves) / max(len(eleves), 1) * 100
                }
        
        return stats_cours