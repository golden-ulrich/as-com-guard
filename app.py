import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import database as db

# Configuration de la page
st.set_page_config(
    page_title="AS-Guard | Sécurité des Données AS COM",
    page_icon="🛡️",
    layout="wide"
)

# Initialisation de la base de données au démarrage
db.init_db()

# Fonctions de masquage (Data Masking)
def masquer_telephone(tel):
    return tel[:7] + " ** ** " + tel[-2:]

def masquer_carte(cb):
    return "**** **** **** " + cb[-4:]

# Barre latérale : Simulation de connexion par rôle
st.sidebar.title("🛡️ AS-Guard (AS COM)")
st.sidebar.markdown("Système de Prévention des Fuites d'Informations (DLP)")
st.sidebar.divider()

role = st.sidebar.radio(
    "Sélectionner le profil utilisateur :",
    ["🎧 Téléconseiller (Agent)", "🕵️ Superviseur / RSSI"]
)

if role == "🎧 Téléconseiller (Agent)":
    agent_actif = st.sidebar.selectbox(
        "Agent connecté :",
        ["Agent_01 (D. Amouzou)", "Agent_02 (M. Soglo)", "Agent_03 (K. Bawa)"]
    )
else:
    st.sidebar.info("Mode Audit & Supervision actif. Toutes les actions des agents sont tracées en temps réel.")

# ==========================================
# VUE 1 : TÉLÉCONSEILLER (AGENT)
# ==========================================
if role == "🎧 Téléconseiller (Agent)":
    st.title("🎧 Espace Téléconseiller - CRM Sécurisé")
    st.markdown(f"**Session active :** `{agent_actif}` | *Politique de confidentialité : Le démasquage des données critiques est journalisé.*")

    onglet1, onglet2, onglet3 = st.tabs([
        "📋 Fiches Clients (Données Masquées)",
        "🚨 Signaler un Incident",
        "🧠 Rappel des Bonnes Pratiques"
    ])

    # --- ONGLET 1 : CRM AVEC DATA MASKING ---
    with onglet1:
        st.subheader("Base Clients AS COM")
        st.info("Par mesure de sécurité, les numéros de téléphone complets et les cartes bancaires sont masqués par défaut.")

        clients = db.get_clients()

        for client in clients:
            c_id, nom, tel, cb, offre = client
            with st.container(border=True):
                col1, col2, col3, col4, col5 = st.columns([2, 2, 2.5, 2, 1.5])
                
                cle_etat = f"reveal_{c_id}"
                if cle_etat not in st.session_state:
                    st.session_state[cle_etat] = False

                col1.markdown(f"**{nom}**")
                col2.markdown(f"Offre : {offre}")

                if st.session_state[cle_etat]:
                    col3.warning(f"📞 {tel}")
                    col4.error(f"💳 {cb}")
                    if col5.button("Masquer", key=f"hide_{c_id}"):
                        st.session_state[cle_etat] = False
                        st.rerun()
                else:
                    col3.text(f"📞 {masquer_telephone(tel)}")
                    col4.text(f"💳 {masquer_carte(cb)}")
                    if col5.button("👁️ Démasquer", key=f"show_{c_id}"):
                        st.session_state[cle_etat] = True
                        db.log_action(agent_actif, "Démasquage données critiques (Tél + CB)", nom)
                        st.rerun()

    # --- ONGLET 2 : SIGNALEMENT D'INCIDENT ---
    with onglet2:
        st.subheader("🚨 Déclarer une anomalie ou tentative de fuite")
        st.write("Utilisez ce formulaire sécurisé pour remonter tout comportement suspect au service sécurité d'AS COM.")

        with st.form("form_incident", clear_on_submit=True):
            type_inc = st.selectbox(
                "Type d'incident observé :",
                [
                    "Tentative d'ingénierie sociale (appelant suspect)",
                    "Poste de travail laissé déverrouillé sans surveillance",
                    "Clé USB ou périphérique non autorisé branché",
                    "Demande inhabituelle d'export de fichier client",
                    "Autre anomalie de sécurité"
                ]
            )
            desc_inc = st.text_area("Description détaillée des faits (heure, poste concerné, contexte) :")
            soumettre = st.form_submit_button("Envoyer l'alerte au RSSI")

            if soumettre:
                if desc_inc.strip():
                    db.add_incident(type_inc, desc_inc)
                    st.success("✅ Votre signalement a été transmis de manière confidentielle au responsable sécurité.")
                else:
                    st.error("Veuillez décrire l'incident avant de valider.")

    # --- ONGLET 3 : SENSIBILISATION ---
    with onglet3:
        st.subheader("🧠 Charte de Sécurité des Téléconseillers AS COM")
        st.markdown("""
        * **Règle n°1 (Zéro Papier) :** Il est strictement interdit de noter des numéros de téléphone ou coordonnées bancaires sur papier libre.
        * **Règle n°2 (Verrouillage) :** Verrouillez systématiquement votre session (`Windows + L`) dès que vous quittez votre poste.
        * **Règle n°3 (Vérification d'identité) :** Ne divulguez jamais d'information sans avoir validé les questions de sécurité avec l'appelant.
        * **Règle n°4 (Périphériques) :** L'utilisation de téléphones personnels ou de clés USB sur le plateau d'appel est proscrite.
        """)

