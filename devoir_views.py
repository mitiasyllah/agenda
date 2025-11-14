import streamlit as st
import datetime
from models import StatutDevoir
import os

def show_devoir_views(devoir_manager, username, role):
    """Interface principale pour les devoirs selon le rôle"""
    if role in ["professeur", "admin"]:
        show_professor_devoir_interface(devoir_manager, username)
    else:
        show_student_devoir_interface(devoir_manager, username)

def show_professor_devoir_interface(devoir_manager, username):
    """Interface professeur pour gérer les devoirs"""
    st.markdown("# 📝 Gestion des Devoirs")
    
    # Statistiques rapides
    mes_devoirs = devoir_manager.get_devoirs_par_professeur(username)
    stats = devoir_manager.get_statistiques_globales()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📚 Mes devoirs", len(mes_devoirs))
    with col2:
        devoirs_actifs = len([d for d in mes_devoirs if d.date_limite > datetime.datetime.now()])
        st.metric("⏰ Devoirs actifs", devoirs_actifs)
    with col3:
        total_rendus = sum(len(d.rendus) for d in mes_devoirs)
        st.metric("📄 Rendus reçus", total_rendus)
    
    st.markdown("---")
    
    # Onglets pour les différentes fonctions
    tab1, tab2, tab3 = st.tabs(["➕ Créer un devoir", "📋 Mes devoirs", "📊 Corrections"])
    
    with tab1:
        show_create_devoir_form(devoir_manager, username)
    
    with tab2:
        show_professor_devoirs_list(devoir_manager, username)
    
    with tab3:
        show_correction_interface(devoir_manager, username)

