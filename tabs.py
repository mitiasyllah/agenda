import streamlit as st
import datetime
import calendar

def toggle_presence_buttons(event_id):
    st.session_state.clicked_events[event_id] = not st.session_state.clicked_events.get(event_id, False)
    st.rerun()

def show_tabs(agenda, bg_color, text_color, card_bg, primary_color, success_color, danger_color):
    # --- ONGLETS PRINCIPAUX ---
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Vue Semaine", "Vue Jour", "Matières", "Vue Mois", "Recherche"])

    with tab1:
        show_week_view(agenda, text_color, success_color, danger_color)

    with tab2:
        show_day_view(agenda, text_color, success_color, danger_color)

    with tab3:
        show_subjects_view(agenda)

    with tab4:
        show_month_view(agenda, bg_color, text_color, card_bg, primary_color, success_color, danger_color)

    with tab5:
        show_search_view(agenda, text_color, success_color, danger_color)

def show_week_view(agenda, text_color, success_color, danger_color):
    st.header("Emploi du temps de la semaine")

    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("◀ Semaine précédente", use_container_width=True):
            if 'date_courante' not in st.session_state:
                st.session_state.date_courante = datetime.datetime.now()
            st.session_state.date_courante -= datetime.timedelta(weeks=1)
            st.rerun()

    with col2:
        if 'date_courante' not in st.session_state:
            st.session_state.date_courante = datetime.datetime.now()

        date_courante = st.session_state.date_courante
        debut_semaine = date_courante - datetime.timedelta(days=date_courante.weekday())
        fin_semaine = debut_semaine + datetime.timedelta(days=6)
        st.subheader(f"Semaine du {debut_semaine.strftime('%d/%m/%Y')} au {fin_semaine.strftime('%d/%m/%Y')}")

    with col3:
        if st.button("Semaine suivante ▶", use_container_width=True):
            st.session_state.date_courante += datetime.timedelta(weeks=1)
            st.rerun()

    evenements_semaine = agenda.get_evenements_semaine(date_courante)
    cols = st.columns(7)
    jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']

    for i, col in enumerate(cols):
        with col:
            jour_data = evenements_semaine[i]
            st.subheader(f"**{jours[i]}**\n{jour_data['date'].strftime('%d/%m')}")
            if jour_data['evenements']:
                for event in jour_data['evenements']:
                    event_id = id(event)
                    presence = st.session_state.presence_events.get(event_id, "non_defini")
                    is_clicked = st.session_state.clicked_events.get(event_id, False)
                    
                    # Afficher l'événement avec des ronds colorés
                    circle_color = event.matiere.couleur
                    circle_style = f"background-color: {circle_color}30; border: 2px solid {circle_color}; color: {text_color};"
                    
                    if presence == "present":
                        circle_style = f"background-color: {success_color}30; border: 3px solid {success_color}; color: {text_color};"
                    elif presence == "absent":
                        circle_style = f"background-color: {danger_color}30; border: 3px solid {danger_color}; color: {text_color}; opacity: 0.7;"
                    if is_clicked:
                        circle_style += " animation: pulse 0.5s ease-in-out;"
                        
                    st.markdown(
                        f"""
                        <div class='calendar-circle' style='{circle_style}'>
                            {event.date_debut.strftime('%H:%M')}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    st.markdown(f"**{event.matiere.nom}**")
                    st.markdown(f"*{event.matiere.professeur}*")
                    st.markdown(f"`{event.matiere.salle}`")
                    
                    # Afficher les boutons Oui/Non seulement si l'événement est cliqué
                    if is_clicked:
                        col_btn1, col_btn2 = st.columns(2)
                        with col_btn1:
                            if st.button("✅ Oui", key=f"present_{event_id}_{i}", use_container_width=True):
                                st.session_state.presence_events[event_id] = "present"
                                st.session_state.clicked_events[event_id] = False
                                st.rerun()
                        with col_btn2:
                            if st.button("❌ Non", key=f"absent_{event_id}_{i}", use_container_width=True):
                                st.session_state.presence_events[event_id] = "absent"
                                st.session_state.clicked_events[event_id] = False
                                st.rerun()
                    else:
                        if st.button("📝 Marquer présence", key=f"mark_{event_id}_{i}", use_container_width=True):
                            toggle_presence_buttons(event_id)
            else:
                st.info("Aucun cours")

    total_cours = sum(len(jour['evenements']) for jour in evenements_semaine)
    total_heures = sum((e.date_fin - e.date_debut).total_seconds() / 3600 for jour in evenements_semaine for e in jour['evenements'])
    st.metric("Total des cours cette semaine", total_cours)
    st.metric("Total des heures cette semaine", f"{total_heures:.1f}h")

def show_day_view(agenda, text_color, success_color, danger_color):
    st.header("Emploi du temps du jour")

    date_jour = st.date_input("Sélectionnez une date", value=datetime.datetime.now().date(), key="date_jour_selector")
    evenements_jour = agenda.get_evenements_par_jour(datetime.datetime.combine(date_jour, datetime.time()))
    st.subheader(f"{date_jour.strftime('%A %d %B %Y')}")

    if evenements_jour:
        for idx, event in enumerate(sorted(evenements_jour, key=lambda x: x.date_debut)):
            event_id = id(event)
            presence = st.session_state.presence_events.get(event_id, "non_defini")
            is_clicked = st.session_state.clicked_events.get(event_id, False)
            
            col1, col2 = st.columns([4, 1])
            with col1:
                # Carte avec design rond et coloré
                circle_color = event.matiere.couleur
                circle_style = f"background-color: {circle_color}30; border: 2px solid {circle_color}; border-radius: 15px; padding: 15px; margin: 10px 0;"
                
                if presence == "present":
                    circle_style = f"background-color: {success_color}30; border: 3px solid {success_color}; border-radius: 15px; padding: 15px; margin: 10px 0;"
                elif presence == "absent":
                    circle_style = f"background-color: {danger_color}30; border: 3px solid {danger_color}; border-radius: 15px; padding: 15px; margin: 10px 0; opacity: 0.7;"
                
                st.markdown(
                    f"""
                    <div style='{circle_style}'>
                        <h4>🕒 {event.date_debut.strftime('%H:%M')} - {event.date_fin.strftime('%H:%M')}</h4>
                        <h3>📚 {event.matiere.nom}</h3>
                        <p>👨‍🏫 {event.matiere.professeur}</p>
                        <p>🏫 {event.matiere.salle}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            with col2:
                # Afficher les boutons Oui/Non seulement si l'événement est cliqué
                if is_clicked:
                    if st.button("✅ Oui", key=f"present_jour_{event_id}", use_container_width=True):
                        st.session_state.presence_events[event_id] = "present"
                        st.session_state.clicked_events[event_id] = False
                        st.rerun()
                    if st.button("❌ Non", key=f"absent_jour_{event_id}", use_container_width=True):
                        st.session_state.presence_events[event_id] = "absent"
                        st.session_state.clicked_events[event_id] = False
                        st.rerun()
                else:
                    if st.button("📝", key=f"mark_jour_{event_id}", use_container_width=True):
                        toggle_presence_buttons(event_id)
                
                if st.session_state.role == "admin":
                    if st.button("✏️", key=f"edit_event_{idx}"):
                        st.session_state.edit_event_idx = idx
                        st.session_state.edit_event_date = date_jour
                    if st.button("🗑️", key=f"del_event_{idx}"):
                        agenda.supprimer_evenement(agenda.evenements.index(event))
                        if event_id in st.session_state.presence_events:
                            del st.session_state.presence_events[event_id]
                        if event_id in st.session_state.clicked_events:
                            del st.session_state.clicked_events[event_id]
                        st.success("Événement supprimé !")
                        st.rerun()
        
        # Statistiques de présence
        presents = sum(1 for e in evenements_jour if st.session_state.presence_events.get(id(e)) == "present")
        absents = sum(1 for e in evenements_jour if st.session_state.presence_events.get(id(e)) == "absent")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Nombre de cours aujourd'hui", len(evenements_jour))
        with col2:
            st.metric("Présences confirmées", presents)
        with col3:
            st.metric("Absences confirmées", absents)
    else:
        st.info("Aucun cours prévu pour cette date")

def show_subjects_view(agenda):
    st.header("Liste des Matières")
    if agenda.matieres:
        st.metric("Nombre total de matières", len(agenda.matieres))
        for idx, matiere in enumerate(agenda.matieres):
            # Calculer le nombre d'événements pour cette matière
            nb_cours = sum(1 for e in agenda.evenements if e.matiere == matiere)
            
            col1, col2, col3 = st.columns([4, 1, 1])
            with col1:
                # Carte matière avec design rond
                st.markdown(
                    f"""
                    <div class='matiére-card' style='background-color: {matiere.couleur}30; 
                                padding: 25px; border-radius: 20px; 
                                border: 3px solid {matiere.couleur};
                                margin: 15px 0; min-height: 150px;'>
                        <h3>📚 {matiere.nom}</h3>
                        <p style='font-size: 1.1em;'><strong>👨‍🏫 Professeur:</strong> {matiere.professeur}</p>
                        <p style='font-size: 1.1em;'><strong>🏫 Salle:</strong> {matiere.salle}</p>
                        <p style='font-size: 1.1em;'><strong>📅 Nombre de cours:</strong> {nb_cours}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with col2:
                if st.session_state.role == "admin":
                    if st.button("✏️", key=f"edit_matiere_{idx}"):
                        st.session_state.edit_matiere_idx = idx
            with col3:
                if st.session_state.role == "admin":
                    if st.button("🗑️", key=f"del_matiere_{idx}"):
                        # Supprimer aussi les présences associées
                        events_to_remove = [id(e) for e in agenda.evenements if e.matiere == matiere]
                        for event_id in events_to_remove:
                            if event_id in st.session_state.presence_events:
                                del st.session_state.presence_events[event_id]
                            if event_id in st.session_state.clicked_events:
                                del st.session_state.clicked_events[event_id]
                        agenda.supprimer_matiere(idx)
                        st.success("Matière supprimée !")
                        st.rerun()

def show_month_view(agenda, bg_color, text_color, card_bg, primary_color, success_color, danger_color):
    st.header("Vue Mois")
    
    # Sélection du mois et année
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("◀ Mois précédent", use_container_width=True):
            if 'mois_courant' not in st.session_state:
                st.session_state.mois_courant = datetime.datetime.now().month
                st.session_state.annee_courante = datetime.datetime.now().year
            st.session_state.mois_courant -= 1
            if st.session_state.mois_courant == 0:
                st.session_state.mois_courant = 12
                st.session_state.annee_courante -= 1
            st.rerun()
    
    with col2:
        if 'mois_courant' not in st.session_state:
            st.session_state.mois_courant = datetime.datetime.now().month
            st.session_state.annee_courante = datetime.datetime.now().year
        
        mois_courant = st.session_state.mois_courant
        annee_courante = st.session_state.annee_courante
        nom_mois = calendar.month_name[mois_courant]
        st.subheader(f"{nom_mois} {annee_courante}")
    
    with col3:
        if st.button("Mois suivant ▶", use_container_width=True):
            st.session_state.mois_courant += 1
            if st.session_state.mois_courant == 13:
                st.session_state.mois_courant = 1
                st.session_state.annee_courante += 1
            st.rerun()
    
    # Création du calendrier avec ronds
    cal = calendar.Calendar(firstweekday=0)
    jours_semaine = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
    mois = cal.monthdayscalendar(annee_courante, mois_courant)
    
    # En-têtes des jours
    cols = st.columns(7)
    for i, jour in enumerate(jours_semaine):
        with cols[i]:
            st.markdown(
                f"<div style='text-align: center; font-weight: bold; padding: 6px; background-color: {card_bg}; border-radius: 15px; font-size: 0.8em;'>{jour}</div>",
                unsafe_allow_html=True
            )
    
    # Grille du calendrier avec ronds
    aujourdhui = datetime.datetime.now().date()
    
    for semaine in mois:
        cols = st.columns(7)
        for i, jour in enumerate(semaine):
            with cols[i]:
                if jour != 0:
                    date_jour = datetime.date(annee_courante, mois_courant, jour)
                    est_aujourdhui = (date_jour == aujourdhui)
                    
                    # Couleur de fond pour aujourd'hui
                    bg_color_circle = primary_color if est_aujourdhui else "transparent"
                    text_color_cal = "white" if est_aujourdhui else text_color
                    
                    # Événements de ce jour
                    evenements_jour = agenda.get_evenements_par_jour(
                        datetime.datetime.combine(date_jour, datetime.time())
                    )
                    
                    # Afficher le jour comme un rond
                    circle_style = f"background-color: {bg_color_circle}; color: {text_color_cal};"
                    if evenements_jour:
                        # Prendre la couleur du premier événement
                        event_color = evenements_jour[0].matiere.couleur
                        circle_style = f"background-color: {event_color}30; border: 2px solid {event_color}; color: {text_color};"
                    
                    st.markdown(
                        f"""
                        <div class='calendar-circle' style='{circle_style}'>
                            {jour}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # Afficher les événements sous forme de petits ronds
                    if evenements_jour:
                        event_cols = st.columns(len(evenements_jour))
                        for idx, event in enumerate(sorted(evenements_jour, key=lambda x: x.date_debut)):
                            with event_cols[idx]:
                                event_id = id(event)
                                presence = st.session_state.presence_events.get(event_id, "non_defini")
                                
                                dot_color = event.matiere.couleur
                                if presence == "present":
                                    dot_color = success_color
                                elif presence == "absent":
                                    dot_color = danger_color
                                
                                st.markdown(
                                    f"""
                                    <div style='width: 20px; height: 20px; border-radius: 50%; 
                                             background-color: {dot_color}; margin: 2px auto;
                                             cursor: pointer;' 
                                             onclick='this.style.transform="scale(1.2)"'
                                             title='{event.matiere.nom} - {event.date_debut.strftime("%H:%M")}'>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
    
    # Métriques du mois
    evenements_mois = [
        e for e in agenda.evenements 
        if e.date_debut.month == mois_courant and e.date_debut.year == annee_courante
    ]
    total_cours_mois = len(evenements_mois)
    total_heures_mois = sum(
        (e.date_fin - e.date_debut).total_seconds() / 3600 
        for e in evenements_mois
    )
    
    presents_mois = sum(1 for e in evenements_mois if st.session_state.presence_events.get(id(e)) == "present")
    absents_mois = sum(1 for e in evenements_mois if st.session_state.presence_events.get(id(e)) == "absent")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total des cours ce mois", total_cours_mois)
    with col2:
        st.metric("Total des heures ce mois", f"{total_heures_mois:.1f}h")
    with col3:
        st.metric("Présences", presents_mois)
    with col4:
        st.metric("Absences", absents_mois)

def show_search_view(agenda, text_color, success_color, danger_color):
    st.header("Recherche")
    terme_recherche = st.text_input("🔍 Rechercher un cours, un professeur ou une salle")
    
    if terme_recherche:
        resultats = []
        for event in agenda.evenements:
            if (terme_recherche.lower() in event.matiere.nom.lower() or
                terme_recherche.lower() in event.matiere.professeur.lower() or
                terme_recherche.lower() in event.matiere.salle.lower() or
                terme_recherche.lower() in event.description.lower()):
                resultats.append(event)
        
        if resultats:
            st.subheader(f"🎯 {len(resultats)} résultat(s) trouvé(s)")
            for event in resultats:
                event_id = id(event)
                presence = st.session_state.presence_events.get(event_id, "non_defini")
                is_clicked = st.session_state.clicked_events.get(event_id, False)
                
                col1, col2 = st.columns([4, 1])
                with col1:
                    # Carte avec design rond
                    circle_color = event.matiere.couleur
                    circle_style = f"background-color: {circle_color}30; border: 2px solid {circle_color}; border-radius: 15px; padding: 15px; margin: 10px 0;"
                    
                    if presence == "present":
                        circle_style = f"background-color: {success_color}30; border: 3px solid {success_color}; border-radius: 15px; padding: 15px; margin: 10px 0;"
                    elif presence == "absent":
                        circle_style = f"background-color: {danger_color}30; border: 3px solid {danger_color}; border-radius: 15px; padding: 15px; margin: 10px 0; opacity: 0.7;"
                    
                    st.markdown(
                        f"""
                        <div style='{circle_style}'>
                            <h4>📅 {event.date_debut.strftime('%d/%m/%Y %H:%M')} - {event.date_fin.strftime('%H:%M')}</h4>
                            <h3>📚 {event.matiere.nom}</h3>
                            <p>👨‍🏫 {event.matiere.professeur}</p>
                            <p>🏫 {event.matiere.salle}</p>
                            <p>📝 {event.description}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with col2:
                    # Afficher les boutons Oui/Non seulement si l'événement est cliqué
                    if is_clicked:
                        if st.button("✅ Oui", key=f"search_present_{event_id}", use_container_width=True):
                            st.session_state.presence_events[event_id] = "present"
                            st.session_state.clicked_events[event_id] = False
                            st.rerun()
                        if st.button("❌ Non", key=f"search_absent_{event_id}", use_container_width=True):
                            st.session_state.presence_events[event_id] = "absent"
                            st.session_state.clicked_events[event_id] = False
                            st.rerun()
                    else:
                        if st.button("📝", key=f"search_mark_{event_id}", use_container_width=True):
                            toggle_presence_buttons(event_id)
        else:
            st.info("Aucun résultat trouvé pour votre recherche")
    else:
        st.info("Entrez un terme de recherche pour trouver vos cours")