# ==========================================
# VUE 2 : SUPERVISEUR / RSSI
# ==========================================
else:
    st.title("🕵️ Centre de Contrôle & Audit (Superviseur / RSSI)")
    st.markdown("Supervision en temps réel et analyse statistique des risques sur le plateau d'AS COM.")

    logs = db.get_logs()
    incidents = db.get_incidents()

    # --- DÉTECTION D'ANOMALIES (EXFILTRATION) ---
    alerte_detectee = False
    agent_suspect = ""

    if len(logs) >= 3:
        maintenant = datetime.now()
        compteur_agents = {}
        for log in logs:
            _, agent, _, _, horodatage_str = log
            log_time = datetime.strptime(horodatage_str, "%Y-%m-%d %H:%M:%S")
            if maintenant - log_time <= timedelta(minutes=2):
                compteur_agents[agent] = compteur_agents.get(agent, 0) + 1
                if compteur_agents[agent] >= 3:
                    alerte_detectee = True
                    agent_suspect = agent

    if alerte_detectee:
        st.error(
            f"🚨 **ALERTE CRITIQUE DE FUITE POTENTIELLE (DLP) :** L'utilisateur **{agent_suspect}** a démasqué "
            f"3 fiches clients ou plus en moins de 2 minutes ! Tentative probable d'extraction de base de données."
        )

    # Indicateurs clés (KPI)
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Total des accès sensibles journalisés", len(logs))
    kpi2.metric("Incidents signalés par les équipes", len(incidents))
    kpi3.metric("Statut de sécurité du plateau", "⚠️ ALERTE" if alerte_detectee else "✅ NORMAL")

    st.divider()

    # ==========================================
    # SECTION GRAPHIQUES ANALYTIQUES
    # ==========================================
    st.subheader("📊 Analyse Visuelle des Risques & Comportements")
    graph_col1, graph_col2 = st.columns(2)

    with graph_col1:
        st.markdown("**Nombre de démasquages par téléconseiller**")
        if logs:
            df_logs = pd.DataFrame(logs, columns=["ID", "Agent", "Action", "Client Cible", "Date & Heure"])
            acces_par_agent = df_logs["Agent"].value_counts()
            st.bar_chart(acces_par_agent, color="#ff4b4b")
        else:
            st.info("Aucune donnée d'accès disponible pour générer le graphique.")

    with graph_col2:
        st.markdown("**Répartition des incidents signalés par typologie**")
        if incidents:
            df_inc = pd.DataFrame(incidents, columns=["ID", "Type", "Description", "Statut", "Date & Heure"])
            incidents_par_type = df_inc["Type"].value_counts()
            st.bar_chart(incidents_par_type, color="#ffa421")
        else:
            st.info("Aucun incident signalé pour générer le graphique.")

    # Graphique d'évolution temporelle sur toute la largeur
    if logs:
        st.markdown("**Fréquence chronologique des consultations sensibles (par minute)**")
        df_logs["Heure_Minute"] = pd.to_datetime(df_logs["Date & Heure"]).dt.strftime("%H:%M")
        evolution_temps = df_logs.groupby("Heure_Minute").size()
        st.area_chart(evolution_temps, color="#0068c9")

    st.divider()

    # ==========================================
    # TABLEAUX DÉTAILLÉS (LOGS & INCIDENTS)
    # ==========================================
    col_gauche, col_droite = st.columns(2)

    with col_gauche:
        st.subheader("📜 Journal d'Audit des Accès (Logs)")
        if logs:
            st.dataframe(
                df_logs[["ID", "Agent", "Action", "Client Cible", "Date & Heure"]],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Aucune consultation de donnée sensible enregistrée pour le moment.")

    with col_droite:
        st.subheader("🚨 Signalements d'Incidents Reçus")
        if incidents:
            st.dataframe(df_inc, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun incident signalé par les agents.")