def show_create_devoir_form(devoir_manager, created_by):
    """Formulaire de création de devoir"""
    st.markdown("## ➕ Créer un Nouveau Devoir")
    
    # Récupérer les matières depuis l'agenda manager
    agenda = st.session_state.agenda
    
    with st.form("create_devoir_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📚 Informations du Devoir")
            
            titre = st.text_input("Titre du devoir *", placeholder="Ex: Exercices chapitre 5")
            
            # Sélection de matière
            if agenda.matieres:
                matiere_options = [f"{m.nom} - {m.professeur}" for m in agenda.matieres]
                selected_matiere_idx = st.selectbox(
                    "Matière *", 
                    range(len(matiere_options)), 
                    format_func=lambda x: matiere_options[x]
                )
                selected_matiere = agenda.matieres[selected_matiere_idx]
            else:
                st.error("❌ Aucune matière disponible. Créez d'abord une matière dans la section Gestion.")
                return
            
            description = st.text_area(
                "Description du devoir *", 
                height=120,
                placeholder="Décrivez les consignes, les chapitres à réviser, etc."
            )
            
            # Fichier de consigne
            fichier_consigne = st.file_uploader(
                "Fichier de consigne (optionnel)",
                type=['pdf', 'doc', 'docx', 'txt', 'png', 'jpg', 'jpeg'],
                help="Téléchargez un fichier avec les consignes détaillées"
            )
        
        with col2:
            st.markdown("### 📅 Planification")
            
            # Dates
            date_publication = st.date_input(
                "Date de publication *", 
                datetime.date.today(),
                help="Date à partir de laquelle le devoir sera visible"
            )
            
            heure_publication = st.time_input(
                "Heure de publication", 
                datetime.time(8, 0)
            )
            
            date_limite = st.date_input(
                "Date limite de rendu *", 
                datetime.date.today() + datetime.timedelta(days=7)
            )
            
            heure_limite = st.time_input(
                "Heure limite", 
                datetime.time(23, 59)
            )
            
            # Points
            points_max = st.number_input("Points maximum", min_value=1, max_value=100, value=20)
            
            # Aperçu
            st.markdown("### 👀 Aperçu")
            duree = (datetime.datetime.combine(date_limite, heure_limite) - 
                    datetime.datetime.combine(date_publication, heure_publication))
            
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {selected_matiere.couleur}20, {selected_matiere.couleur}10);
                border-left: 5px solid {selected_matiere.couleur};
                padding: 15px;
                border-radius: 8px;
            ">
                <h4 style="color: {selected_matiere.couleur};">📝 {titre or 'Titre du devoir'}</h4>
                <p><strong>📚 Matière:</strong> {selected_matiere.nom}</p>
                <p><strong>📅 Publication:</strong> {date_publication.strftime('%d/%m/%Y')} à {heure_publication}</p>
                <p><strong>⏰ Date limite:</strong> {date_limite.strftime('%d/%m/%Y')} à {heure_limite}</p>
                <p><strong>📈 Points:</strong> {points_max} pts</p>
                <p><strong>⏱️ Durée:</strong> {duree.days} jour(s)</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Bouton de création
        st.markdown("---")
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        
        with col_btn2:
            if st.form_submit_button("📝 CRÉER LE DEVOIR", type="primary", use_container_width=True):
                # Validation
                if not titre or not description:
                    st.error("❌ Veuillez remplir tous les champs obligatoires")
                    return
                
                datetime_publication = datetime.datetime.combine(date_publication, heure_publication)
                datetime_limite = datetime.datetime.combine(date_limite, heure_limite)
                
                if datetime_limite <= datetime_publication:
                    st.error("❌ La date limite doit être après la date de publication")
                    return
                
                # Créer le devoir
                devoir = devoir_manager.ajouter_devoir(
                    titre, description, selected_matiere,
                    datetime_publication, datetime_limite,
                    fichier_consigne, created_by
                )
                
                devoir.points_max = points_max
                devoir_manager.save_devoirs()
                
                # Message de succès
                st.markdown("""
                <div style="
                    background: linear-gradient(135deg, #28a745, #20c997);
                    color: white;
                    padding: 20px;
                    border-radius: 10px;
                    text-align: center;
                    animation: pulse 1s ease-in-out;
                ">
                    <h3>🎉 DEVOIR CRÉÉ AVEC SUCCÈS !</h3>
                    <p>✅ Le devoir sera visible par les élèves le {date_publication.strftime('%d/%m/%Y')} à {heure_publication}</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.balloons()
                st.rerun()

def show_professor_devoirs_list(devoir_manager, username):
    """Liste des devoirs du professeur"""
    st.markdown("## 📋 Mes Devoirs")
    
    mes_devoirs = devoir_manager.get_devoirs_par_professeur(username)
    
    if not mes_devoirs:
        st.info("📭 Vous n'avez créé aucun devoir pour le moment")
        return
    
    # Filtres
    col1, col2 = st.columns(2)
    with col1:
        filtre_statut = st.selectbox(
            "Filtrer par statut",
            ["Tous", "Actifs", "Expirés", "À corriger"],
            key="filter_prof_devoirs"
        )
    
    with col2:
        # Tri
        tri_option = st.selectbox(
            "Trier par",
            ["Date de création", "Date limite", "Titre"],
            key="sort_prof_devoirs"
        )
    
    # Appliquer les filtres et le tri
    devoirs_filtres = mes_devoirs.copy()
    now = datetime.datetime.now()
    
    if filtre_statut == "Actifs":
        devoirs_filtres = [d for d in devoirs_filtres if d.date_limite > now]
    elif filtre_statut == "Expirés":
        devoirs_filtres = [d for d in devoirs_filtres if d.date_limite <= now]
    elif filtre_statut == "À corriger":
        devoirs_filtres = [d for d in devoirs_filtres if any(r.note is None for r in d.rendus)]
    
    # Tri
    if tri_option == "Date de création":
        devoirs_filtres.sort(key=lambda x: x.created_at, reverse=True)
    elif tri_option == "Date limite":
        devoirs_filtres.sort(key=lambda x: x.date_limite)
    else:
        devoirs_filtres.sort(key=lambda x: x.titre)
    
    # Affichage des devoirs
    for i, devoir in enumerate(devoirs_filtres):
        devoir_index = mes_devoirs.index(devoir)  # Index dans la liste originale
        
        # Déterminer le statut
        est_expire = devoir.date_limite < now
        est_publie = devoir.date_publication <= now
        
        if est_expire:
            status_color = "#dc3545"
            status_text = "🔴 Expiré"
        elif not est_publie:
            status_color = "#ffc107"
            status_text = "🟡 Non publié"
        else:
            status_color = "#28a745"
            status_text = "🟢 Actif"
        
        with st.expander(f"📝 {devoir.titre} - {status_text}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**📚 Matière:** {devoir.matiere.nom}")
                st.write(f"**📅 Publication:** {devoir.date_publication.strftime('%d/%m/%Y à %H:%M')}")
                st.write(f"**⏰ Date limite:** {devoir.date_limite.strftime('%d/%m/%Y à %H:%M')}")
                st.write(f"**📈 Points:** {devoir.points_max} pts")
                
                if devoir.description:
                    st.write(f"**📝 Description:** {devoir.description}")
                
                if devoir.fichier_consigne_path and os.path.exists(devoir.fichier_consigne_path):
                    with open(devoir.fichier_consigne_path, "rb") as f:
                        st.download_button(
                            "📥 Télécharger la consigne",
                            f.read(),
                            file_name=os.path.basename(devoir.fichier_consigne_path),
                            key=f"download_consigne_{devoir_index}"
                        )
            
            with col2:
                # Statistiques des rendus
                stats = devoir.get_statistiques_rendus()
                total_rendus = len(devoir.rendus)
                
                st.metric("📄 Rendus", total_rendus)
                
                if total_rendus > 0:
                    rendus_notes = len([r for r in devoir.rendus if r.note is not None])
                    st.metric("✅ Corrigés", f"{rendus_notes}/{total_rendus}")
                    
                    if rendus_notes > 0:
                        moyenne = sum(r.note for r in devoir.rendus if r.note is not None) / rendus_notes
                        st.metric("📊 Moyenne", f"{moyenne:.1f}/{devoir.points_max}")
                
                # Boutons d'action
                if st.button("📊 Voir les rendus", key=f"voir_rendus_{devoir_index}"):
                    st.session_state[f'show_rendus_{devoir_index}'] = True
                
                if st.button("🗑️ Supprimer", key=f"del_devoir_{devoir_index}", type="secondary"):
                    if devoir_manager.supprimer_devoir(mes_devoirs.index(devoir)):
                        st.success("Devoir supprimé !")
                        st.rerun()
            
            # Afficher les rendus si demandé
            if st.session_state.get(f'show_rendus_{devoir_index}', False):
                st.markdown("---")
                show_devoir_rendus(devoir, devoir_index, devoir_manager)

def show_devoir_rendus(devoir, devoir_index, devoir_manager):
    """Affiche les rendus d'un devoir"""
    st.markdown("### 📄 Rendus des élèves")
    
    if not devoir.rendus:
        st.info("Aucun rendu pour ce devoir")
        return
    
    for rendu in devoir.rendus:
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**👤 Élève:** {rendu.username}")
                st.write(f"**📅 Rendu le:** {rendu.timestamp.strftime('%d/%m/%Y à %H:%M')}")
                
                if rendu.commentaire:
                    st.write(f"**💬 Commentaire:** {rendu.commentaire}")
                
                # Statut du rendu
                if rendu.timestamp > devoir.date_limite:
                    st.error("⏰ Rendu en retard")
                else:
                    st.success("✅ Rendu à temps")
                
                # Télécharger le fichier
                if rendu.fichier_path and os.path.exists(rendu.fichier_path):
                    with open(rendu.fichier_path, "rb") as f:
                        st.download_button(
                            "📥 Télécharger le rendu",
                            f.read(),
                            file_name=os.path.basename(rendu.fichier_path),
                            key=f"download_rendu_{rendu.username}_{devoir_index}"
                        )
            
            with col2:
                # Note actuelle
                if rendu.note is not None:
                    st.metric("📊 Note", f"{rendu.note}/{devoir.points_max}")
                    if rendu.commentaire_prof:
                        st.write(f"**👨‍🏫 Commentaire:** {rendu.commentaire_prof}")
                else:
                    st.info("Non noté")
            
            with col3:
                # Interface de notation
                with st.form(f"note_form_{rendu.username}_{devoir_index}"):
                    note = st.number_input(
                        "Note", 
                        min_value=0.0, 
                        max_value=float(devoir.points_max),
                        value=float(rendu.note) if rendu.note is not None else 0.0,
                        step=0.5,
                        key=f"note_{rendu.username}_{devoir_index}"
                    )
                    
                    commentaire_prof = st.text_area(
                        "Commentaire", 
                        value=rendu.commentaire_prof,
                        height=60,
                        key=f"comment_{rendu.username}_{devoir_index}"
                    )
                    
                    if st.form_submit_button("💾 Noter"):
                        if devoir_manager.noter_devoir(devoir_index, rendu.username, note, commentaire_prof):
                            st.success("Note enregistrée !")
                            st.rerun()
        
        st.markdown("---")

def show_correction_interface(devoir_manager, username):
    """Interface de correction des devoirs"""
    st.markdown("## 📊 Interface de Correction")
    
    mes_devoirs = devoir_manager.get_devoirs_par_professeur(username)
    devoirs_a_corriger = []
    
    for devoir in mes_devoirs:
        rendus_non_notes = [r for r in devoir.rendus if r.note is None]
        if rendus_non_notes:
            devoirs_a_corriger.append((devoir, len(rendus_non_notes)))
    
    if not devoirs_a_corriger:
        st.success("🎉 Tous vos devoirs sont corrigés !")
        return
    
    # Statistiques de correction
    col1, col2 = st.columns(2)
    with col1:
        st.metric("📝 Devoirs à corriger", len(devoirs_a_corriger))
    with col2:
        total_rendus_non_notes = sum(count for _, count in devoirs_a_corriger)
        st.metric("📄 Rendus non notés", total_rendus_non_notes)
    
    st.markdown("---")
    
    # Liste des devoirs nécessitant une correction
    for devoir, nb_non_notes in devoirs_a_corriger:
        with st.expander(f"📝 {devoir.titre} - {nb_non_notes} rendu(s) à corriger"):
            devoir_index = mes_devoirs.index(devoir)
            show_devoir_rendus(devoir, devoir_index, devoir_manager)

def show_student_devoir_interface(devoir_manager, username):
    """Interface élève pour voir et rendre les devoirs"""
    st.markdown("# 📚 Mes Devoirs")
    
    # Récupérer les devoirs visibles pour cet élève
    devoirs_visibles = devoir_manager.get_devoirs_pour_eleve(username)
    
    if not devoirs_visibles:
        st.info("📭 Aucun devoir disponible pour le moment")
        return
    
    # Statistiques rapides pour l'élève
    now = datetime.datetime.now()
    devoirs_actifs = [d for d in devoirs_visibles if d.date_limite > now]
    devoirs_expires = [d for d in devoirs_visibles if d.date_limite <= now]
    mes_rendus = [d for d in devoirs_visibles if d.get_rendu_eleve(username)]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📝 Devoirs actifs", len(devoirs_actifs))
    with col2:
        st.metric("✅ Mes rendus", len(mes_rendus))
    with col3:
        st.metric("⏰ Expirés", len(devoirs_expires))
    
    st.markdown("---")
    
    # Onglets pour organiser les devoirs
    tab1, tab2, tab3 = st.tabs(["📋 Devoirs actifs", "✅ Mes rendus", "📊 Historique"])
    
    with tab1:
        show_active_devoirs_for_student(devoirs_actifs, devoir_manager, username)
    
    with tab2:
        show_student_rendus(mes_rendus, username)
    
    with tab3:
        show_student_devoir_history(devoirs_visibles, username)

def show_active_devoirs_for_student(devoirs_actifs, devoir_manager, username):
    """Affiche les devoirs actifs pour l'élève"""
    st.markdown("## 📋 Devoirs à Rendre")
    
    if not devoirs_actifs:
        st.success("🎉 Aucun devoir actif ! Vous êtes à jour.")
        return
    
    # Trier par date limite
    devoirs_actifs.sort(key=lambda x: x.date_limite)
    
    for i, devoir in enumerate(devoirs_actifs):
        devoir_index = devoir_manager.devoirs.index(devoir)
        rendu_existant = devoir.get_rendu_eleve(username)
        
        # Calculer le temps restant
        temps_restant = devoir.date_limite - datetime.datetime.now()
        
        if temps_restant.days > 0:
            urgence_color = "#28a745" if temps_restant.days > 3 else "#ffc107" if temps_restant.days > 1 else "#dc3545"
            temps_text = f"{temps_restant.days} jour(s)"
        elif temps_restant.seconds > 0:
            heures_restantes = temps_restant.seconds // 3600
            urgence_color = "#dc3545"
            temps_text = f"{heures_restantes}h restantes"
        else:
            urgence_color = "#6c757d"
            temps_text = "Expiré"
        
        with st.expander(f"📝 {devoir.titre} - ⏰ {temps_text}", expanded=temps_restant.days <= 1):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, {devoir.matiere.couleur}20, {devoir.matiere.couleur}10);
                    border-left: 5px solid {devoir.matiere.couleur};
                    padding: 15px;
                    border-radius: 8px;
                ">
                    <h4 style="color: {devoir.matiere.couleur};">📚 {devoir.matiere.nom}</h4>
                    <p><strong>👨‍🏫 Professeur:</strong> {devoir.matiere.professeur}</p>
                    <p><strong>📅 Date limite:</strong> {devoir.date_limite.strftime('%d/%m/%Y à %H:%M')}</p>
                    <p><strong>📈 Points:</strong> {devoir.points_max} pts</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.write(f"**📝 Description:**")
                st.write(devoir.description)
                
                # Fichier de consigne à télécharger
                if devoir.fichier_consigne_path and os.path.exists(devoir.fichier_consigne_path):
                    with open(devoir.fichier_consigne_path, "rb") as f:
                        st.download_button(
                            "📥 Télécharger la consigne",
                            f.read(),
                            file_name=os.path.basename(devoir.fichier_consigne_path),
                            key=f"download_consigne_student_{devoir_index}"
                        )
            
            with col2:
                # Statut du rendu
                if rendu_existant:
                    if rendu_existant.note is not None:
                        st.success(f"✅ Noté: {rendu_existant.note}/{devoir.points_max}")
                        if rendu_existant.commentaire_prof:
                            st.info(f"💬 {rendu_existant.commentaire_prof}")
                    else:
                        st.info("📄 Rendu en attente de correction")
                    
                    st.write(f"**📅 Rendu le:** {rendu_existant.timestamp.strftime('%d/%m/%Y à %H:%M')}")
                    
                    if rendu_existant.timestamp > devoir.date_limite:
                        st.error("⏰ Rendu en retard")
                else:
                    if temps_restant.total_seconds() > 0:
                        st.warning("📋 Devoir non rendu")
                    else:
                        st.error("❌ Non rendu - Expiré")
                
                # Interface de rendu (si pas expiré)
                if temps_restant.total_seconds() > 0:
                    st.markdown("---")
                    st.markdown("**📤 Rendre le devoir:**")
                    
                    with st.form(f"rendu_form_{devoir_index}"):
                        fichier_rendu = st.file_uploader(
                            "Fichier à rendre",
                            key=f"file_{devoir_index}",
                            help="Formats acceptés: PDF, DOC, TXT, images"
                        )
                        
                        commentaire = st.text_area(
                            "Commentaire (optionnel)",
                            value=rendu_existant.commentaire if rendu_existant else "",
                            height=60,
                            key=f"comment_{devoir_index}"
                        )
                        
                        action_text = "🔄 Modifier le rendu" if rendu_existant else "📤 Rendre le devoir"
                        
                        if st.form_submit_button(action_text, type="primary"):
                            if fichier_rendu or commentaire:
                                success = devoir_manager.rendre_devoir(
                                    devoir_index, username, fichier_rendu, commentaire
                                )
                                if success:
                                    st.success("✅ Devoir rendu avec succès !")
                                    st.balloons()
                                    st.rerun()
                                else:
                                    st.error("❌ Erreur lors du rendu")
                            else:
                                st.warning("Veuillez ajouter un fichier ou un commentaire")

