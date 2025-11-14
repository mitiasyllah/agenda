import streamlit as st
import datetime
import calendar
from models import StatutReponse
from PIL import Image
import os
import hashlib

class CalendarViews:
    def __init__(self, agenda_manager, user_manager):
        self.agenda_manager = agenda_manager
        self.user_manager = user_manager

    def _generate_unique_key(self, base_key, event, context="", event_index=None):
        """Génère une clé unique pour éviter les doublons"""
        import time
        import random
        
        # Utiliser l'index de l'événement, le timestamp et un élément aléatoire
        timestamp_part = str(int(time.time() * 1000))[-6:]  # Derniers 6 chiffres du timestamp
        index_part = str(event_index) if event_index is not None else "0"
        random_part = str(random.randint(1000, 9999))
        
        # Créer une clé unique combinant tous les éléments
        unique_key = f"{base_key}_{index_part}_{context}_{timestamp_part}_{random_part}"
        return unique_key

    def show_profile_section(self, username):
        """Affiche la section profil avec photo"""
        user_info = self.user_manager.get_user_info(username)
        
        with st.sidebar:
            st.markdown("### 👤 Mon Profil")
            
            # Photo de profil
            profile_image_path = self.user_manager.get_profile_image_path(username)
            if profile_image_path and os.path.exists(profile_image_path):
                image = Image.open(profile_image_path)
                st.image(image, width=150, caption=user_info.get('full_name', username))
            else:
                st.image("https://via.placeholder.com/150x150?text=👤", width=150, 
                        caption=user_info.get('full_name', username))
            
            # Upload nouvelle photo
            if st.button("📸 Changer la photo"):
                st.session_state.show_photo_upload = True
            
            if st.session_state.get('show_photo_upload', False):
                uploaded_file = st.file_uploader(
                    "Choisir une nouvelle photo de profil",
                    type=['png', 'jpg', 'jpeg'],
                    key="profile_upload"
                )
                
                if uploaded_file is not None:
                    if self.user_manager.update_profile_image(username, uploaded_file):
                        st.success("Photo mise à jour !")
                        st.session_state.show_photo_upload = False
                        st.rerun()
                    else:
                        st.error("Erreur lors de la mise à jour")

            st.markdown(f"**Rôle:** {user_info.get('role', 'Utilisateur')}")
            st.markdown(f"**Email:** {user_info.get('email', 'Non renseigné')}")

    def show_notifications_panel(self, username):
        """Affiche le panneau de notifications amélioré"""
        notifications = self.agenda_manager.get_notifications_utilisateur(username)
        non_lues = self.agenda_manager.get_notifications_utilisateur(username, non_lues_seulement=True)
        
        # Notification toast en haut de page si il y a des notifications non lues
        if non_lues:
            st.info(f"🔔 Vous avez {len(non_lues)} nouvelle(s) notification(s) !")
        
        with st.sidebar:
            # Badge de notification avec compteur
            if len(non_lues) > 0:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(45deg, #ff6b6b, #ee5a52);
                    color: white;
                    padding: 10px;
                    border-radius: 10px;
                    text-align: center;
                    margin-bottom: 10px;
                    animation: pulse 2s infinite;
                ">
                    🔔 <strong>{len(non_lues)} nouvelles notifications</strong>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("### 📬 Centre de Notifications")
            
            if notifications:
                # Bouton pour marquer toutes comme lues
                if non_lues and st.button("✅ Tout marquer comme lu"):
                    for i, n in enumerate(self.agenda_manager.notifications):
                        if n.destinataire == username and not n.lu:
                            self.agenda_manager.marquer_notification_lue(i)
                    st.success("Toutes les notifications marquées comme lues !")
                    st.rerun()
                
                st.markdown("---")
                
                # Afficher toutes les notifications
                for i, notif in enumerate(notifications):
                    # Style différent pour les notifications non lues
                    if not notif.lu:
                        st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            color: white;
                            padding: 15px;
                            border-radius: 10px;
                            margin: 10px 0;
                            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
                        ">
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <div style="font-size: 1.5em;">🔴</div>
                                <div>
                                    <strong>NOUVEAU</strong><br>
                                    {notif.message}<br>
                                    <small>📅 {notif.timestamp.strftime('%d/%m/%Y %H:%M')}</small>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Bouton pour marquer comme lu
                        if st.button("✅ Marquer comme lu", key=f"mark_read_{i}"):
                            # Trouver l'index réel
                            for j, n in enumerate(self.agenda_manager.notifications):
                                if (n.message == notif.message and 
                                    n.timestamp == notif.timestamp and
                                    n.destinataire == notif.destinataire):
                                    self.agenda_manager.marquer_notification_lue(j)
                                    st.success("Notification marquée comme lue !")
                                    st.rerun()
                                    break
                    else:
                        # Notification déjà lue (style plus discret)
                        with st.expander(f"⚪ {notif.message[:40]}..."):
                            st.write(notif.message)
                            st.caption(f"📅 {notif.timestamp.strftime('%d/%m/%Y %H:%M')}")
                            st.caption("✅ Lu")
            else:
                st.info("📭 Aucune notification pour le moment")

    def show_day_view(self, selected_date, username, user_role):
        """Vue journalière améliorée"""
        st.markdown(f"# 📅 Vue du jour - {selected_date.strftime('%A %d %B %Y')}")
        
        evenements = self.agenda_manager.get_evenements_par_jour(selected_date)
        
        if not evenements:
            st.info("Aucun événement prévu pour ce jour")
            return
        
        for i, event in enumerate(sorted(evenements, key=lambda x: x.date_debut)):
            # Trouver l'index global pour les réponses
            global_index = None
            for j, e in enumerate(self.agenda_manager.evenements):
                if (e.matiere.nom == event.matiere.nom and 
                    e.date_debut == event.date_debut):
                    global_index = j
                    break
            
            with st.container():
                # Style de la carte d'événement
                color = event.matiere.couleur
                st.markdown(f"""
                <div style="
                    border-left: 5px solid {color};
                    padding: 15px;
                    margin: 10px 0;
                    background-color: {'#2b2b2b' if st.session_state.theme == 'dark' else '#f8f9fa'};
                    border-radius: 5px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                ">
                    <h4 style="color: {color}; margin: 0;">{event.matiere.nom}</h4>
                    <p style="margin: 5px 0;"><strong>Professeur:</strong> {event.matiere.professeur}</p>
                    <p style="margin: 5px 0;"><strong>Salle:</strong> {event.matiere.salle}</p>
                    <p style="margin: 5px 0;"><strong>Horaire:</strong> {event.date_debut.strftime('%H:%M')} - {event.date_fin.strftime('%H:%M')}</p>
                    {f"<p style='margin: 5px 0;'><strong>Description:</strong> {event.description}</p>" if event.description else ""}
                </div>
                """, unsafe_allow_html=True)
                
                # Boutons de réponse pour les élèves
                if user_role == "eleve" and global_index is not None:
                    self.show_response_buttons(global_index, event, username, "day")
                
                # Statistiques pour les professeurs
                elif user_role in ["professeur", "admin"] and global_index is not None:
                    self.show_event_statistics(global_index, event)

    def show_response_buttons(self, event_index, event, username, context="day"):
        """Affiche les boutons de réponse pour les élèves avec clés uniques"""
        st.markdown("**Votre réponse:**")
        
        # Récupérer la réponse actuelle de l'élève
        reponse_actuelle = event.get_reponse_eleve(username)
        statut_actuel = reponse_actuelle.statut if reponse_actuelle else StatutReponse.NON_REPONDU
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(
                "✅ J'y vais", 
                key=self._generate_unique_key(f"oui_{event_index}", event, context, event_index),
                type="primary" if statut_actuel == StatutReponse.J_Y_VAIS else "secondary"
            ):
                self.agenda_manager.repondre_evenement(event_index, username, StatutReponse.J_Y_VAIS)
                st.success("Réponse enregistrée !")
                st.rerun()
        
        with col2:
            if st.button(
                "❌ J'y vais pas", 
                key=self._generate_unique_key(f"non_{event_index}", event, context, event_index),
                type="primary" if statut_actuel == StatutReponse.J_Y_VAIS_PAS else "secondary"
            ):
                self.agenda_manager.repondre_evenement(event_index, username, StatutReponse.J_Y_VAIS_PAS)
                st.success("Réponse enregistrée !")
                st.rerun()
        
        with col3:
            if st.button(
                "❓ Pas sûr", 
                key=self._generate_unique_key(f"unsure_{event_index}", event, context, event_index),
                type="primary" if statut_actuel == StatutReponse.NON_REPONDU else "secondary"
            ):
                self.agenda_manager.repondre_evenement(event_index, username, StatutReponse.NON_REPONDU)
                st.success("Réponse enregistrée !")
                st.rerun()
        
        # Afficher le statut actuel
        status_text = {
            StatutReponse.J_Y_VAIS: "✅ Vous avez confirmé votre présence",
            StatutReponse.J_Y_VAIS_PAS: "❌ Vous avez décliné",
            StatutReponse.NON_REPONDU: "❓ Vous n'avez pas encore répondu"
        }
        st.caption(status_text[statut_actuel])

    def show_event_statistics(self, event_index, event):
        """Affiche les statistiques de réponses pour un événement (vue professeur)"""
        stats = event.get_statistiques_reponses()
        
        st.markdown("**📊 Réponses des élèves:**")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("✅ Présents", stats[StatutReponse.J_Y_VAIS])
        with col2:
            st.metric("❌ Absents", stats[StatutReponse.J_Y_VAIS_PAS])
        with col3:
            st.metric("❓ Sans réponse", stats[StatutReponse.NON_REPONDU])
        
        # Détails des réponses
        if st.expander("Voir le détail des réponses"):
            for reponse in event.reponses_eleves:
                user_info = self.user_manager.get_user_info(reponse.username)
                status_icon = {
                    StatutReponse.J_Y_VAIS: "✅",
                    StatutReponse.J_Y_VAIS_PAS: "❌",
                    StatutReponse.NON_REPONDU: "❓"
                }
                st.write(f"{status_icon[reponse.statut]} {user_info.get('full_name', reponse.username)} - {reponse.timestamp.strftime('%d/%m %H:%M')}")

    def show_week_view(self, selected_date, username, user_role):
        """Vue hebdomadaire sous forme de grille d'emploi du temps classique"""
        st.markdown(f"# 📅 EMPLOI DU TEMPS")
        
        # Déterminer les couleurs selon le thème
        if st.session_state.get('theme', 'light') == 'dark':
            bg_color = "#1e1e1e"
            text_color = "#ffffff"
            header_bg = "#2d2d30"
            cell_bg = "#252526"
            border_color = "#404040"
            lunch_bg = "#2d4a3d"
            lunch_text = "#90ee90"
        else:
            bg_color = "#ffffff"
            text_color = "#333333"
            header_bg = "#e8e4ff"
            cell_bg = "#fff9e6"
            border_color = "#cccccc"
            lunch_bg = "#f0f8ff"
            lunch_text = "#4169e1"
        
        # Navigation de semaine
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if st.button("⬅️ Semaine précédente"):
                st.session_state.selected_date = selected_date - datetime.timedelta(days=7)
                st.rerun()
        with col2:
            # Calculer le début de la semaine (lundi)
            start_of_week = selected_date - datetime.timedelta(days=selected_date.weekday())
            end_of_week = start_of_week + datetime.timedelta(days=4)  # Vendredi
            st.markdown(f"**Semaine du {start_of_week.strftime('%d/%m')} au {end_of_week.strftime('%d/%m/%Y')}**")
        with col3:
            if st.button("➡️ Semaine suivante"):
                st.session_state.selected_date = selected_date + datetime.timedelta(days=7)
                st.rerun()
        
        # Récupérer les événements de la semaine
        evenements_semaine = self.agenda_manager.get_evenements_semaine(selected_date)
        
        # Créer la grille d'emploi du temps
        st.markdown("---")
        
        # Heures de cours (8h à 18h)
        heures = [f"{h}H" for h in range(8, 19)]
        jours = ["LUNDI", "MARDI", "MERCREDI", "JEUDI", "VENDREDI"]
        
        # Style CSS pour la grille
        st.markdown(f"""
        <style>
        .schedule-table {{
            width: 100%;
            border-collapse: collapse;
            font-family: 'Arial', sans-serif;
            background-color: {bg_color};
            margin: 20px 0;
        }}
        
        .schedule-table th, .schedule-table td {{
            border: 2px solid {border_color};
            padding: 8px;
            text-align: center;
            vertical-align: middle;
            height: 60px;
            color: {text_color};
        }}
        
        .schedule-table th {{
            background-color: {header_bg};
            font-weight: bold;
            font-size: 16px;
            color: #6b46c1;
        }}
        
        .time-header {{
            background-color: {header_bg};
            font-weight: bold;
            font-size: 14px;
            width: 80px;
            color: #6b46c1;
        }}
        
        .schedule-cell {{
            background-color: {cell_bg};
            position: relative;
            min-height: 60px;
        }}
        
        .lunch-break {{
            background-color: {lunch_bg};
            color: {lunch_text};
            font-weight: bold;
            font-style: italic;
        }}
        
        .course-cell {{
            background: linear-gradient(135deg, var(--course-color), var(--course-color-light));
            color: white;
            font-weight: bold;
            border-radius: 8px;
            margin: 2px;
            padding: 8px 4px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
            font-size: 12px;
            line-height: 1.2;
        }}
        
        .course-title {{
            font-size: 14px;
            margin-bottom: 2px;
        }}
        
        .course-details {{
            font-size: 10px;
            opacity: 0.9;
        }}
        </style>
        """, unsafe_allow_html=True)
        
        # Construire le tableau HTML
        table_html = f'<table class="schedule-table">'
        
        # En-tête avec les jours
        table_html += '<tr><th class="time-header">HORAIRE</th>'
        for jour in jours:
            table_html += f'<th>{jour}</th>'
        table_html += '</tr>'
        
        # Lignes pour chaque heure
        for i, heure in enumerate(heures):
            table_html += f'<tr><td class="time-header">{heure}</td>'
            
            for j, jour in enumerate(jours):
                # Calculer la date du jour
                date_jour = start_of_week + datetime.timedelta(days=j)
                
                # Vérifier si c'est l'heure de pause déjeuner (12H-13H)
                if heure == "12H":
                    table_html += '<td class="lunch-break">REPAS MIDI</td>'
                else:
                    # Chercher s'il y a un cours à cette heure
                    cours_trouve = None
                    heure_num = int(heure.replace('H', ''))
                    
                    for event_data in evenements_semaine:
                        if event_data['date'].date() == date_jour.date():
                            for event in event_data['evenements']:
                                debut_h = event.date_debut.hour
                                fin_h = event.date_fin.hour
                                
                                if debut_h <= heure_num < fin_h:
                                    cours_trouve = event
                                    break
                    
                    if cours_trouve:
                        # Afficher le cours
                        color = cours_trouve.matiere.couleur
                        # Calculer une couleur plus claire pour le gradient
                        color_light = color + "40"  # Ajouter de la transparence
                        
                        table_html += f'''
                        <td class="schedule-cell">
                            <div class="course-cell" style="--course-color: {color}; --course-color-light: {color_light};">
                                <div class="course-title">{cours_trouve.matiere.nom}</div>
                                <div class="course-details">
                                    📍 {cours_trouve.matiere.salle}<br>
                                    👨‍🏫 {cours_trouve.matiere.professeur[:15]}{'...' if len(cours_trouve.matiere.professeur) > 15 else ''}
                                </div>
                            </div>
                        </td>
                        '''
                    else:
                        # Cellule vide
                        table_html += '<td class="schedule-cell"></td>'
            
            table_html += '</tr>'
        
        table_html += '</table>'
        
        # Afficher le tableau
        st.markdown(table_html, unsafe_allow_html=True)
        
        # Section des réponses pour les élèves (en dessous du tableau)
        if user_role == "eleve":
            st.markdown("---")
            st.markdown("### 📝 Mes Réponses aux Cours de la Semaine")
            
            tous_evenements = []
            for event_data in evenements_semaine:
                tous_evenements.extend(event_data['evenements'])
            
            if tous_evenements:
                for event in tous_evenements:
                    # Trouver l'index global
                    global_index = None
                    for j, e in enumerate(self.agenda_manager.evenements):
                        if (e.matiere.nom == event.matiere.nom and 
                            e.date_debut == event.date_debut):
                            global_index = j
                            break
                    
                    if global_index is not None:
                        with st.expander(f"📅 {event.date_debut.strftime('%A %d/%m')} - {event.matiere.nom} ({event.date_debut.strftime('%H:%M')})"):
                            col1, col2 = st.columns([2, 1])
                            with col1:
                                st.write(f"**Salle:** {event.matiere.salle}")
                                st.write(f"**Professeur:** {event.matiere.professeur}")
                                if event.description:
                                    st.write(f"**Description:** {event.description}")
                            with col2:
                                self.show_response_buttons(global_index, event, username, f"week_detail_{event.date_debut.strftime('%Y%m%d%H%M')}")
        
        # Légende
        st.markdown("---")
        st.markdown("### 📋 Informations")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("🔵 **Cours normaux**\nCours programmés selon l'emploi du temps")
        
        with col2:
            st.success("🍽️ **Pause déjeuner**\nRepas de midi (12H-13H)")
        
        with col3:
            total_cours = sum(len(event_data['evenements']) for event_data in evenements_semaine)
            st.metric("📚 Total cours semaine", total_cours)

    def show_month_view(self, selected_date, username, user_role):
        """Vue mensuelle améliorée avec calendrier visuel moderne"""
        st.markdown(f"# 🗓️ VUE MENSUELLE - {selected_date.strftime('%B %Y').upper()}")
        
        # Déterminer les couleurs selon le thème
        if st.session_state.get('theme', 'light') == 'dark':
            bg_color = "#1e1e1e"
            text_color = "#ffffff"
            header_bg = "#2d2d30"
            cell_bg = "#252526"
            cell_hover_bg = "#3e3e42"
            border_color = "#404040"
            today_bg = "#0e4429"
            event_bg = "#1f2937"
        else:
            bg_color = "#ffffff"
            text_color = "#333333"
            header_bg = "#f8f9fa"
            cell_bg = "#ffffff"
            cell_hover_bg = "#f5f5f5"
            border_color = "#e0e0e0"
            today_bg = "#e7f3ff"
            event_bg = "#f8f9fa"
        
        # Navigation mensuelle
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if st.button("⬅️ Mois précédent"):
                if selected_date.month == 1:
                    new_date = selected_date.replace(year=selected_date.year-1, month=12)
                else:
                    new_date = selected_date.replace(month=selected_date.month-1)
                st.session_state.selected_date = new_date
                st.rerun()
        
        with col3:
            if st.button("➡️ Mois suivant"):
                if selected_date.month == 12:
                    new_date = selected_date.replace(year=selected_date.year+1, month=1)
                else:
                    new_date = selected_date.replace(month=selected_date.month+1)
                st.session_state.selected_date = new_date
                st.rerun()
        
        # Récupérer les événements du mois
        evenements_mois = self.agenda_manager.get_evenements_mois(selected_date.year, selected_date.month)
        cal = calendar.monthcalendar(selected_date.year, selected_date.month)
        
        # Style CSS pour le calendrier moderne
        st.markdown(f"""
        <style>
        .calendar-container {{
            background-color: {bg_color};
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            margin: 20px 0;
        }}
        
        .calendar-table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 4px;
            font-family: 'Arial', sans-serif;
        }}
        
        .calendar-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px;
            text-align: center;
            font-weight: bold;
            font-size: 16px;
            border-radius: 8px;
        }}
        
        .calendar-cell {{
            background-color: {cell_bg};
            border: 1px solid {border_color};
            border-radius: 8px;
            padding: 8px;
            text-align: center;
            min-height: 80px;
            vertical-align: top;
            position: relative;
            cursor: pointer;
            transition: all 0.3s ease;
            color: {text_color};
        }}
        
        .calendar-cell:hover {{
            background-color: {cell_hover_bg};
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }}
        
        .calendar-day {{
            font-weight: bold;
            font-size: 18px;
            margin-bottom: 4px;
        }}
        
        .today {{
            background-color: {today_bg};
            border: 2px solid #3b82f6;
        }}
        
        .has-events {{
            border-left: 4px solid #ef4444;
        }}
        
        .event-indicator {{
            background-color: var(--event-color);
            color: white;
            padding: 2px 6px;
            border-radius: 12px;
            font-size: 10px;
            margin: 1px 0;
            display: block;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        
        .event-count {{
            position: absolute;
            top: 4px;
            right: 4px;
            background-color: #ef4444;
            color: white;
            border-radius: 50%;
            width: 20px;
            height: 20px;
            font-size: 11px;
            font-weight: bold;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        
        .empty-cell {{
            background-color: transparent;
            border: none;
        }}
        </style>
        """, unsafe_allow_html=True)
        
        # Construire le calendrier HTML
        today = datetime.date.today()
        
        calendar_html = '<div class="calendar-container"><table class="calendar-table">'
        
        # En-têtes des jours
        jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
        calendar_html += '<tr>'
        for jour in jours_semaine:
            calendar_html += f'<th class="calendar-header">{jour}</th>'
        calendar_html += '</tr>'
        
        # Lignes du calendrier
        for semaine in cal:
            calendar_html += '<tr>'
            for jour in semaine:
                if jour == 0:
                    calendar_html += '<td class="calendar-cell empty-cell"></td>'
                else:
                    # Vérifier si c'est aujourd'hui
                    date_cell = datetime.date(selected_date.year, selected_date.month, jour)
                    is_today = date_cell == today
                    
                    # Récupérer les événements du jour
                    events_jour = evenements_mois.get(jour, [])
                    
                    # Classes CSS
                    classes = "calendar-cell"
                    if is_today:
                        classes += " today"
                    if events_jour:
                        classes += " has-events"
                    
                    calendar_html += f'<td class="{classes}">'
                    calendar_html += f'<div class="calendar-day">{jour}</div>'
                    
                    # Afficher les événements (max 3 visibles)
                    for i, event in enumerate(events_jour[:3]):
                        calendar_html += f'''
                        <div class="event-indicator" style="--event-color: {event.matiere.couleur};">
                            {event.date_debut.strftime('%H:%M')} {event.matiere.nom[:8]}{'...' if len(event.matiere.nom) > 8 else ''}
                        </div>
                        '''
                    
                    # Indicateur s'il y a plus d'événements
                    if len(events_jour) > 3:
                        calendar_html += f'<div class="event-count">+{len(events_jour) - 3}</div>'
                    elif len(events_jour) > 0:
                        calendar_html += f'<div class="event-count">{len(events_jour)}</div>'
                    
                    calendar_html += '</td>'
            
            calendar_html += '</tr>'
        
        calendar_html += '</table></div>'
        
        # Afficher le calendrier
        st.markdown(calendar_html, unsafe_allow_html=True)
        
        # Section détaillée des événements du mois
        st.markdown("---")
        st.markdown("### 📋 Tous les Événements du Mois")
        
        # Organiser tous les événements par date
        tous_evenements_tries = []
        for jour, events in evenements_mois.items():
            for event in events:
                date_event = datetime.date(selected_date.year, selected_date.month, jour)
                tous_evenements_tries.append((date_event, event))
        
        tous_evenements_tries.sort(key=lambda x: (x[0], x[1].date_debut.time()))
        
        if tous_evenements_tries:
            # Grouper par semaine
            semaines_events = {}
            for date_event, event in tous_evenements_tries:
                semaine_num = date_event.isocalendar()[1]
                if semaine_num not in semaines_events:
                    semaines_events[semaine_num] = []
                semaines_events[semaine_num].append((date_event, event))
            
            # Afficher par semaine
            for semaine_num in sorted(semaines_events.keys()):
                events_semaine = semaines_events[semaine_num]
                debut_semaine = min(e[0] for e in events_semaine)
                fin_semaine = max(e[0] for e in events_semaine)
                
                with st.expander(f"📆 Semaine {semaine_num} ({debut_semaine.strftime('%d/%m')} - {fin_semaine.strftime('%d/%m')}) - {len(events_semaine)} événement(s)"):
                    for date_event, event in events_semaine:
                        # Trouver l'index global pour les réponses
                        global_index = None
                        for j, e in enumerate(self.agenda_manager.evenements):
                            if (e.matiere.nom == event.matiere.nom and 
                                e.date_debut == event.date_debut):
                                global_index = j
                                break
                        
                        # Carte d'événement compacte
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.markdown(f"""
                            <div style="
                                border-left: 4px solid {event.matiere.couleur};
                                padding: 12px;
                                margin: 8px 0;
                                background: linear-gradient(90deg, {event.matiere.couleur}10, transparent);
                                border-radius: 6px;
                            ">
                                <strong style="color: {event.matiere.couleur};">📚 {event.matiere.nom}</strong><br>
                                📅 {date_event.strftime('%A %d %B')} | ⏰ {event.date_debut.strftime('%H:%M')}-{event.date_fin.strftime('%H:%M')}<br>
                                📍 {event.matiere.salle} | 👨‍🏫 {event.matiere.professeur}
                                {f'<br>📝 {event.description}' if event.description else ''}
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col2:
                            if user_role == "eleve" and global_index is not None:
                                self.show_response_buttons(global_index, event, username, f"month_detail_{date_event.strftime('%Y%m%d')}")
                        
                        st.markdown("---")
        else:
            st.info("📭 Aucun événement programmé ce mois")
        
        # Statistiques du mois
        st.markdown("### 📊 Statistiques du Mois")
        col1, col2, col3, col4 = st.columns(4)
        
        total_events = len(tous_evenements_tries)
        matieres_uniques = len(set(event.matiere.nom for _, event in tous_evenements_tries))
        jours_avec_cours = len(set(date_event for date_event, _ in tous_evenements_tries))
        
        with col1:
            st.metric("📅 Total événements", total_events)
        with col2:
            st.metric("📚 Matières différentes", matieres_uniques)
        with col3:
            st.metric("🗓️ Jours avec cours", jours_avec_cours)
        with col4:
            if total_events > 0:
                heures_total = sum((event.date_fin - event.date_debut).total_seconds() / 3600 
                                 for _, event in tous_evenements_tries)
                st.metric("⏱️ Heures de cours", f"{heures_total:.1f}h")
            else:
                st.metric("⏱️ Heures de cours", "0h")

    def show_student_schedule_overview(self, username):
        """Vue générale de l'emploi du temps pour l'élève avec possibilité de téléchargement"""
        st.markdown("# 📚 Mon Emploi du Temps Général")
        
        # Bouton de téléchargement
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("📥 Télécharger mon emploi du temps", type="primary", use_container_width=True):
                self.generate_schedule_download(username)
        
        st.markdown("---")
        
        # Afficher tous les événements à venir
        now = datetime.datetime.now()
        evenements_futurs = [e for e in self.agenda_manager.evenements if e.date_debut >= now]
        evenements_futurs.sort(key=lambda x: x.date_debut)
        
        if not evenements_futurs:
            st.info("📅 Aucun cours programmé pour les semaines à venir")
            return
        
        # Grouper par semaine
        semaines = {}
        for event in evenements_futurs:
            semaine_key = event.date_debut.isocalendar()[:2]  # (année, semaine)
            if semaine_key not in semaines:
                semaines[semaine_key] = []
            semaines[semaine_key].append(event)
        
        # Afficher par semaine
        for (annee, num_semaine), events in semaines.items():
            debut_semaine = datetime.datetime.strptime(f"{annee}-W{num_semaine:02d}-1", "%Y-W%W-%w")
            fin_semaine = debut_semaine + datetime.timedelta(days=6)
            
            st.markdown(f"## 📆 Semaine {num_semaine} ({debut_semaine.strftime('%d/%m')} - {fin_semaine.strftime('%d/%m/%Y')})")
            
            # Trier les événements de la semaine par jour puis par heure
            events.sort(key=lambda x: (x.date_debut.date(), x.date_debut.time()))
            
            for event in events:
                # Trouver l'index global
                global_index = None
                for j, e in enumerate(self.agenda_manager.evenements):
                    if (e.matiere.nom == event.matiere.nom and 
                        e.date_debut == event.date_debut):
                        global_index = j
                        break
                
                # Carte d'événement
                color = event.matiere.couleur
                jour_nom = event.date_debut.strftime('%A %d %B')
                
                with st.container():
                    st.markdown(f"""
                    <div style="
                        border-left: 5px solid {color};
                        padding: 15px;
                        margin: 10px 0;
                        background: linear-gradient(135deg, {color}15, {color}05);
                        border-radius: 8px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                    ">
                        <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 10px;">
                            <h4 style="color: {color}; margin: 0;">{event.matiere.nom}</h4>
                            <span style="background: {color}; color: white; padding: 4px 8px; border-radius: 15px; font-size: 0.8em;">
                                {jour_nom}
                            </span>
                        </div>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                            <div>
                                <strong>⏰ Horaire:</strong> {event.date_debut.strftime('%H:%M')} - {event.date_fin.strftime('%H:%M')}<br>
                                <strong>👨‍🏫 Professeur:</strong> {event.matiere.professeur}
                            </div>
                            <div>
                                <strong>📍 Salle:</strong> {event.matiere.salle}<br>
                                <strong>⏱️ Durée:</strong> {int((event.date_fin - event.date_debut).total_seconds() / 60)} min
                            </div>
                        </div>
                        {f'<div style="margin-top: 10px;"><strong>📝 Description:</strong> {event.description}</div>' if event.description else ''}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Boutons de réponse
                    if global_index is not None:
                        self.show_response_buttons(global_index, event, username, f"overview_{event.date_debut.strftime('%Y%m%d%H%M')}")
                    
                    st.markdown("---")

    def generate_schedule_download(self, username):
        """Génère et propose le téléchargement de l'emploi du temps en plusieurs formats"""
        import json
        import csv
        import io
        from datetime import datetime, timedelta
        
        # Récupérer tous les événements futurs
        now = datetime.now()
        evenements_futurs = [e for e in self.agenda_manager.evenements if e.date_debut >= now]
        evenements_futurs.sort(key=lambda x: x.date_debut)
        
        user_info = self.user_manager.get_user_info(username)
        
        # Créer le contenu du fichier
        emploi_du_temps = {
            "etudiant": {
                "username": username,
                "nom_complet": user_info.get('full_name', username),
                "email": user_info.get('email', '')
            },
            "date_generation": now.isoformat(),
            "periode": f"Du {now.strftime('%d/%m/%Y')} au {(now + timedelta(days=90)).strftime('%d/%m/%Y')}",
            "cours": []
        }
        
        for event in evenements_futurs:
            # Récupérer la réponse de l'élève
            reponse = event.get_reponse_eleve(username)
            statut_reponse = reponse.statut.value if reponse else "non_repondu"
            
            cours_info = {
                "matiere": event.matiere.nom,
                "professeur": event.matiere.professeur,
                "salle": event.matiere.salle,
                "date": event.date_debut.strftime('%Y-%m-%d'),
                "jour": event.date_debut.strftime('%A'),
                "heure_debut": event.date_debut.strftime('%H:%M'),
                "heure_fin": event.date_fin.strftime('%H:%M'),
                "duree_minutes": int((event.date_fin - event.date_debut).total_seconds() / 60),
                "description": event.description,
                "ma_reponse": statut_reponse,
                "couleur": event.matiere.couleur
            }
            emploi_du_temps["cours"].append(cours_info)
        
        st.markdown("### 📥 Télécharger votre emploi du temps")
        
        # Créer trois colonnes pour les boutons de téléchargement
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Téléchargement JSON
            json_content = json.dumps(emploi_du_temps, indent=2, ensure_ascii=False)
            st.download_button(
                label="📄 Télécharger JSON",
                data=json_content,
                file_name=f"emploi_du_temps_{username}_{now.strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            # Téléchargement CSV
            csv_buffer = io.StringIO()
            csv_writer = csv.writer(csv_buffer)
            
            # En-têtes CSV
            csv_writer.writerow([
                "Date", "Jour", "Heure Début", "Heure Fin", "Durée (min)", 
                "Matière", "Professeur", "Salle", "Description", "Ma Réponse"
            ])
            
            # Données
            for cours in emploi_du_temps["cours"]:
                status_text = {
                    "j_y_vais": "Présent", 
                    "j_y_vais_pas": "Absent", 
                    "non_repondu": "Non répondu"
                }
                csv_writer.writerow([
                    datetime.strptime(cours["date"], '%Y-%m-%d').strftime('%d/%m/%Y'),
                    cours["jour"],
                    cours["heure_debut"],
                    cours["heure_fin"],
                    cours["duree_minutes"],
                    cours["matiere"],
                    cours["professeur"],
                    cours["salle"],
                    cours["description"] or "",
                    status_text.get(cours["ma_reponse"], "Non répondu")
                ])
            
            csv_content = csv_buffer.getvalue()
            
            st.download_button(
                label="📊 Télécharger CSV",
                data=csv_content,
                file_name=f"emploi_du_temps_{username}_{now.strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col3:
            # Téléchargement PDF (HTML vers PDF simple)
            pdf_html = self._generate_pdf_html(emploi_du_temps)
            
            st.download_button(
                label="📑 Télécharger PDF",
                data=pdf_html,
                file_name=f"emploi_du_temps_{username}_{now.strftime('%Y%m%d')}.html",
                mime="text/html",
                help="Fichier HTML à ouvrir dans un navigateur puis imprimer en PDF",
                use_container_width=True
            )
        
        st.success("📥 Fichiers prêts au téléchargement !")
        st.info("💡 **Astuce:** Pour le PDF, ouvrez le fichier HTML téléchargé dans votre navigateur et utilisez Ctrl+P puis 'Enregistrer au format PDF'")

    def _generate_pdf_html(self, emploi_du_temps):
        """Génère du HTML formaté pour l'impression PDF"""
        from datetime import datetime
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Emploi du Temps - {emploi_du_temps['etudiant']['nom_complet']}</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 20px;
                    color: #333;
                }}
                .header {{
                    text-align: center;
                    background: linear-gradient(90deg, #667eea, #764ba2);
                    color: white;
                    padding: 20px;
                    border-radius: 10px;
                    margin-bottom: 30px;
                }}
                .info-section {{
                    background: #f8f9fa;
                    padding: 15px;
                    border-radius: 8px;
                    margin-bottom: 20px;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 12px;
                    text-align: left;
                }}
                th {{
                    background-color: #667eea;
                    color: white;
                    font-weight: bold;
                }}
                tr:nth-child(even) {{
                    background-color: #f9f9f9;
                }}
                .status-present {{
                    color: #28a745;
                    font-weight: bold;
                }}
                .status-absent {{
                    color: #dc3545;
                    font-weight: bold;
                }}
                .status-unknown {{
                    color: #ffc107;
                    font-weight: bold;
                }}
                .week-section {{
                    margin: 30px 0;
                    page-break-inside: avoid;
                }}
                .week-title {{
                    background: #e9ecef;
                    padding: 10px;
                    border-radius: 5px;
                    font-weight: bold;
                    margin-bottom: 15px;
                }}
                @media print {{
                    body {{ margin: 10px; }}
                    .week-section {{ page-break-inside: avoid; }}
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📚 EMPLOI DU TEMPS</h1>
                <h2>{emploi_du_temps['etudiant']['nom_complet']}</h2>
                <p>Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}</p>
            </div>
            
            <div class="info-section">
                <p><strong>Étudiant:</strong> {emploi_du_temps['etudiant']['nom_complet']} ({emploi_du_temps['etudiant']['username']})</p>
                <p><strong>Email:</strong> {emploi_du_temps['etudiant']['email']}</p>
                <p><strong>Période:</strong> {emploi_du_temps['periode']}</p>
                <p><strong>Total de cours:</strong> {len(emploi_du_temps['cours'])}</p>
            </div>
        """
        
        # Grouper par semaine
        semaines = {}
        for cours in emploi_du_temps["cours"]:
            date_cours = datetime.strptime(cours["date"], '%Y-%m-%d')
            semaine_key = date_cours.isocalendar()[:2]
            if semaine_key not in semaines:
                semaines[semaine_key] = []
            semaines[semaine_key].append(cours)
        
        # Générer le contenu par semaine
        for (annee, num_semaine), cours_semaine in sorted(semaines.items()):
            debut_semaine = min(datetime.strptime(c["date"], '%Y-%m-%d') for c in cours_semaine)
            fin_semaine = max(datetime.strptime(c["date"], '%Y-%m-%d') for c in cours_semaine)
            
            html_content += f"""
            <div class="week-section">
                <div class="week-title">
                    📆 Semaine {num_semaine} - {annee} 
                    ({debut_semaine.strftime('%d/%m')} au {fin_semaine.strftime('%d/%m/%Y')})
                </div>
                
                <table>
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Horaire</th>
                            <th>Matière</th>
                            <th>Professeur</th>
                            <th>Salle</th>
                            <th>Ma Réponse</th>
                        </tr>
                    </thead>
                    <tbody>
            """
            
            cours_semaine.sort(key=lambda x: (x["date"], x["heure_debut"]))
            
            for cours in cours_semaine:
                status_class = {
                    "j_y_vais": "status-present",
                    "j_y_vais_pas": "status-absent", 
                    "non_repondu": "status-unknown"
                }
                status_text = {
                    "j_y_vais": "✅ Présent",
                    "j_y_vais_pas": "❌ Absent", 
                    "non_repondu": "❓ Non répondu"
                }
                
                date_formatted = datetime.strptime(cours["date"], '%Y-%m-%d').strftime('%A %d/%m')
                
                html_content += f"""
                        <tr>
                            <td>{date_formatted}</td>
                            <td>{cours["heure_debut"]} - {cours["heure_fin"]}</td>
                            <td><strong>{cours["matiere"]}</strong><br>
                                {f'<small>{cours["description"]}</small>' if cours["description"] else ''}</td>
                            <td>{cours["professeur"]}</td>
                            <td>{cours["salle"]}</td>
                            <td class="{status_class.get(cours['ma_reponse'], 'status-unknown')}">
                                {status_text.get(cours["ma_reponse"], "❓ Non répondu")}
                            </td>
                        </tr>
                """
            
            html_content += """
                    </tbody>
                </table>
            </div>
            """
        
        html_content += """
        </body>
        </html>
        """
        
        return html_content

def apply_custom_css():
    """Applique les styles CSS personnalisés améliorés avec support du mode sombre"""
    # Déterminer les couleurs selon le thème
    if st.session_state.get('theme', 'light') == 'dark':
        bg_color = "#0e1117"
        text_color = "#fafafa"
        card_bg = "#262730"
        sidebar_bg = "#1e1e1e"
        border_color = "#404040"
        button_bg = "#2d2d30"
        button_hover = "#404040"
        input_bg = "#262730"
        success_bg = "#1f4332"
        error_bg = "#4a1e1e"
        info_bg = "#1e3a5f"
        warning_bg = "#4a3c1e"
    else:
        bg_color = "#ffffff"
        text_color = "#1a1a1a"
        card_bg = "#f8f9fa"
        sidebar_bg = "#f0f2f6"
        border_color = "#e0e0e0"
        button_bg = "#ffffff"
        button_hover = "#f5f5f5"
        input_bg = "#ffffff"
        success_bg = "#d1f2eb"
        error_bg = "#f8d7da"
        info_bg = "#cce7ff"
        warning_bg = "#fff3cd"

    st.markdown(f"""
    <style>
    /* Animation keyframes */
    @keyframes pulse {{
        0% {{ transform: scale(1); }}
        50% {{ transform: scale(1.05); }}
        100% {{ transform: scale(1); }}
    }}
    
    @keyframes slideIn {{
        0% {{ transform: translateY(-20px); opacity: 0; }}
        100% {{ transform: translateY(0); opacity: 1; }}
    }}
    
    @keyframes fadeIn {{
        0% {{ opacity: 0; }}
        100% {{ opacity: 1; }}
    }}
    
    /* Global app styling */
    .stApp {{
        background-color: {bg_color} !important;
        color: {text_color} !important;
    }}
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {{
        background-color: {sidebar_bg} !important;
    }}
    
    section[data-testid="stSidebar"] > div {{
        background-color: {sidebar_bg} !important;
    }}
    
    /* Main content area */
    .main .block-container {{
        padding-top: 2rem;
        background-color: {bg_color};
        color: {text_color};
    }}
    
    /* Header styles */
    .main-header {{
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        animation: slideIn 0.6s ease-out;
    }}
    
    .header-container {{
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        animation: slideIn 0.6s ease-out;
    }}
    
    /* Card styles */
    .event-card {{
        background-color: {card_bg};
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid {border_color};
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        animation: fadeIn 0.5s ease-out;
    }}
    
    .event-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.2);
    }}
    
    /* Button styling */
    .stButton > button {{
        background-color: {button_bg};
        color: {text_color};
        border: 1px solid {border_color};
        border-radius: 8px;
        transition: all 0.3s ease;
        font-weight: 500;
    }}
    
    .stButton > button:hover {{
        background-color: {button_hover};
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }}
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {{
        background-color: {input_bg};
        color: {text_color};
        border: 1px solid {border_color};
        border-radius: 6px;
    }}
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {{
        background-color: {card_bg};
        border-radius: 8px;
        padding: 4px;
        margin-bottom: 1rem;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent;
        color: {text_color};
        border-radius: 6px;
        margin: 2px;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }}
    
    /* Metrics */
    .stMetric {{
        background-color: {card_bg};
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid {border_color};
    }}
    
    /* Alerts and messages */
    .stAlert {{
        border-radius: 8px;
        border: none;
        animation: slideIn 0.4s ease-out;
    }}
    
    .stSuccess {{
        background-color: {success_bg};
        color: {text_color};
    }}
    
    .stError {{
        background-color: {error_bg};
        color: {text_color};
    }}
    
    .stInfo {{
        background-color: {info_bg};
        color: {text_color};
    }}
    
    .stWarning {{
        background-color: {warning_bg};
        color: {text_color};
    }}
    
    /* Expander styling */
    .streamlit-expanderHeader {{
        background-color: {card_bg};
        color: {text_color};
        border: 1px solid {border_color};
        border-radius: 8px;
    }}
    
    .streamlit-expanderContent {{
        background-color: {card_bg};
        color: {text_color};
        border: 1px solid {border_color};
        border-top: none;
        border-radius: 0 0 8px 8px;
    }}
    
    /* Notification badge */
    .notification-badge {{
        background: linear-gradient(45deg, #ff6b6b, #ee5a52);
        color: white;
        border-radius: 50%;
        padding: 4px 8px;
        font-size: 0.8em;
        font-weight: bold;
        animation: pulse 2s infinite;
        display: inline-block;
        text-align: center;
        min-width: 20px;
    }}
    
    /* Success animation */
    .publish-success {{
        background: linear-gradient(135deg, #28a745, #20c997);
        color: white;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        animation: pulse 1s ease-in-out;
        box-shadow: 0 4px 15px rgba(40, 167, 69, 0.3);
        margin: 1rem 0;
    }}
    
    /* Schedule table improvements for dark mode */
    .schedule-table {{
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        border-radius: 8px;
        overflow: hidden;
    }}
    
    /* Calendar improvements for dark mode */
    .calendar-container {{
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }}
    
    /* Loading animations */
    .stSpinner > div {{
        border-top-color: #667eea !important;
    }}
    
    /* File uploader */
    .stFileUploader {{
        background-color: {card_bg};
        border: 2px dashed {border_color};
        border-radius: 8px;
        padding: 1rem;
    }}
    
    /* Markdown content */
    .stMarkdown {{
        color: {text_color};
    }}
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, 
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {{
        color: {text_color};
    }}
    
    /* Custom scrollbar for dark mode */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: {bg_color};
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: {border_color};
        border-radius: 4px;
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: #667eea;
    }}
    
    /* Responsive design */
    @media (max-width: 768px) {{
        .schedule-table th, .schedule-table td {{
            padding: 4px;
            font-size: 12px;
        }}
        
        .calendar-cell {{
            min-height: 60px;
        }}
        
        .course-cell {{
            padding: 4px 2px;
            font-size: 10px;
        }}
    }}
    
    /* Hover effects */
    .stButton > button:hover,
    .stSelectbox:hover,
    .stTextInput:hover {{
        border-color: #667eea;
    }}
    
    /* Focus effects */
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {{
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
    }}
    </style>
    """, unsafe_allow_html=True)