"""
Script d'initialisation de la base de données
==============================================

Ce script crée la base de données conges.db avec toutes les tables nécessaires
et peut optionnellement insérer des données de test.

Usage:
    python init_database.py              # Création des tables uniquement
    python init_database.py --with-data  # Création + données de test
"""

import sqlite3
import sys


def creer_tables(db_name="conges.db"):
    """
    Crée les tables nécessaires dans la base de données.
    Si les tables existent déjà, elles ne sont pas modifiées.
    """
    print(f"📁 Connexion à la base de données : {db_name}")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    print("📋 Création de la table 'employes'...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricule TEXT UNIQUE NOT NULL,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            service TEXT,
            solde_conges INTEGER NOT NULL
        )
    """)
    
    print("📋 Création de la table 'demandes_conge'...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS demandes_conge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employe_id INTEGER NOT NULL,
            date_debut TEXT NOT NULL,
            date_fin TEXT NOT NULL,
            type_conge TEXT NOT NULL,
            statut TEXT NOT NULL,
            commentaire TEXT,
            FOREIGN KEY (employe_id) REFERENCES employes(id)
        )
    """)
    
    # Index pour améliorer les performances des requêtes fréquentes
    print("🔍 Création des index...")
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_employes_matricule 
        ON employes(matricule)
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_demandes_statut 
        ON demandes_conge(statut)
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_demandes_employe 
        ON demandes_conge(employe_id)
    """)
    
    conn.commit()
    print("✅ Tables créées avec succès !")
    
    # Vérification
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' 
        ORDER BY name
    """)
    tables = cursor.fetchall()
    print(f"\n📊 Tables présentes dans la base : {', '.join([t[0] for t in tables])}")
    
    conn.close()
    return True


def inserer_donnees_test(db_name="conges.db"):
    """
    Insère des données de test dans la base de données.
    """
    print("\n🧪 Insertion des données de test...")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Vérifier si des données existent déjà
    cursor.execute("SELECT COUNT(*) FROM employes")
    nb_employes = cursor.fetchone()[0]
    
    if nb_employes > 0:
        reponse = input(f"\n⚠️  La base contient déjà {nb_employes} employé(s). Voulez-vous réinitialiser ? (o/n) : ")
        if reponse.lower() == 'o':
            print("🗑️  Suppression des données existantes...")
            cursor.execute("DELETE FROM demandes_conge")
            cursor.execute("DELETE FROM employes")
            conn.commit()
        else:
            print("❌ Insertion annulée.")
            conn.close()
            return False
    
    # Insertion des employés de test
    employes_test = [
        ("E001", "Alami", "Fatima", "Comptabilité", 22),
        ("E002", "Benjelloun", "Karim", "Informatique", 25),
        ("E003", "Cherif", "Amina", "Ressources Humaines", 20),
        ("E004", "Darif", "Mehdi", "Commercial", 15),
        ("E005", "El Amrani", "Salma", "Marketing", 22),
    ]
    
    print("👥 Insertion des employés...")
    for emp in employes_test:
        cursor.execute("""
            INSERT INTO employes (matricule, nom, prenom, service, solde_conges)
            VALUES (?, ?, ?, ?, ?)
        """, emp)
        print(f"   ✓ {emp[0]} - {emp[2]} {emp[1]} ({emp[3]}) - {emp[4]} jours")
    
    # Insertion de quelques demandes de test
    demandes_test = [
        (1, "2026-02-10", "2026-02-14", "Annuel", "En attente", "Vacances d'hiver"),
        (2, "2026-03-15", "2026-03-17", "Exceptionnel", "En attente", "Mariage"),
        (3, "2026-01-20", "2026-01-22", "Maladie", "En attente", "Grippe"),
        (1, "2026-01-05", "2026-01-07", "Annuel", "Accepté", ""),
        (4, "2026-04-01", "2026-04-03", "Annuel", "Refusé", "Période chargée"),
    ]
    
    print("\n📝 Insertion des demandes de congé...")
    for dem in demandes_test:
        cursor.execute("""
            INSERT INTO demandes_conge 
            (employe_id, date_debut, date_fin, type_conge, statut, commentaire)
            VALUES (?, ?, ?, ?, ?, ?)
        """, dem)
        print(f"   ✓ Demande {dem[3]} pour employé ID={dem[0]} ({dem[4]})")
    
    conn.commit()
    
    # Statistiques
    cursor.execute("SELECT COUNT(*) FROM employes")
    nb_emp = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM demandes_conge")
    nb_dem = cursor.fetchone()[0]
    
    print(f"\n✅ Données insérées : {nb_emp} employés, {nb_dem} demandes")
    
    conn.close()
    return True


def afficher_statistiques(db_name="conges.db"):
    """
    Affiche des statistiques sur la base de données.
    """
    print("\n" + "="*60)
    print("📊 STATISTIQUES DE LA BASE DE DONNÉES")
    print("="*60)
    
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Nombre d'employés par service
    cursor.execute("""
        SELECT service, COUNT(*) as nb, SUM(solde_conges) as total_jours
        FROM employes
        GROUP BY service
        ORDER BY nb DESC
    """)
    
    print("\n👥 Employés par service :")
    for row in cursor.fetchall():
        print(f"   • {row['service']}: {row['nb']} employé(s) - {row['total_jours']} jours disponibles")
    
    # Demandes par statut
    cursor.execute("""
        SELECT statut, COUNT(*) as nb
        FROM demandes_conge
        GROUP BY statut
        ORDER BY nb DESC
    """)
    
    print("\n📋 Demandes par statut :")
    for row in cursor.fetchall():
        print(f"   • {row['statut']}: {row['nb']} demande(s)")
    
    # Demandes par type
    cursor.execute("""
        SELECT type_conge, COUNT(*) as nb
        FROM demandes_conge
        GROUP BY type_conge
        ORDER BY nb DESC
    """)
    
    print("\n📅 Demandes par type :")
    for row in cursor.fetchall():
        print(f"   • {row['type_conge']}: {row['nb']} demande(s)")
    
    conn.close()
    print("="*60 + "\n")


def main():
    """Point d'entrée principal du script."""
    print("\n" + "="*60)
    print("🚀 INITIALISATION DE LA BASE DE DONNÉES")
    print("="*60 + "\n")
    
    # Créer les tables
    if not creer_tables():
        return
    
    # Vérifier si l'option --with-data est présente
    if "--with-data" in sys.argv or "-d" in sys.argv:
        if inserer_donnees_test():
            afficher_statistiques()
    else:
        print("\n💡 Pour insérer des données de test, utilisez :")
        print("   python init_database.py --with-data")
    
    print("\n✅ Initialisation terminée !")
    print(f"📁 Fichier créé : conges.db")
    print("\n🚀 Vous pouvez maintenant lancer l'application :")
    print("   python gestion_conges.py")


if __name__ == "__main__":
    main()