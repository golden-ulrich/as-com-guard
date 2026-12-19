import sqlite3
from datetime import datetime, timedelta

DB_NAME = "as_com_security.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Table des clients (données sensibles d'AS COM)
    c.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            telephone TEXT NOT NULL,
            carte_bancaire TEXT NOT NULL,
            offre TEXT NOT NULL
        )
    ''')

    # Table des logs de sécurité (traçabilité et détection d'extraction)
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs_securite (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent TEXT NOT NULL,
            action TEXT NOT NULL,
            client_cible TEXT NOT NULL,
            horodatage TEXT NOT NULL
        )
    ''')

    # Table des signalements d'incidents
    c.execute('''
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type_incident TEXT NOT NULL,
            description TEXT NOT NULL,
            statut TEXT DEFAULT 'En cours d''analyse',
            horodatage TEXT NOT NULL
        )
    ''')

    # 1. Ajout de clients fictifs si la base est vide
    c.execute("SELECT COUNT(*) FROM clients")
    if c.fetchone()[0] == 0:
        clients_demo = [
            ("Koffi Mensah", "+228 90 12 34 56", "4532 8910 2345 6789", "Fibre Pro Entreprise"),
            ("Afiwa Kodjo", "+228 91 98 76 54", "5412 7500 1234 9876", "Mobile Gold Illimité"),
            ("Komlan Agbeko", "+228 92 45 67 89", "4916 3321 8876 5432", "Assurance Santé Plus"),
            ("Essi Lawani", "+228 93 11 22 33", "5200 8282 9090 1122", "Pack Crédit Habitat"),
            ("Yao Tetteh", "+228 90 77 88 99", "4024 0071 5544 3322", "Forfait International"),
            ("Akossiwa Dogbe", "+228 98 44 55 66", "4556 1290 7788 9900", "Compte Épargne Sécurisé")
        ]
        c.executemany(
            "INSERT INTO clients (nom, telephone, carte_bancaire, offre) VALUES (?, ?, ?, ?)",
            clients_demo
        )

    # 2. Pré-remplissage réaliste des logs d'audit (espacés pour ne pas déclencher l'alerte au démarrage)
    c.execute("SELECT COUNT(*) FROM logs_securite")
    if c.fetchone()[0] == 0:
        maintenant = datetime.now()
        logs_demo = [
            ("Agent_01 (D. Amouzou)", "Démasquage données critiques (Tél + CB)", "Koffi Mensah", (maintenant - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Agent_02 (M. Soglo)", "Démasquage données critiques (Tél + CB)", "Afiwa Kodjo", (maintenant - timedelta(minutes=38)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Agent_01 (D. Amouzou)", "Démasquage données critiques (Tél + CB)", "Komlan Agbeko", (maintenant - timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Agent_03 (K. Bawa)", "Démasquage données critiques (Tél + CB)", "Essi Lawani", (maintenant - timedelta(minutes=25)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Agent_02 (M. Soglo)", "Démasquage données critiques (Tél + CB)", "Yao Tetteh", (maintenant - timedelta(minutes=18)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Agent_02 (M. Soglo)", "Démasquage données critiques (Tél + CB)", "Akossiwa Dogbe", (maintenant - timedelta(minutes=12)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Agent_01 (D. Amouzou)", "Démasquage données critiques (Tél + CB)", "Afiwa Kodjo", (maintenant - timedelta(minutes=6)).strftime("%Y-%m-%d %H:%M:%S"))
        ]
        c.executemany(
            "INSERT INTO logs_securite (agent, action, client_cible, horodatage) VALUES (?, ?, ?, ?)",
            logs_demo
        )

    # 3. Pré-remplissage réaliste des incidents signalés
    c.execute("SELECT COUNT(*) FROM incidents")
    if c.fetchone()[0] == 0:
        maintenant = datetime.now()
        incidents_demo = [
            ("Tentative d'ingénierie sociale (appelant suspect)", "Un individu se faisant passer pour un technicien réseau a demandé les identifiants CRM d'un agent.", "Traité", (maintenant - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Poste de travail laissé déverrouillé sans surveillance", "Poste B-14 laissé ouvert avec une fiche client affichée pendant la pause déjeuner.", "Résolu", (maintenant - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Tentative d'ingénierie sociale (appelant suspect)", "Appelant insistant pour obtenir la liste des abonnés Fibre Pro sans fournir son code secret.", "En cours d'analyse", (maintenant - timedelta(minutes=50)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Clé USB ou périphérique non autorisé branché", "Détection d'un support de stockage personnel sur le poste A-08 du plateau appels sortants.", "En cours d'analyse", (maintenant - timedelta(minutes=20)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Demande inhabituelle d'export de fichier client", "Tentative d'extraction au format CSV de 500 contacts par un compte prestataire.", "Bloqué", (maintenant - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S"))
        ]
        c.executemany(
            "INSERT INTO incidents (type_incident, description, statut, horodatage) VALUES (?, ?, ?, ?)",
            incidents_demo
        )

    conn.commit()
    conn.close()

def get_clients():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM clients")
    rows = c.fetchall()
    conn.close()
    return rows

def log_action(agent, action, client_cible):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO logs_securite (agent, action, client_cible, horodatage) VALUES (?, ?, ?, ?)",
        (agent, action, client_cible, now)
    )
    conn.commit()
    conn.close()

def get_logs():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, agent, action, client_cible, horodatage FROM logs_securite ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def add_incident(type_incident, description):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO incidents (type_incident, description, horodatage) VALUES (?, ?, ?)",
        (type_incident, description, now)
    )
    conn.commit()
    conn.close()

def get_incidents():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, type_incident, description, statut, horodatage FROM incidents ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows
