import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import database as db


# ============================================================
# CONFIGURATION GÉNÉRALE
# ============================================================

st.set_page_config(
    page_title="AS-Guard | Sécurité des données",
    page_icon="",
    layout="wide",
)

# Chargement de Font Awesome
st.markdown(
    """
    <link
        rel="stylesheet"
        href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css"
    >
    """,
    unsafe_allow_html=True,
)


def fa_icon(nom_icone, couleur="inherit", taille="1em"):
    """Retourne une icône Font Awesome au format HTML."""
    return (
        f'<i class="fa-solid {nom_icone}" '
        f'style="color:{couleur};font-size:{taille};margin-right:8px;"></i>'
    )


# Initialisation de la base de données
db.init_db()


# ============================================================
# FONCTIONS UTILITAIRES
# ============================================================

def masquer_telephone(telephone):
    """Masque une partie du numéro de téléphone."""
    telephone = str(telephone or "")
    if len(telephone) <= 4:
        return "*" * len(telephone)
    return telephone[:3] + "*" * max(0, len(telephone) - 5) + telephone[-2:]


def masquer_carte(numero_carte):
    """Ne laisse apparaître que les quatre derniers chiffres."""
    numero_carte = str(numero_carte or "")
    if not numero_carte:
        return "Donnée indisponible"
    return "**** **** **** " + numero_carte[-4:]


