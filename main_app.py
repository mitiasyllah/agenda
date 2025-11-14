import streamlit as st
from agenda_manager import AgendaManager
from calendar_views import CalendarViews, apply_custom_css
from sidebar import show_sidebar
from tabs import show_tabs
from models import StatutReponse
from devoir_manager import DevoirManager
from devoir_views import show_devoir_views
import datetime
import os

def show_main_app():
    # Appliquer les styles CSS personnalisés
    apply_custom_css()
    
    # Initialiser l'agenda manager avec le user manager
    if 'agenda' not in st.session_state:
        st.session_state.agenda = AgendaManager(st.session_state.user_manager)
    
    # Initialiser le gestionnaire de devoirs
    if 'devoir_manager' not in st.session_state:
        st.session_state.devoir_manager = DevoirManager(st.session_state.user_manager)
    
    # Initialiser les vues du calendrier
    if 'calendar_views' not in st.session_state:
        st.session_state.calendar_views = CalendarViews(
            st.session_state.agenda, 
            st.session_state.user_manager
        )
    
    agenda = st.session_state.agenda
    devoir_manager = st.session_state.devoir_manager
    calendar_views = st.session_state.calendar_views
    
    # Initialiser la date sélectionnée
    if 'selected_date' not in st.session_state:
        st.session_state.selected_date = datetime.datetime.now()

    # 🎨 --- COULEURS DU THÈME ---
    if st.session_state.theme == "dark":
        bg_color = "#0e1117"
        text_color = "#f5f6f7"
        card_bg = "#1a1d23"
        sidebar_bg = "#161b22"
        primary_color = "#3b82f6"
        success_color = "#10b981"
        danger_color = "#ef4444"
        border_color = "#555555"
    else:
        bg_color = "#ffffff"
        text_color = "#1a1a1a"
        card_bg = "#f4f4f4"
        sidebar_bg = "#f0f2f6"
        primary_color = "#1e40af"
        success_color = "#047857"
        danger_color = "#dc2626"
        border_color = "#cccccc"

    # 💅 --- STYLE GLOBAL ---
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bg_color};
            color: {text_color};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {sidebar_bg};
        }}
        .header-container {{
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
        }}
        .publish-success {{
            background: linear-gradient(135deg, #28a745, #20c997);
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            animation: pulse 1s ease-in-out;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

    # 🧭 --- HEADER AVEC PROFIL ---
    user_info = st.session_state.user_manager.get_user_info(st.session_state.username)
    
    col1, col2 = st.columns([4, 1])  # Augmenter la proportion pour pousser les boutons à droite
    
    with col1:
        st.markdown(f"""
        <div class="header-container">
            <h1>📚 Agenda Scolaire</h1>
            <p>Bienvenue {user_info.get('full_name', st.session_state.username)} !</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Boutons alignés à droite
        st.markdown("<div style='text-align: right; margin-top: 20px;'>", unsafe_allow_html=True)
        
        # Bouton de thème
        if st.button("🌙☀️", help="Changer le thème", use_container_width=False):
            st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
            st.rerun()
        
        # Bouton de déconnexion
        if st.button("🚪", help="Déconnexion", type="secondary", use_container_width=False):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.role = ""
            st.rerun()
            
        st.markdown("</div>", unsafe_allow_html=True)

    # Afficher la section profil dans la sidebar
    calendar_views.show_profile_section(st.session_state.username)
    
    # Afficher les notifications pour les élèves
    if st.session_state.role == "eleve":
        calendar_views.show_notifications_panel(st.session_state.username)

    # 📋 --- NAVIGATION PRINCIPALE ---
    if st.session_state.role in ["professeur", "admin"]:
        # Vue pour professeurs et admins AVEC la section devoirs
        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
            "📅 Vue Jour", "📆 Vue Semaine", "🗓️ Vue Mois", 
            "📝 Devoirs", "📢 Publier Emploi du Temps", "➕ Ajouter Événement", "⚙️ Gestion"
        ])
        
        with tab1:
            calendar_views.show_day_view(
                st.session_state.selected_date, 
                st.session_state.username, 
                st.session_state.role
            )
        
        with tab2:
            calendar_views.show_week_view(
                st.session_state.selected_date, 
                st.session_state.username, 
                st.session_state.role
            )
        
        with tab3:
            calendar_views.show_month_view(
                st.session_state.selected_date, 
                st.session_state.username, 
                st.session_state.role
            )
        
        with tab4:
            # Section devoirs pour les professeurs
            show_devoir_views(devoir_manager, st.session_state.username, st.session_state.role)
        
        with tab5:
            show_schedule_publisher(agenda, st.session_state.username, st.session_state.user_manager)
        
        with tab6:
            show_add_event_form(agenda, st.session_state.username)
        
        with tab7:
            show_management_panel(agenda, st.session_state.user_manager)
            
    else:
        # Vue pour élèves AVEC la section devoirs
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📅 Vue Jour", "📆 Vue Semaine", "🗓️ Vue Mois", 
            "📝 Mes Devoirs", "📚 Emploi du Temps Général", "📬 Mes Réponses"
        ])
        
        with tab1:
            calendar_views.show_day_view(
                st.session_state.selected_date, 
                st.session_state.username, 
                st.session_state.role
            )
        
        with tab2:
            calendar_views.show_week_view(
                st.session_state.selected_date, 
                st.session_state.username, 
                st.session_state.role
            )
        
        with tab3:
            calendar_views.show_month_view(
                st.session_state.selected_date, 
                st.session_state.username, 
                st.session_state.role
            )
        
        with tab4:
            # Section devoirs pour les élèves
            show_devoir_views(devoir_manager, st.session_state.username, st.session_state.role)
        
        with tab5:
            calendar_views.show_student_schedule_overview(st.session_state.username)
        
        with tab6:
            show_student_responses(agenda, st.session_state.username)

def show_schedule_publisher(agenda, created_by, user_manager):
    """Interface spécialisée pour publier des emplois du temps avec notifications"""
    st.markdown("# 📢 Publication d'Emploi du Temps")
    st.markdown("*Créez et publiez des emplois du temps qui seront automatiquement notifiés à tous les élèves*")
    
    # Statistiques rapides
    eleves = user_manager.get_users_by_role("eleve")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("👥 Élèves inscrits", len(eleves))
    
    with col2:
        recent_events = [e for e in agenda.evenements if e.created_by == created_by]
        st.metric("📅 Mes événements", len(recent_events))
    
    with col3:
        # Compter les notifications envoyées aujourd'hui
        today = datetime.date.today()
        today_notifications = [n for n in agenda.notifications 
                             if n.timestamp.date() == today and created_by in n.message]
        st.metric("🔔 Notifications envoyées aujourd'hui", len(today_notifications))
    
    st.markdown("---")
    
    # Section de création d'emploi du temps
    st.markdown("## ✏️ Créer un Nouvel Emploi du Temps")
    
    with st.form("schedule_publisher_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📚 Informations du Cours")
            
            # Sélection de matière
            if agenda.matieres:
                matiere_options = [f"{m.nom} - Salle {m.salle}" for m in agenda.matieres]
                selected_matiere_idx = st.selectbox(
                    "Choisir la matière", 
                    range(len(matiere_options)), 
                    format_func=lambda x: matiere_options[x],
                    help="Sélectionnez la matière pour ce cours"
                )
                selected_matiere = agenda.matieres[selected_matiere_idx]
                
                # Afficher les détails de la matière
                st.info(f"📍 **Salle:** {selected_matiere.salle}\n\n👨‍🏫 **Professeur:** {selected_matiere.professeur}")
            else:
                st.error("❌ Aucune matière disponible. Veuillez d'abord créer une matière dans l'onglet Gestion.")
                st.stop()
            
            # Date et horaires
            st.markdown("### 📅 Planification")
            date_event = st.date_input("Date du cours", datetime.date.today())
            
            col_time1, col_time2 = st.columns(2)
            with col_time1:
                heure_debut = st.time_input("Heure de début", datetime.time(8, 0))
            with col_time2:
                heure_fin = st.time_input("Heure de fin", datetime.time(10, 0))
        
        with col2:
            st.markdown("### 📝 Détails Additionnels")
            
            # Description détaillée
            description = st.text_area(
                "Description du cours (optionnel)", 
                height=120,
                placeholder="Ex: Révision chapitre 5, apporter calculatrice...",
                help="Cette description sera visible par tous les élèves"
            )
            
            # Options de notification
            st.markdown("### 🔔 Options de Notification")
            
            notification_immediate = st.checkbox(
                "Notification immédiate", 
                value=True,
                help="Envoyer une notification immédiatement aux élèves"
            )
            
            notification_rappel = st.checkbox(
                "Rappel 24h avant",
                help="Envoyer une notification de rappel 24h avant le cours"
            )
            
            # Aperçu de la publication
            st.markdown("### 👀 Aperçu")
            duree = datetime.datetime.combine(date_event, heure_fin) - datetime.datetime.combine(date_event, heure_debut)
            duree_minutes = int(duree.total_seconds() / 60)
            
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {selected_matiere.couleur}20, {selected_matiere.couleur}10);
                border-left: 5px solid {selected_matiere.couleur};
                padding: 15px;
                border-radius: 8px;
                margin: 10px 0;
            ">
                <h4 style="color: {selected_matiere.couleur}; margin-top: 0;">📚 {selected_matiere.nom}</h4>
                <p><strong>📅 Date:</strong> {date_event.strftime('%A %d %B %Y')}</p>
                <p><strong>⏰ Horaire:</strong> {heure_debut} - {heure_fin} ({duree_minutes} min)</p>
                <p><strong>📍 Salle:</strong> {selected_matiere.salle}</p>
                <p><strong>👨‍🏫 Professeur:</strong> {selected_matiere.professeur}</p>
                {f'<p><strong>📝 Description:</strong> {description}</p>' if description else ''}
                <hr style="margin: 10px 0;">
                <p style="font-size: 0.9em; color: #666;">
                    🔔 <strong>{len(eleves)} élève(s)</strong> recevront une notification
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        # Bouton de publication
        st.markdown("---")
        col_pub1, col_pub2, col_pub3 = st.columns([1, 2, 1])
        
        with col_pub2:
            if st.form_submit_button(
                "📢 PUBLIER L'EMPLOI DU TEMPS", 
                type="primary", 
                use_container_width=True
            ):
                # Validation
                datetime_debut = datetime.datetime.combine(date_event, heure_debut)
                datetime_fin = datetime.datetime.combine(date_event, heure_fin)
                
                if datetime_fin <= datetime_debut:
                    st.error("❌ L'heure de fin doit être après l'heure de début")
                elif datetime_debut < datetime.datetime.now():
                    st.warning("⚠️ Vous programmez un cours dans le passé")
                else:
                    # Créer l'événement
                    agenda.ajouter_evenement(selected_matiere, datetime_debut, datetime_fin, description, created_by)
                    
                    # Message de succès avec animation
                    st.markdown(f"""
                    <div class="publish-success">
                        <h3>🎉 EMPLOI DU TEMPS PUBLIÉ !</h3>
                        <p>✅ {len(eleves)} élève(s) ont été notifiés</p>
                        <p>📅 {selected_matiere.nom} - {date_event.strftime('%d/%m/%Y')} à {heure_debut}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.balloons()
                    
                    # Programmer le rappel si demandé
                    if notification_rappel:
                        st.info("📅 Rappel programmé pour 24h avant le cours")
                    
                    st.rerun()
    
    # Section historique des publications
    st.markdown("---")
    st.markdown("## 📈 Historique de Mes Publications")
    
    # Filtrer les événements créés par ce professeur
    mes_evenements = [e for e in agenda.evenements if e.created_by == created_by]
    
    if mes_evenements:
        # Trier par date de création (plus récent en premier)
        mes_evenements.sort(key=lambda x: x.created_at, reverse=True)
        
        # Afficher les 5 derniers événements
        for i, event in enumerate(mes_evenements[:5]):
            with st.expander(f"📅 {event.matiere.nom} - {event.date_debut.strftime('%d/%m/%Y %H:%M')}"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**📍 Salle:** {event.matiere.salle}")
                    st.write(f"**📅 Date:** {event.date_debut.strftime('%A %d %B %Y')}")
                    st.write(f"**⏰ Horaire:** {event.date_debut.strftime('%H:%M')} - {event.date_fin.strftime('%H:%M')}")
                    if event.description:
                        st.write(f"**📝 Description:** {event.description}")
                    st.caption(f"Publié le {event.created_at.strftime('%d/%m/%Y à %H:%M')}")
                
                with col2:
                    # Statistiques de participation
                    stats = event.get_statistiques_reponses()
                    total_reponses = sum(stats.values())
                    
                    st.metric("📊 Participation", f"{total_reponses}/{len(eleves)}")
                    
                    if total_reponses > 0:
                        st.write("**Répartition:**")
                        st.write(f"✅ Présents: {stats[StatutReponse.J_Y_VAIS]}")
                        st.write(f"❌ Absents: {stats[StatutReponse.J_Y_VAIS_PAS]}")
                        st.write(f"❓ Incertains: {stats[StatutReponse.NON_REPONDU]}")
                    else:
                        st.info("Aucune réponse reçue")
        
        if len(mes_evenements) > 5:
            st.info(f"📋 {len(mes_evenements) - 5} événement(s) supplémentaire(s) dans l'historique complet")
    else:
        st.info("📭 Aucun emploi du temps publié pour le moment")

def show_add_event_form(agenda, created_by):
    """Formulaire d'ajout d'événement pour les professeurs"""
    st.markdown("## ➕ Ajouter un Événement")
    
    with st.form("add_event_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            # Sélection de matière
            if agenda.matieres:
                matiere_options = [f"{m.nom} - {m.professeur}" for m in agenda.matieres]
                selected_matiere_idx = st.selectbox("Matière", range(len(matiere_options)), 
                                                   format_func=lambda x: matiere_options[x])
                selected_matiere = agenda.matieres[selected_matiere_idx]
            else:
                st.warning("Aucune matière disponible. Ajoutez d'abord une matière.")
                return
            
            # Date et heure
            date_event = st.date_input("Date", datetime.date.today())
            heure_debut = st.time_input("Heure de début", datetime.time(8, 0))
            heure_fin = st.time_input("Heure de fin", datetime.time(9, 0))
        
        with col2:
            # Description
            description = st.text_area("Description (optionnel)", height=100)
            
            # Aperçu
            st.markdown("**Aperçu:**")
            st.info(f"""
            📚 **{selected_matiere.nom}**
            👨‍🏫 Professeur: {selected_matiere.professeur}
            📍 Salle: {selected_matiere.salle}
            📅 Date: {date_event.strftime('%d/%m/%Y')}
            ⏰ Horaire: {heure_debut} - {heure_fin}
            """)
        
        if st.form_submit_button("📝 Créer l'Événement", type="primary"):
            # Créer les datetime
            datetime_debut = datetime.datetime.combine(date_event, heure_debut)
            datetime_fin = datetime.datetime.combine(date_event, heure_fin)
            
            # Validation
            if datetime_fin <= datetime_debut:
                st.error("L'heure de fin doit être après l'heure de début")
                return
            
            # Ajouter l'événement
            agenda.ajouter_evenement(selected_matiere, datetime_debut, datetime_fin, description, created_by)
            st.success("✅ Événement créé avec succès ! Les élèves ont été notifiés.")
            st.rerun()

def show_management_panel(agenda, user_manager):
    """Panneau de gestion pour les professeurs et admins"""
    st.markdown("## ⚙️ Gestion")
    
    tab1, tab2, tab3 = st.tabs(["📚 Matières", "👥 Utilisateurs", "📊 Statistiques"])
    
    with tab1:
        # Gestion des matières
        st.markdown("### Ajouter une Matière")
        with st.form("add_matiere_form"):
            col1, col2 = st.columns(2)
            with col1:
                nom_matiere = st.text_input("Nom de la matière")
                professeur = st.text_input("Professeur")
            with col2:
                salle = st.text_input("Salle")
                couleur = st.color_picker("Couleur", "#3498db")
            
            if st.form_submit_button("Ajouter la Matière"):
                if nom_matiere and professeur and salle:
                    agenda.ajouter_matiere(nom_matiere, professeur, salle, couleur)
                    st.success("Matière ajoutée !")
                    st.rerun()
                else:
                    st.error("Veuillez remplir tous les champs")
        
        # Liste des matières existantes
        if agenda.matieres:
            st.markdown("### Matières Existantes")
            for i, matiere in enumerate(agenda.matieres):
                with st.expander(f"📚 {matiere.nom}"):
                    st.write(f"**Professeur:** {matiere.professeur}")
                    st.write(f"**Salle:** {matiere.salle}")
                    st.color_picker("Couleur", matiere.couleur, key=f"color_{i}", disabled=True)
                    if st.button("🗑️ Supprimer", key=f"del_mat_{i}"):
                        agenda.supprimer_matiere(i)
                        st.rerun()
    
    with tab2:
        # Gestion des utilisateurs (admin seulement)
        if st.session_state.role == "admin":
            st.markdown("### Ajouter un Utilisateur")
            with st.form("add_user_form"):
                col1, col2 = st.columns(2)
                with col1:
                    username = st.text_input("Nom d'utilisateur")
                    password = st.text_input("Mot de passe", type="password")
                with col2:
                    full_name = st.text_input("Nom complet")
                    email = st.text_input("Email")
                    role = st.selectbox("Rôle", ["eleve", "professeur", "admin"])
                
                if st.form_submit_button("Créer l'Utilisateur"):
                    if username and password:
                        if user_manager.add_user(username, password, role, full_name, email):
                            st.success("Utilisateur créé !")
                            st.rerun()
                        else:
                            st.error("Nom d'utilisateur déjà existant")
                    else:
                        st.error("Nom d'utilisateur et mot de passe requis")
            
            # Liste des utilisateurs
            st.markdown("### Utilisateurs")
            for username, info in user_manager.users.items():
                with st.expander(f"👤 {info.get('full_name', username)} ({info.get('role', 'user')})"):
                    st.write(f"**Username:** {username}")
                    st.write(f"**Email:** {info.get('email', 'Non renseigné')}")
                    st.write(f"**Rôle:** {info.get('role', 'user')}")
        else:
            st.info("Fonctionnalité réservée aux administrateurs")
    
    with tab3:
        # Statistiques
        st.markdown("### 📊 Statistiques Globales")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📚 Matières", len(agenda.matieres))
        with col2:
            st.metric("📅 Événements", len(agenda.evenements))
        with col3:
            eleves = user_manager.get_users_by_role("eleve")
            st.metric("👥 Élèves", len(eleves))

def show_student_responses(agenda, username):
    """Affiche l'historique des réponses de l'élève"""
    st.markdown("## 📬 Mes Réponses aux Événements")
    
    # Récupérer tous les événements avec réponses de cet élève
    evenements_avec_reponses = []
    for i, event in enumerate(agenda.evenements):
        reponse = event.get_reponse_eleve(username)
        if reponse:
            evenements_avec_reponses.append((i, event, reponse))
    
    if not evenements_avec_reponses:
        st.info("Vous n'avez encore répondu à aucun événement")
        return
    
    # Trier par date
    evenements_avec_reponses.sort(key=lambda x: x[1].date_debut, reverse=True)
    
    for event_idx, event, reponse in evenements_avec_reponses:
        with st.expander(f"📅 {event.matiere.nom} - {event.date_debut.strftime('%d/%m/%Y %H:%M')}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**Professeur:** {event.matiere.professeur}")
                st.write(f"**Salle:** {event.matiere.salle}")
                if event.description:
                    st.write(f"**Description:** {event.description}")
            
            with col2:
                status_info = {
                    "j_y_vais": ("✅ Présent", "success"),
                    "j_y_vais_pas": ("❌ Absent", "error"),
                    "non_repondu": ("❓ Incertain", "warning")
                }
                
                status_text, status_type = status_info[reponse.statut.value]
                if status_type == "success":
                    st.success(status_text)
                elif status_type == "error":
                    st.error(status_text)
                else:
                    st.warning(status_text)
                
                st.caption(f"Répondu le {reponse.timestamp.strftime('%d/%m/%Y à %H:%M')}")
            
            # Possibilité de changer la réponse
            st.markdown("**Modifier votre réponse:**")
            calendar_views = st.session_state.calendar_views
            calendar_views.show_response_buttons(event_idx, event, username)