def show_student_rendus(mes_rendus, username):
    """Affiche les devoirs déjà rendus par l'élève"""
    st.markdown("## ✅ Mes Devoirs Rendus")
    
    if not mes_rendus:
        st.info("📭 Vous n'avez encore rendu aucun devoir")
        return
    
    # Trier par date de rendu
    mes_rendus_avec_info = []
    for devoir in mes_rendus:
        rendu = devoir.get_rendu_eleve(username)
        if rendu:
            mes_rendus_avec_info.append((devoir, rendu))
    
    mes_rendus_avec_info.sort(key=lambda x: x[1].timestamp, reverse=True)
    
    for devoir, rendu in mes_rendus_avec_info:
        with st.expander(f"📝 {devoir.titre} - {devoir.matiere.nom}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**📚 Matière:** {devoir.matiere.nom}")
                st.write(f"**👨‍🏫 Professeur:** {devoir.matiere.professeur}")
                st.write(f"**📤 Rendu le:** {rendu.timestamp.strftime('%d/%m/%Y à %H:%M')}")
                st.write(f"**⏰ Date limite était:** {devoir.date_limite.strftime('%d/%m/%Y à %H:%M')}")
                
                if rendu.commentaire:
                    st.write(f"**💬 Mon commentaire:** {rendu.commentaire}")
                
                # Télécharger le fichier rendu
                if rendu.fichier_path and os.path.exists(rendu.fichier_path):
                    with open(rendu.fichier_path, "rb") as f:
                        st.download_button(
                            "📥 Télécharger mon rendu",
                            f.read(),
                            file_name=os.path.basename(rendu.fichier_path)
                        )
            
            with col2:
                # Statut et note
                if rendu.note is not None:
                    # Calculer le pourcentage
                    pourcentage = (rendu.note / devoir.points_max) * 100
                    
                    if pourcentage >= 80:
                        st.success(f"🎉 Excellente note !")
                    elif pourcentage >= 60:
                        st.info(f"👍 Bonne note !")
                    else:
                        st.warning(f"📈 À améliorer")
                    
                    st.metric("📊 Note obtenue", f"{rendu.note}/{devoir.points_max}")
                    st.metric("📈 Pourcentage", f"{pourcentage:.1f}%")
                    
                    if rendu.commentaire_prof:
                        st.write(f"**👨‍🏫 Commentaire du professeur:**")
                        st.info(rendu.commentaire_prof)
                    
                    if rendu.date_correction:
                        st.caption(f"Corrigé le {rendu.date_correction.strftime('%d/%m/%Y')}")
                else:
                    st.info("⏳ En attente de correction")
                
                # Statut de ponctualité
                if rendu.timestamp > devoir.date_limite:
                    st.error("⏰ Rendu en retard")
                else:
                    st.success("✅ Rendu à temps")