def convertir_horodatage(valeur):
    """Convertit un horodatage texte en datetime, si possible."""
    try:
        return datetime.strptime(str(valeur), "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return None


def preparer_logs(logs):
    """Transforme les journaux d'audit en DataFrame."""
    colonnes = ["ID", "Agent", "Action", "Client Cible", "Date & Heure"]
    return pd.DataFrame(logs, columns=colonnes) if logs else pd.DataFrame(columns=colonnes)


def preparer_incidents(incidents):
    """Transforme les signalements en DataFrame."""
    colonnes = ["ID", "Type", "Description", "Statut", "Date & Heure"]
    return (
        pd.DataFrame(incidents, columns=colonnes)
        if incidents
        else pd.DataFrame(columns=colonnes)
    )


# ============================================================
# BARRE LATÉRALE : CONNEXION PAR PROFIL
# ============================================================

st.sidebar.markdown(
    f"<h2>{fa_icon('fa-shield-halved', '#0068c9')} AS-Guard</h2>",
    unsafe_allow_html=True,
)
st.sidebar.caption("AS COM • Prévention des fuites d'informations (DLP)")
st.sidebar.divider()

role = st.sidebar.radio(
    "Profil utilisateur :",
    ["Téléconseiller (Agent)", "Superviseur / RSSI"],
)

agent_actif = None

if role == "Téléconseiller (Agent)":
    agent_actif = st.sidebar.selectbox(
        "Session active :",
        [
            "Agent_01 (D. Amouzou)",
            "Agent_02 (M. Soglo)",
            "Agent_03 (K. Bawa)",
        ],
    )
    st.sidebar.markdown(
        f"<small>{fa_icon('fa-lock', '#28a745')} "
        "Chiffrement et masquage actifs</small>",
        unsafe_allow_html=True,
    )
else:
    st.sidebar.markdown(
        f"""
        <div style="
            padding:10px;
            background-color:#f0f2f6;
            border-radius:6px;
            color:#1f2937;
        ">
            {fa_icon('fa-user-secret', '#d97706')}
            <b>Mode Audit Actif</b><br>
            <small>Les consultations sont enregistrées dans le journal d'audit.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# VUE 1 : ESPACE TÉLÉCONSEILLER
# ============================================================

if role == "Téléconseiller (Agent)":

    st.markdown(
        f"<h1>{fa_icon('fa-headset', '#0068c9')} "
        "Espace Téléconseiller - CRM sécurisé</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"{fa_icon('fa-id-badge', '#6b7280')} "
        f"**Agent connecté :** `{agent_actif}` &nbsp;|&nbsp; "
        # f"{fa_icon('fa-eye-slash', '#d97706')} "
        "*Tout démasquage est enregistré dans le journal d'audit.*",
        unsafe_allow_html=True,
    )

    onglet_clients, onglet_incidents, onglet_charte = st.tabs(
        [
            "Fiches clients (données masquées)",
            "Signaler un incident",
            "Charte et bonnes pratiques",
        ]
    )

    # --------------------------------------------------------
    # ONGLET 1 : FICHES CLIENTS ET MASQUAGE DES DONNÉES
    # --------------------------------------------------------

    with onglet_clients:
        st.markdown(
            f"<h3>{fa_icon('fa-address-book', '#0068c9')} "
            "Base clients AS COM</h3>",
            unsafe_allow_html=True,
        )
        st.info(
            "Conformément à la politique de sécurité, les numéros de "
            "téléphone et les cartes bancaires sont masqués par défaut."
        )

        clients = db.get_clients()

        if not clients:
            st.info("Aucune fiche client disponible.")
        else:
            for client in clients:
                c_id, nom, telephone, carte, offre = client

                with st.container(border=True):
                    col_nom, col_offre, col_tel, col_carte, col_action = st.columns(
                        [2.2, 2, 2.3, 2.3, 1.4]
                    )

                    cle_etat = f"reveal_{c_id}"
                    if cle_etat not in st.session_state:
                        st.session_state[cle_etat] = False

                    col_nom.markdown(
                        f"{fa_icon('fa-user', '#374151')} **{nom}**",
                        unsafe_allow_html=True,
                    )
                    col_offre.markdown(
                        f"{fa_icon('fa-tag', '#6b7280')} {offre}",
                        unsafe_allow_html=True,
                    )

                    if st.session_state[cle_etat]:
                        col_tel.markdown(
                            f"<span style='color:#b45309;font-weight:bold;'>"
                            f"{fa_icon('fa-phone', '#d97706')}{telephone}</span>",
                            unsafe_allow_html=True,
                        )
                        col_carte.markdown(
                            f"<span style='color:#b91c1c;font-weight:bold;'>"
                            f"{fa_icon('fa-credit-card', '#dc2626')}{carte}</span>",
                            unsafe_allow_html=True,
                        )

                        if col_action.button(
                            "Masquer",
                            key=f"hide_{c_id}",
                            use_container_width=True,
                        ):
                            st.session_state[cle_etat] = False
                            st.rerun()

                    else:
                        col_tel.markdown(
                            f"<span style='color:#4b5563;'>"
                            f"{fa_icon('fa-phone-slash', '#9ca3af')}"
                            f"{masquer_telephone(telephone)}</span>",
                            unsafe_allow_html=True,
                        )
                        col_carte.markdown(
                            f"<span style='color:#4b5563;'>"
                            f"{fa_icon('fa-lock', '#9ca3af')}"
                            f"{masquer_carte(carte)}</span>",
                            unsafe_allow_html=True,
                        )

                        if col_action.button(
                            "Démasquer",
                            key=f"show_{c_id}",
                            type="primary",
                            use_container_width=True,
                        ):
                            st.session_state[cle_etat] = True
                            db.log_action(
                                agent_actif,
                                "Démasquage données critiques (Téléphone + CB)",
                                nom,
                            )
                            st.rerun()

    # --------------------------------------------------------
    # ONGLET 2 : SIGNALEMENT D'INCIDENT
    # --------------------------------------------------------

    with onglet_incidents:
        st.markdown(
            f"<h3>{fa_icon('fa-triangle-exclamation', '#dc2626')} "
            "Déclarer une anomalie ou une tentative de fuite</h3>",
            unsafe_allow_html=True,
        )
        st.write(
            "Signalez immédiatement tout comportement suspect au "
            "responsable de la sécurité."
        )

        with st.form("form_incident", clear_on_submit=True):
            type_incident = st.selectbox(
                "Typologie de l'incident observé :",
                [
                    "Tentative d'ingénierie sociale (appelant suspect)",
                    "Poste de travail laissé déverrouillé sans surveillance",
                    "Clé USB ou périphérique non autorisé branché",
                    "Demande inhabituelle d'export de fichier client",
                    "Autre anomalie de sécurité",
                ],
            )

            description_incident = st.text_area(
                "Description détaillée des faits "
                "(heure, poste concerné, contexte) :"
            )

            soumettre = st.form_submit_button(
                "Transmettre l'alerte au RSSI",
                type="primary",
            )

            if soumettre:
                if description_incident.strip():
                    db.add_incident(
                        type_incident,
                        description_incident.strip(),
                    )
                    st.success(
                        "Votre signalement a été transmis au responsable sécurité."
                    )
                else:
                    st.error("Veuillez décrire l'incident avant de valider.")

    # --------------------------------------------------------
    # ONGLET 3 : CHARTE DE SÉCURITÉ
    # --------------------------------------------------------

    with onglet_charte:
        st.markdown(
            f"<h3>{fa_icon('fa-book-shield', '#0068c9')} "
            "Charte de sécurité des téléconseillers AS COM</h3>",
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            * {fa_icon('fa-ban', '#dc2626')}
              **Règle n°1 – Zéro papier :**
              il est strictement interdit de noter des numéros ou
              coordonnées bancaires sur du papier libre.

            * {fa_icon('fa-desktop', '#0068c9')}
              **Règle n°2 – Verrouillage :**
              verrouillez systématiquement votre session
              (`Windows + L`) dès que vous quittez votre poste.

            * {fa_icon('fa-user-check', '#16a34a')}
              **Règle n°3 – Authentification :**
              ne divulguez aucune information sans avoir validé
              les questions de sécurité avec l'appelant.

            * {fa_icon('fa-usb', '#d97706')}
              **Règle n°4 – Périphériques :**
              l'utilisation de téléphones personnels ou de clés USB
              sur le plateau est proscrite.
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# VUE 2 : ESPACE SUPERVISEUR / RSSI
# ============================================================

else:

    st.markdown(
        f"<h1>{fa_icon('fa-shield-virus', '#dc2626')} "
        "Centre de contrôle et audit (Superviseur / RSSI)</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "Supervision et analyse des risques sur le plateau d'AS COM."
    )

    logs = db.get_logs()
    incidents = db.get_incidents()

    df_logs = preparer_logs(logs)
    df_incidents = preparer_incidents(incidents)

    # --------------------------------------------------------
    # DÉTECTION DES CONSULTATIONS ANORMALES
    # --------------------------------------------------------

    alerte_detectee = False
    agent_suspect = ""
    maintenant = datetime.now()
    compteur_agents = {}

    if not df_logs.empty:
        for _, ligne in df_logs.iterrows():
            date_log = convertir_horodatage(ligne["Date & Heure"])

            if date_log is None:
                continue

            if timedelta(0) <= maintenant - date_log <= timedelta(minutes=2):
                agent = ligne["Agent"]
                compteur_agents[agent] = compteur_agents.get(agent, 0) + 1

                if compteur_agents[agent] >= 3:
                    alerte_detectee = True
                    agent_suspect = agent
                    break

    if alerte_detectee:
        st.markdown(
            f"""
            <div style="
                padding:15px;
                background-color:#fee2e2;
                border-left:6px solid #dc2626;
                border-radius:6px;
                color:#7f1d1d;
                margin-bottom:20px;
            ">
                {fa_icon('fa-radiation', '#dc2626', '1.3em')}
                <b>ALERTE CRITIQUE DE FUITE POTENTIELLE (DLP) :</b>
                L'utilisateur <b>{agent_suspect}</b> a démasqué au moins
                trois fiches clients en moins de deux minutes.
                Une vérification est nécessaire.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --------------------------------------------------------
    # INDICATEURS CLÉS
    # --------------------------------------------------------

    kpi1, kpi2, kpi3 = st.columns(3)

    kpi1.metric(
        "Accès sensibles journalisés",
        len(df_logs),
    )
    kpi2.metric(
        "Incidents signalés",
        len(df_incidents),
    )
    kpi3.metric(
        "Statut de sécurité",
        "ALERTE CRITIQUE" if alerte_detectee else "NORMAL",
    )

    st.divider()

    # --------------------------------------------------------
    # GRAPHIQUES ANALYTIQUES
    # --------------------------------------------------------

    st.markdown(
        f"<h3>{fa_icon('fa-chart-column', '#0068c9')} "
        "Analyse visuelle des risques et comportements</h3>",
        unsafe_allow_html=True,
    )

    graph_col1, graph_col2 = st.columns(2)

    with graph_col1:
        st.markdown(
            f"{fa_icon('fa-user-clock', '#dc2626')} "
            "**Nombre de démasquages par téléconseiller**",
            unsafe_allow_html=True,
        )

        if not df_logs.empty:
            acces_par_agent = df_logs["Agent"].value_counts()
            st.bar_chart(acces_par_agent, color="#dc2626")
        else:
            st.info("Aucune donnée d'accès disponible.")

    with graph_col2:
        st.markdown(
            f"{fa_icon('fa-chart-pie', '#d97706')} "
            "**Répartition des incidents par typologie**",
            unsafe_allow_html=True,
        )

        if not df_incidents.empty:
            incidents_par_type = df_incidents["Type"].value_counts()
            st.bar_chart(incidents_par_type, color="#d97706")
        else:
            st.info("Aucun incident signalé.")

    if not df_logs.empty:
        st.markdown(
            f"{fa_icon('fa-wave-square', '#0068c9')} "
            "**Fréquence chronologique des consultations sensibles**",
            unsafe_allow_html=True,
        )

        df_logs["Heure_Minute"] = pd.to_datetime(
            df_logs["Date & Heure"],
            errors="coerce",
        ).dt.strftime("%H:%M")

        evolution_temps = (
            df_logs.dropna(subset=["Heure_Minute"])
            .groupby("Heure_Minute")
            .size()
            .sort_index()
        )

        if not evolution_temps.empty:
            st.area_chart(evolution_temps, color="#0068c9")

    st.divider()

    # --------------------------------------------------------
    # TABLEAUX DÉTAILLÉS : JOURNAUX ET INCIDENTS
    # --------------------------------------------------------

    col_gauche, col_droite = st.columns(2)

    with col_gauche:
        st.markdown(
            f"{fa_icon('fa-list-check', '#374151')} "
            "**Journal d'audit des accès**",
            unsafe_allow_html=True,
        )

        if not df_logs.empty:
            st.dataframe(
                df_logs[
                    ["ID", "Agent", "Action", "Client Cible", "Date & Heure"]
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Aucune consultation enregistrée.")

    with col_droite:
        st.markdown(
            f"{fa_icon('fa-bell', '#dc2626')} "
            "**Signalements d'incidents reçus**",
            unsafe_allow_html=True,
        )

        if not df_incidents.empty:
            st.dataframe(
                df_incidents,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Aucun incident signalé.")
