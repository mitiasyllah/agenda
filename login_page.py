import streamlit as st

def show_login_page():
    # 🌙🌞 --- COULEURS DU THÈME POUR LOGIN ---
    if st.session_state.theme == "dark":
        bg_color = "#0e1117"
        text_color = "#f5f6f7"
        card_bg = "#1a1d23"
        primary_color = "#3b82f6"
        border_color = "#555555"
    else:
        bg_color = "#ffffff"
        text_color = "#1a1a1a"
        card_bg = "#f8f9fa"
        primary_color = "#1e40af"
        border_color = "#cccccc"

    # 💅 --- STYLE COMPLET POUR LA PAGE LOGIN ---
    st.markdown(
        f"""
        <style>
        /* Style global pour la page login */
        .stApp {{
            background-color: {bg_color} !important;
            color: {text_color} !important;
            transition: all 0.4s ease;
        }}
        
        /* Style pour tous les éléments de texte */
        h1, h2, h3, h4, h5, h6, p, div, span, label {{
            color: {text_color} !important;
        }}
        
        /* Container de login */
        .login-container {{
            background-color: {card_bg};
            padding: 3rem;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin: 2rem auto;
            max-width: 500px;
            border: 1px solid {border_color};
        }}
        
        /* Titre du login */
        .login-title {{
            text-align: center;
            color: {text_color};
            margin-bottom: 1rem;
            font-size: 2.5rem;
            font-weight: 800;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, {primary_color}, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        
        /* Sous-titre */
        .login-subtitle {{
            text-align: center;
            color: {text_color};
            margin-bottom: 2rem;
            font-size: 1.1rem;
            font-weight: 400;
            opacity: 0.8;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        
        /* Champs de formulaire */
        .stTextInput>div>div>input {{
            background-color: {bg_color};
            color: {text_color};
            border: 1px solid {border_color};
            border-radius: 12px;
            padding: 12px 16px;
            font-size: 1rem;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        
        .stTextInput>div>div>input:focus {{
            border-color: {primary_color};
            box-shadow: 0 0 0 3px {primary_color}40;
            outline: none;
        }}
        
        /* Labels des champs */
        .stTextInput label {{
            font-weight: 600;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin-bottom: 8px;
        }}
        
        /* Bouton de connexion */
        .stButton>button {{
            background: linear-gradient(135deg, {primary_color}, #8b5cf6) !important;
            color: white !important;
            border-radius: 12px !important;
            border: none !important;
            padding: 14px 2rem !important;
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
            width: 100% !important;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif !important;
        }}
        
        .stButton>button:hover {{
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3) !important;
        }}
        
        /* Style spécifique pour le bouton theme */
        .theme-button {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: transparent !important;
            color: {text_color} !important;
            border: 1px solid {border_color} !important;
            border-radius: 50% !important;
            width: 50px !important;
            height: 50px !important;
            font-size: 1.5rem !important;
            z-index: 999;
        }}
        
        .theme-button:hover {{
            background: {primary_color}20 !important;
            border-color: {primary_color} !important;
        }}
        
        /* Messages */
        .stSuccess, .stError, .stWarning, .stInfo {{
            color: {text_color} !important;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            border-radius: 10px;
        }}
        
        /* Séparateur */
        .separator {{
            height: 1px;
            background: linear-gradient(90deg, transparent, {border_color}, transparent);
            margin: 2rem 0;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

    # 🎯 --- CONTENU PAGE LOGIN ---
    
    # Container pour le bouton theme en haut à droite
    with st.container():
        col1, col2, col3 = st.columns([8, 1, 1])
        with col3:
            # Utiliser un bouton Streamlit normal qui fonctionne
            current_theme = st.session_state.theme
            theme_symbol = "☾" if current_theme == "dark" else "☼"
            
            if st.button(theme_symbol, key="theme_toggle_login"):
                st.session_state.theme = "light" if current_theme == "dark" else "dark"
                st.rerun()

    # Container principal centré
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        
        # Titre principal
        st.markdown("<div class='login-title'>Bienvenue sur votre agenda</div>", unsafe_allow_html=True)
        
        # Sous-titre
        st.markdown("<div class='login-subtitle'>Connectez-vous pour accéder à votre espace</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='separator'></div>", unsafe_allow_html=True)
        
        # Section connexion
        st.markdown("<h3 style='text-align: center; margin-bottom: 2rem; font-family: \"Segoe UI\", Tahoma, Geneva, Verdana, sans-serif;'>Connexion Administrateur</h3>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Nom d'utilisateur", placeholder="Entrez votre nom d'utilisateur")
            password = st.text_input("Mot de passe", type="password", placeholder="Entrez votre mot de passe")
            
            # Bouton de connexion
            submit = st.form_submit_button("Se connecter")
            
            if submit:
                if username and password:
                    if st.session_state.user_manager.verify_user(username, password):
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.role = st.session_state.user_manager.users[username]["role"]
                        st.success(f"Connexion réussie ! Bienvenue {username}")
                        st.rerun()
                    else:
                        st.error("Nom d'utilisateur ou mot de passe incorrect")
                else:
                    st.error("Veuillez remplir tous les champs")
        
        st.markdown("<div class='separator'></div>", unsafe_allow_html=True)
        
        # Informations de compte
        st.markdown(
            """
            <div style='text-align: center; margin-top: 1rem;'>
                <p style='font-size: 0.9rem; opacity: 0.7; font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;'>
                    <strong>Compte de démonstration :</strong><br>
                    Admin : admin / admin123
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("</div>", unsafe_allow_html=True)