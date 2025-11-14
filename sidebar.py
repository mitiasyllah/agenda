import streamlit as st
import pandas as pd
import datetime
import os

def show_sidebar(agenda):
    with st.sidebar:
        st.header("Gestion")
        
        # Section administration (seulement pour les admins)
        if st.session_state.role == "admin":
            with st.expander("👨‍💼 Administration", expanded=False):
                st.subheader("Gestion des utilisateurs")
                with st.form("nouvel_utilisateur"):
                    new_username = st.text_input("Nom d'utilisateur")
                    new_password = st.text_input("Mot de passe", type="password")
                    new_role = st.selectbox("Rôle", ["Étudiant", "Professeur"])
                    if st.form_submit_button("Créer l'utilisateur"):
                        if new_username and new_password:
                            # Convertir le rôle pour le backend
                            role_backend = "user" if new_role == "Étudiant" else "professor"
                            if st.session_state.user_manager.add_user(new_username, new_password, role_backend):
                                st.success(f"Utilisateur {new_username} créé !")
                            else:
                                st.error("Nom d'utilisateur déjà existant")
                        else:
                            st.error("Veuillez remplir tous les champs")

        # Ajouter une matière
        with st.expander("📚 Nouvelle Matière", expanded=False):
            with st.form("nouvelle_matiere", clear_on_submit=True):
                nom_matiere = st.text_input("Nom de la matière *")
                professeur = st.text_input("Professeur *")
                salle = st.text_input("Salle *")
                couleur = st.color_picker("Couleur", "#3498db")

                submitted = st.form_submit_button("Ajouter la matière")
                if submitted:
                    if nom_matiere and professeur and salle:
                        agenda.ajouter_matiere(nom_matiere, professeur, salle, couleur)
                        st.success(f"Matière '{nom_matiere}' ajoutée !")
                        st.rerun()
                    else:
                        st.error("Veuillez remplir tous les champs obligatoires (*)")

        # Ajouter un événement
        with st.expander("📅 Nouveau Cours", expanded=False):
            if agenda.matieres:
                with st.form("nouveau_cours", clear_on_submit=True):
                    matiere_options = [f"{m.nom} - {m.professeur}" for m in agenda.matieres]
                    matiere_nom = st.selectbox("Matière *", matiere_options)
                    date_cours = st.date_input("Date *", value=datetime.datetime.now().date())

                    col1, col2 = st.columns(2)
                    with col1:
                        heure_debut = st.time_input("Heure de début *", value=datetime.time(9, 0))
                    with col2:
                        heure_fin = st.time_input("Heure de fin *", value=datetime.time(11, 0))

                    description = st.text_input("Description")

                    submitted = st.form_submit_button("Ajouter le cours")
                    if submitted:
                        if heure_debut < heure_fin:
                            matiere_idx = matiere_options.index(matiere_nom)
                            matiere = agenda.matieres[matiere_idx]
                            date_debut = datetime.datetime.combine(date_cours, heure_debut)
                            date_fin = datetime.datetime.combine(date_cours, heure_fin)
                            agenda.ajouter_evenement(matiere, date_debut, date_fin, description)
                            st.success("Cours ajouté avec succès !")
                            st.rerun()
                        else:
                            st.error("L'heure de fin doit être après l'heure de début")
            else:
                st.warning("Ajoutez d'abord des matières")

        # Section profil photo (seulement pour les étudiants)
        if st.session_state.role == "user":
            with st.expander("🖼️ Photo de Profil", expanded=False):
                st.subheader("Ma Photo de Profil")
                
                # Vérifier si une photo existe déjà
                profile_file = f"profile_{st.session_state.username}.jpg"
                has_profile_pic = os.path.exists(profile_file)
                
                if has_profile_pic:
                    st.image(profile_file, caption="Photo actuelle", width=150)
                    
                    # Bouton pour supprimer la photo
                    if st.button("🗑️ Supprimer la photo", use_container_width=True):
                        os.remove(profile_file)
                        st.success("Photo supprimée !")
                        st.rerun()
                
                uploaded_file = st.file_uploader("Choisir une nouvelle image", type=['jpg', 'jpeg', 'png'])
                
                if uploaded_file is not None:
                    # Aperçu de la nouvelle image
                    st.image(uploaded_file, caption="Nouvelle photo", width=150)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("✅ Mettre à jour", use_container_width=True):
                            # Sauvegarder l'image
                            with open(profile_file, "wb") as f:
                                f.write(uploaded_file.getbuffer())
                            st.success("Photo de profil mise à jour !")
                            st.rerun()
                    with col2:
                        if st.button("❌ Annuler", use_container_width=True):
                            st.rerun()

        st.markdown("---")
        st.header("Actions")

        if st.button("🔄 Actualiser", use_container_width=True):
            st.rerun()

        st.markdown("---")
        st.header("Données")

        if st.button("🗑️ Supprimer toutes les données", use_container_width=True):
            if st.checkbox("Confirmer la suppression"):
                agenda.matieres.clear()
                agenda.evenements.clear()
                st.session_state.presence_events.clear()
                st.session_state.clicked_events.clear()
                agenda.sauvegarder_donnees()
                st.success("Toutes les données ont été supprimées")
                st.rerun()

        if st.button("📊 Exporter en CSV", use_container_width=True):
            if agenda.evenements:
                df = pd.DataFrame([{
                    'Matière': e.matiere.nom,
                    'Professeur': e.matiere.professeur,
                    'Salle': e.matiere.salle,
                    'Date Début': e.date_debut.strftime('%Y-%m-%d %H:%M'),
                    'Date Fin': e.date_fin.strftime('%Y-%m-%d %H:%M'),
                    'Description': e.description,
                    'Présence': st.session_state.presence_events.get(id(e), "Non défini")
                } for e in agenda.evenements])
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Télécharger CSV",
                    data=csv,
                    file_name="agenda_evenements.csv",
                    mime="text/csv"
                )
            else:
                st.warning("Aucun événement à exporter")

        st.markdown("---")
        st.header("Compte")
        
        if st.button("🚪 Déconnexion", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.role = ""
            st.rerun()