def show_student_devoir_history(devoirs_visibles, username):
    """Affiche l'historique complet des devoirs pour l'élève"""
    st.markdown("## 📊 Historique Complet")
    
    # Statistiques globales
    total_devoirs = len(devoirs_visibles)
    devoirs_rendus = len([d for d in devoirs_visibles if d.get_rendu_eleve(username)])
    devoirs_notes = len([d for d in devoirs_visibles if d.get_rendu_eleve(username) and d.get_rendu_eleve(username).note is not None])
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📚 Total devoirs", total_devoirs)
    with col2:
        st.metric("📤 Rendus", devoirs_rendus)
    with col3:
        st.metric("📊 Notés", devoirs_notes)
    with col4:
        taux_rendu = (devoirs_rendus / total_devoirs * 100) if total_devoirs > 0 else 0
        st.metric("📈 Taux de rendu", f"{taux_rendu:.1f}%")
    
    # Calcul de la moyenne si il y a des notes
    notes = []
    for devoir in devoirs_visibles:
        rendu = devoir.get_rendu_eleve(username)
        if rendu and rendu.note is not None:
            notes.append(rendu.note)
    
    if notes:
        moyenne = sum(notes) / len(notes)
        st.metric("🎯 Moyenne générale", f"{moyenne:.1f}/20")
    
    st.markdown("---")
    
    # Historique détaillé
    devoirs_visibles.sort(key=lambda x: x.date_publication, reverse=True)
    
    for devoir in devoirs_visibles:
        rendu = devoir.get_rendu_eleve(username)
        
        # Déterminer l'icône et la couleur selon le statut
        if rendu:
            if rendu.note is not None:
                icon = "🎯"
                color = "#28a745"
            else:
                icon = "⏳"
                color = "#17a2b8"
        elif devoir.date_limite < datetime.datetime.now():
            icon = "❌"
            color = "#dc3545"
        else:
            icon = "📋"
            color = "#ffc107"
        
        with st.expander(f"{icon} {devoir.titre} - {devoir.matiere.nom}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**📅 Publié le:** {devoir.date_publication.strftime('%d/%m/%Y')}")
                st.write(f"**⏰ Date limite:** {devoir.date_limite.strftime('%d/%m/%Y à %H:%M')}")
                st.write(f"**📈 Points max:** {devoir.points_max}")
            
            with col2:
                if rendu:
                    st.write(f"**📤 Rendu le:** {rendu.timestamp.strftime('%d/%m/%Y à %H:%M')}")
                    if rendu.note is not None:
                        st.write(f"**📊 Note:** {rendu.note}/{devoir.points_max}")
                    else:
                        st.write("**📊 Note:** En attente")
                else:
                    st.write("**📊 Statut:** Non rendu")