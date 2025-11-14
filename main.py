import streamlit as st
from user_manager import UserManager
from login_page import show_login_page
from main_app import show_main_app
import json
import os

def load_session():
    """Charge la session sauvegardée"""
    try:
        if os.path.exists("session_data.json"):
            with open("session_data.json", 'r', encoding='utf-8') as f:
                session_data = json.load(f)
                st.session_state.logged_in = session_data.get('logged_in', False)
                st.session_state.username = session_data.get('username', "")
                st.session_state.role = session_data.get('role', "")
                st.session_state.theme = session_data.get('theme', "dark")
                return True
    except Exception as e:
        print(f"Erreur lors du chargement de session: {e}")
    return False

def save_session():
    """Sauvegarde la session actuelle"""
    try:
        session_data = {
            'logged_in': st.session_state.get('logged_in', False),
            'username': st.session_state.get('username', ""),
            'role': st.session_state.get('role', ""),
            'theme': st.session_state.get('theme', "dark")
        }
        with open("session_data.json", 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Erreur lors de la sauvegarde de session: {e}")

def main():
    st.set_page_config(
        page_title="Agenda Étudiant",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialiser le gestionnaire d'utilisateurs
    if 'user_manager' not in st.session_state:
        st.session_state.user_manager = UserManager()
    
    # Charger la session sauvegardée si elle existe
    if 'session_loaded' not in st.session_state:
        load_session()
        st.session_state.session_loaded = True
    
    # 🌙🌞 --- MODE SOMBRE / CLAIR GLOBAL ---
    if "theme" not in st.session_state:
        st.session_state.theme = "dark"  # sombre par défaut

    # Vérifier si l'utilisateur est connecté
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = ""
    if 'role' not in st.session_state:
        st.session_state.role = ""

    # Sauvegarder la session à chaque changement
    save_session()

    # Page de login si non connecté
    if not st.session_state.logged_in:
        show_login_page()
        return
    else:
        show_main_app()

if __name__ == "__main__":
    main()