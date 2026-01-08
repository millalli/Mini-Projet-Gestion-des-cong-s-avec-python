"""
Système de Gestion des Congés
Miniprojet N°2 - POO et SQLite

Ce système permet de gérer les demandes de congés d'une petite entreprise
en utilisant la programmation orientée objet et une base de données SQLite.
"""

import sqlite3
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
from typing import List, Optional, Dict


# ============================================================================
# COUCHE MODÈLE - Classes Métier
# ============================================================================

class Employe:
    """
    Classe représentant un employé de l'entreprise.
    Encapsulation : attributs privés avec getters/setters pour protéger l'intégrité.
    """
    
    def __init__(self, matricule: str, nom: str, prenom: str, 
                 service: str, solde_conges: int, id_db: Optional[int] = None):
        self.__id = id_db
        self.__matricule = matricule
        self.__nom = nom
        self.__prenom = prenom
        self.__service = service
        self.__solde_conges = solde_conges
    
    # Getters
    @property
    def id(self) -> Optional[int]:
        return self.__id
    
    @property
    def matricule(self) -> str:
        return self.__matricule
    
    @property
    def nom(self) -> str:
        return self.__nom
    
    @property
    def prenom(self) -> str:
        return self.__prenom
    
    @property
    def service(self) -> str:
        return self.__service
    
    @property
    def solde_conges(self) -> int:
        return self.__solde_conges
    
    # Setters avec validation
    @solde_conges.setter
    def solde_conges(self, valeur: int):
        """Protège contre les soldes négatifs"""
        if valeur < 0:
            raise ValueError("Le solde de congés ne peut pas être négatif")
        self.__solde_conges = valeur
    
    def deduire_conges(self, nb_jours: int) -> bool:
        """
        Déduit des jours du solde si possible.
        Retourne True si réussi, False sinon.
        """
        if nb_jours > self.__solde_conges:
            return False
        self.__solde_conges -= nb_jours
        return True
    
    def ajouter_conges(self, nb_jours: int):
        """Ajoute des jours au solde (restauration en cas de refus)"""
        self.__solde_conges += nb_jours
    
    def __str__(self):
        return f"{self.__matricule} - {self.__prenom} {self.__nom} ({self.__service}) - Solde: {self.__solde_conges} jours"


class DemandeConge(ABC):
    """
    Classe abstraite de base pour les demandes de congé.
    Illustre l'abstraction et pose les bases pour l'héritage.
    """
    
    def __init__(self, employe_id: int, date_debut: str, date_fin: str, 
                 commentaire: str = "", id_db: Optional[int] = None):
        self._id = id_db
        self._employe_id = employe_id
        self._date_debut = date_debut
        self._date_fin = date_fin
        self._statut = "En attente"
        self._commentaire = commentaire
        
        # Validation des dates
        self._valider_dates()
    
    def _valider_dates(self):
        """Vérifie que la date de fin est postérieure à la date de début"""
        debut = datetime.strptime(self._date_debut, "%Y-%m-%d")
        fin = datetime.strptime(self._date_fin, "%Y-%m-%d")
        
        if fin < debut:
            raise ValueError("La date de fin doit être postérieure à la date de début")
    
    @abstractmethod
    def get_type_conge(self) -> str:
        """Méthode abstraite : chaque sous-classe définit son type"""
        pass
    
    @abstractmethod
    def calculer_nombre_jours(self) -> int:
        """
        Méthode polymorphe : calcul du nombre de jours.
        Peut varier selon le type de congé (jours ouvrés, calendaires, etc.)
        """
        pass
    
    # Getters
    @property
    def id(self) -> Optional[int]:
        return self._id
    
    @property
    def employe_id(self) -> int:
        return self._employe_id
    
    @property
    def date_debut(self) -> str:
        return self._date_debut
    
    @property
    def date_fin(self) -> str:
        return self._date_fin
    
    @property
    def statut(self) -> str:
        return self._statut
    
    @property
    def commentaire(self) -> str:
        return self._commentaire
    
    def accepter(self):
        """Change le statut à 'Accepté'"""
        self._statut = "Accepté"
    
    def refuser(self):
        """Change le statut à 'Refusé'"""
        self._statut = "Refusé"
    
    def __str__(self):
        nb_jours = self.calculer_nombre_jours()
        return (f"{self.get_type_conge()} - Du {self._date_debut} au {self._date_fin} "
                f"({nb_jours} jours) - Statut: {self._statut}")


class CongeAnnuel(DemandeConge):
    """
    Congé annuel (vacances) - Héritage de DemandeConge.
    Polymorphisme : implémente les méthodes abstraites.
    """
    
    def get_type_conge(self) -> str:
        return "Annuel"
    
    def calculer_nombre_jours(self) -> int:
        """Calcule les jours ouvrés (du lundi au vendredi)"""
        debut = datetime.strptime(self._date_debut, "%Y-%m-%d")
        fin = datetime.strptime(self._date_fin, "%Y-%m-%d")
        
        jours = 0
        current = debut
        while current <= fin:
            # 0 = lundi, 6 = dimanche
            if current.weekday() < 5:  # Lundi à vendredi
                jours += 1
            current += timedelta(days=1)
        
        return jours


class CongeExceptionnel(DemandeConge):
    """
    Congé exceptionnel (mariage, décès, etc.)
    Polymorphisme : comportement différent pour le calcul
    """
    
    def get_type_conge(self) -> str:
        return "Exceptionnel"
    
    def calculer_nombre_jours(self) -> int:
        """
        Pour les congés exceptionnels, on compte tous les jours calendaires
        (y compris week-ends si la période les couvre)
        """
        debut = datetime.strptime(self._date_debut, "%Y-%m-%d")
        fin = datetime.strptime(self._date_fin, "%Y-%m-%d")
        return (fin - debut).days + 1


class CongeMaladie(DemandeConge):
    """
    Congé maladie
    Polymorphisme : peut avoir des règles spécifiques
    """
    
    def get_type_conge(self) -> str:
        return "Maladie"
    
    def calculer_nombre_jours(self) -> int:
        """Compte tous les jours calendaires"""
        debut = datetime.strptime(self._date_debut, "%Y-%m-%d")
        fin = datetime.strptime(self._date_fin, "%Y-%m-%d")
        return (fin - debut).days + 1


# ============================================================================
# COUCHE DAO - Accès aux Données
# ============================================================================

class DatabaseManager:
    """
    Gestionnaire de base de données.
    Sépare la logique d'accès aux données de la logique métier.
    """
    
    def __init__(self, db_name: str = "conges.db"):
        self.db_name = db_name
        self.conn = None
    
    def connect(self):
        """Établit la connexion à la base de données"""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row
    
    def close(self):
        """Ferme la connexion"""
        if self.conn:
            self.conn.close()
    
    def init_database(self):
        """Initialise la base de données avec les tables nécessaires"""
        cursor = self.conn.cursor()
        
        # Table employes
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
        
        # Table demandes_conge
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
        
        self.conn.commit()
        print("✓ Base de données initialisée avec succès")


class EmployeDAO:
    """
    Data Access Object pour la table employes.
    Responsabilité unique : gérer la persistance des employés.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def creer_employe(self, employe: Employe) -> int:
        """Insère un employé en base et retourne son ID"""
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                INSERT INTO employes (matricule, nom, prenom, service, solde_conges)
                VALUES (?, ?, ?, ?, ?)
            """, (employe.matricule, employe.nom, employe.prenom, 
                  employe.service, employe.solde_conges))
            self.db.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            raise ValueError(f"Un employé avec le matricule {employe.matricule} existe déjà")
    
    def trouver_par_id(self, employe_id: int) -> Optional[Employe]:
        """Recherche un employé par son ID"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM employes WHERE id = ?", (employe_id,))
        row = cursor.fetchone()
        
        if row:
            return Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_db=row["id"]
            )
        return None
    
    def trouver_par_matricule(self, matricule: str) -> Optional[Employe]:
        """Recherche un employé par son matricule"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM employes WHERE matricule = ?", (matricule,))
        row = cursor.fetchone()
        
        if row:
            return Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_db=row["id"]
            )
        return None
    
    def lister_tous(self) -> List[Employe]:
        """Retourne la liste de tous les employés"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM employes ORDER BY nom, prenom")
        
        employes = []
        for row in cursor.fetchall():
            employes.append(Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_db=row["id"]
            ))
        return employes
    
    def mettre_a_jour_solde(self, employe_id: int, nouveau_solde: int):
        """Met à jour le solde de congés d'un employé"""
        cursor = self.db.conn.cursor()
        cursor.execute("""
            UPDATE employes SET solde_conges = ? WHERE id = ?
        """, (nouveau_solde, employe_id))
        self.db.conn.commit()


class DemandeCongeDAO:
    """
    Data Access Object pour la table demandes_conge.
    Responsabilité unique : gérer la persistance des demandes.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def creer_demande(self, demande: DemandeConge) -> int:
        """Insère une demande en base et retourne son ID"""
        cursor = self.db.conn.cursor()
        cursor.execute("""
            INSERT INTO demandes_conge 
            (employe_id, date_debut, date_fin, type_conge, statut, commentaire)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (demande.employe_id, demande.date_debut, demande.date_fin,
              demande.get_type_conge(), demande.statut, demande.commentaire))
        self.db.conn.commit()
        return cursor.lastrowid
    
    def mettre_a_jour_statut(self, demande_id: int, nouveau_statut: str):
        """Met à jour le statut d'une demande"""
        cursor = self.db.conn.cursor()
        cursor.execute("""
            UPDATE demandes_conge SET statut = ? WHERE id = ?
        """, (nouveau_statut, demande_id))
        self.db.conn.commit()
    
    def lister_par_employe(self, employe_id: int) -> List[Dict]:
        """Liste toutes les demandes d'un employé"""
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT * FROM demandes_conge 
            WHERE employe_id = ? 
            ORDER BY date_debut DESC
        """, (employe_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def lister_par_statut(self, statut: str) -> List[Dict]:
        """Liste toutes les demandes ayant un certain statut"""
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT d.*, e.matricule, e.nom, e.prenom 
            FROM demandes_conge d
            JOIN employes e ON d.employe_id = e.id
            WHERE d.statut = ?
            ORDER BY d.date_debut
        """, (statut,))
        return [dict(row) for row in cursor.fetchall()]
    
    def trouver_par_id(self, demande_id: int) -> Optional[Dict]:
        """Recherche une demande par son ID"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM demandes_conge WHERE id = ?", (demande_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


# ============================================================================
# COUCHE SERVICE - Logique Métier
# ============================================================================

class GestionConges:
    """
    Classe centrale de gestion des congés.
    Coordonne les opérations entre les objets métier et la couche DAO.
    Responsabilité : orchestrer la logique métier et les règles de gestion.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.employe_dao = EmployeDAO(db_manager)
        self.demande_dao = DemandeCongeDAO(db_manager)
    
    def ajouter_employe(self, matricule: str, nom: str, prenom: str, 
                       service: str, solde_initial: int = 22) -> Employe:
        """
        Crée et enregistre un nouvel employé.
        Cette méthode ne devrait PAS être dans la classe Employe car elle 
        concerne la gestion globale et la persistance.
        """
        employe = Employe(matricule, nom, prenom, service, solde_initial)
        employe_id = self.employe_dao.creer_employe(employe)
        
        # Recharger depuis la base pour avoir l'ID
        return self.employe_dao.trouver_par_id(employe_id)
    
    def creer_demande_conge(self, employe_id: int, date_debut: str, 
                           date_fin: str, type_conge: str, 
                           commentaire: str = "") -> DemandeConge:
        """
        Crée une demande de congé selon le type spécifié.
        Illustre le polymorphisme : on crée l'instance appropriée.
        """
        # Vérifier que l'employé existe
        employe = self.employe_dao.trouver_par_id(employe_id)
        if not employe:
            raise ValueError(f"Employé avec l'ID {employe_id} introuvable")
        
        # Factory pattern : créer la bonne instance selon le type
        if type_conge.lower() == "annuel":
            demande = CongeAnnuel(employe_id, date_debut, date_fin, commentaire)
        elif type_conge.lower() == "exceptionnel":
            demande = CongeExceptionnel(employe_id, date_debut, date_fin, commentaire)
        elif type_conge.lower() == "maladie":
            demande = CongeMaladie(employe_id, date_debut, date_fin, commentaire)
        else:
            raise ValueError(f"Type de congé invalide : {type_conge}")
        
        # Vérifier le solde disponible
        nb_jours = demande.calculer_nombre_jours()
        if nb_jours > employe.solde_conges:
            raise ValueError(
                f"Solde insuffisant : {nb_jours} jours demandés, "
                f"{employe.solde_conges} jours disponibles"
            )
        
        # Enregistrer en base
        demande_id = self.demande_dao.creer_demande(demande)
        print(f"✓ Demande créée (ID: {demande_id}) - {nb_jours} jours")
        
        return demande
    
    def traiter_demande(self, demande_id: int, accepter: bool, 
                       responsable: str = "RH"):
        """
        Valide ou refuse une demande de congé.
        Met à jour le statut et le solde si accepté.
        """
        # Récupérer la demande
        demande_data = self.demande_dao.trouver_par_id(demande_id)
        if not demande_data:
            raise ValueError(f"Demande {demande_id} introuvable")
        
        if demande_data["statut"] != "En attente":
            raise ValueError(f"Cette demande a déjà été traitée (statut: {demande_data['statut']})")
        
        # Récupérer l'employé
        employe = self.employe_dao.trouver_par_id(demande_data["employe_id"])
        
        # Recréer l'objet demande pour calculer les jours
        if demande_data["type_conge"] == "Annuel":
            demande = CongeAnnuel(
                demande_data["employe_id"],
                demande_data["date_debut"],
                demande_data["date_fin"],
                demande_data["commentaire"],
                demande_id
            )
        elif demande_data["type_conge"] == "Exceptionnel":
            demande = CongeExceptionnel(
                demande_data["employe_id"],
                demande_data["date_debut"],
                demande_data["date_fin"],
                demande_data["commentaire"],
                demande_id
            )
        else:  # Maladie
            demande = CongeMaladie(
                demande_data["employe_id"],
                demande_data["date_debut"],
                demande_data["date_fin"],
                demande_data["commentaire"],
                demande_id
            )
        
        nb_jours = demande.calculer_nombre_jours()
        
        if accepter:
            # Vérifier le solde
            if nb_jours > employe.solde_conges:
                print(f"✗ Impossible d'accepter : solde insuffisant "
                      f"({nb_jours} jours demandés, {employe.solde_conges} disponibles)")
                # Marquer comme refusé automatiquement
                self.demande_dao.mettre_a_jour_statut(demande_id, "Refusé")
                return
            
            # Déduire les jours
            nouveau_solde = employe.solde_conges - nb_jours
            self.employe_dao.mettre_a_jour_solde(employe.id, nouveau_solde)
            
            # Accepter la demande
            self.demande_dao.mettre_a_jour_statut(demande_id, "Accepté")
            print(f"✓ Demande acceptée par {responsable} - {nb_jours} jours déduits")
        else:
            # Refuser la demande
            self.demande_dao.mettre_a_jour_statut(demande_id, "Refusé")
            print(f"✓ Demande refusée par {responsable}")
    
    def afficher_demandes_en_attente(self):
        """Affiche toutes les demandes en attente de validation"""
        demandes = self.demande_dao.lister_par_statut("En attente")
        
        if not demandes:
            print("\nAucune demande en attente")
            return
        
        print("\n" + "="*70)
        print("DEMANDES EN ATTENTE DE VALIDATION")
        print("="*70)
        
        for d in demandes:
            print(f"\nID: {d['id']}")
            print(f"  Employé: {d['prenom']} {d['nom']} ({d['matricule']})")
            print(f"  Type: {d['type_conge']}")
            print(f"  Période: du {d['date_debut']} au {d['date_fin']}")
            if d['commentaire']:
                print(f"  Commentaire: {d['commentaire']}")
    
    def afficher_historique_employe(self, employe_id: int):
        """Affiche l'historique des demandes d'un employé"""
        employe = self.employe_dao.trouver_par_id(employe_id)
        if not employe:
            print(f"Employé {employe_id} introuvable")
            return
        
        print(f"\n{'='*70}")
        print(f"HISTORIQUE - {employe}")
        print("="*70)
        
        demandes = self.demande_dao.lister_par_employe(employe_id)
        
        if not demandes:
            print("Aucune demande enregistrée")
            return
        
        for d in demandes:
            print(f"\n  [{d['statut']}] {d['type_conge']}")
            print(f"  Du {d['date_debut']} au {d['date_fin']}")
            if d['commentaire']:
                print(f"  Commentaire: {d['commentaire']}")


# ============================================================================
# INTERFACE CONSOLE - Menu Interactif
# ============================================================================

class MenuPrincipal:
    """
    Interface utilisateur en mode console.
    Sépare l'interface de la logique métier.
    """
    
    def __init__(self, gestion: GestionConges):
        self.gestion = gestion
    
    def afficher_menu(self):
        """Affiche le menu principal"""
        print("\n" + "="*70)
        print("SYSTÈME DE GESTION DES CONGÉS")
        print("="*70)
        print("1. Ajouter un employé")
        print("2. Créer une demande de congé")
        print("3. Voir les demandes en attente")
        print("4. Traiter une demande (RH)")
        print("5. Voir l'historique d'un employé")
        print("6. Liste de tous les employés")
        print("0. Quitter")
        print("="*70)
    
    def executer(self):
        """Boucle principale du menu"""
        while True:
            self.afficher_menu()
            choix = input("\nVotre choix : ").strip()
            
            try:
                if choix == "1":
                    self.menu_ajouter_employe()
                elif choix == "2":
                    self.menu_creer_demande()
                elif choix == "3":
                    self.gestion.afficher_demandes_en_attente()
                elif choix == "4":
                    self.menu_traiter_demande()
                elif choix == "5":
                    self.menu_historique()
                elif choix == "6":
                    self.menu_lister_employes()
                elif choix == "0":
                    print("\nAu revoir !")
                    break
                else:
                    print("\n✗ Choix invalide")
            except Exception as e:
                print(f"\n✗ Erreur : {e}")
            
            input("\nAppuyez sur Entrée pour continuer...")
    
    def menu_ajouter_employe(self):
        """Sous-menu pour ajouter un employé"""
        print("\n--- NOUVEL EMPLOYÉ ---")
        matricule = input("Matricule : ").strip()
        nom = input("Nom : ").strip()
        prenom = input("Prénom : ").strip()
        service = input("Service : ").strip()
        solde = input("Solde initial de congés (défaut: 22) : ").strip()
        
        solde = int(solde) if solde else 22
        
        employe = self.gestion.ajouter_employe(matricule, nom, prenom, service, solde)
        print(f"\n✓ Employé ajouté : {employe}")
    
    def menu_creer_demande(self):
        """Sous-menu pour créer une demande"""
        print("\n--- NOUVELLE DEMANDE DE CONGÉ ---")
        matricule = input("Matricule de l'employé : ").strip()
        
        employe = self.gestion.employe_dao.trouver_par_matricule(matricule)
        if not employe:
            print(f"✗ Employé {matricule} introuvable")
            return
        
        print(f"Employé trouvé : {employe}")
        print("\nTypes de congé disponibles : Annuel, Exceptionnel, Maladie")
        type_conge = input("Type de congé : ").strip()
        
        date_debut = input("Date de début (YYYY-MM-DD) : ").strip()
        date_fin = input("Date de fin (YYYY-MM-DD) : ").strip()
        commentaire = input("Commentaire (optionnel) : ").strip()
        
        demande = self.gestion.creer_demande_conge(
            employe.id, date_debut, date_fin, type_conge, commentaire
        )
        print(f"\n✓ {demande}")
    
    def menu_traiter_demande(self):
        """Sous-menu pour traiter une demande"""
        self.gestion.afficher_demandes_en_attente()
        
        demande_id = input("\nID de la demande à traiter : ").strip()
        if not demande_id:
            return
        
        decision = input("Accepter la demande ? (o/n) : ").strip().lower()
        accepter = decision == 'o'
        
        self.gestion.traiter_demande(int(demande_id), accepter)
    
    def menu_historique(self):
        """Sous-menu pour voir l'historique"""
        matricule = input("\nMatricule de l'employé : ").strip()
        
        employe = self.gestion.employe_dao.trouver_par_matricule(matricule)
        if not employe:
            print(f"✗ Employé {matricule} introuvable")
            return
        
        self.gestion.afficher_historique_employe(employe.id)
    
    def menu_lister_employes(self):
        """Liste tous les employés"""
        employes = self.gestion.employe_dao.lister_tous()
        
        print("\n" + "="*70)
        print("LISTE DES EMPLOYÉS")
        print("="*70)
        
        for emp in employes:
            print(f"  {emp}")


# ============================================================================
# SCRIPT DE DÉMONSTRATION
# ============================================================================

def scenario_demonstration():
    """
    Scénario de test complet illustrant toutes les fonctionnalités.
    """
    print("\n" + "="*70)
    print("SCÉNARIO DE DÉMONSTRATION")
    print("="*70)
    
    # 1. Initialisation
    db = DatabaseManager("conges.db")
    db.connect()
    db.init_database()
    
    gestion = GestionConges(db)
    
    # 2. Création des employés
    print("\n--- CRÉATION DES EMPLOYÉS ---")
    emp1 = gestion.ajouter_employe("E001", "Alami", "Fatima", "Comptabilité", 22)
    emp2 = gestion.ajouter_employe("E002", "Benjelloun", "Karim", "Informatique", 25)
    emp3 = gestion.ajouter_employe("E003", "Cherif", "Amina", "RH", 20)
    emp4 = gestion.ajouter_employe("E004", "Darif", "Mehdi", "Commercial", 15)
    
    print(f"\n✓ {len(gestion.employe_dao.lister_tous())} employés créés")
    
    # 3. Création de demandes de congé
    print("\n--- CRÉATION DE DEMANDES ---")
    
    # Demande valide - Congé annuel
    try:
        d1 = gestion.creer_demande_conge(
            emp1.id, "2026-02-10", "2026-02-14", "Annuel",
            "Vacances d'hiver"
        )
    except Exception as e:
        print(f"✗ Erreur : {e}")
    
    # Demande valide - Congé exceptionnel
    try:
        d2 = gestion.creer_demande_conge(
            emp2.id, "2026-03-15", "2026-03-17", "Exceptionnel",
            "Mariage"
        )
    except Exception as e:
        print(f"✗ Erreur : {e}")
    
    # Demande valide - Congé maladie
    try:
        d3 = gestion.creer_demande_conge(
            emp3.id, "2026-01-20", "2026-01-22", "Maladie",
            "Grippe"
        )
    except Exception as e:
        print(f"✗ Erreur : {e}")
    
    # Demande avec solde insuffisant
    print("\n--- TEST : Demande avec solde insuffisant ---")
    try:
        d_invalide = gestion.creer_demande_conge(
            emp4.id, "2026-04-01", "2026-04-30", "Annuel",
            "Trop long"
        )
    except ValueError as e:
        print(f"✓ Erreur détectée correctement : {e}")
    
    # 4. Validation par le responsable RH
    print("\n--- VALIDATION DES DEMANDES ---")
    
    # Accepter la première demande
    gestion.traiter_demande(1, accepter=True, responsable="Marie Dubois (RH)")
    
    # Accepter la deuxième demande
    gestion.traiter_demande(2, accepter=True, responsable="Marie Dubois (RH)")
    
    # Refuser la troisième demande
    gestion.traiter_demande(3, accepter=False, responsable="Marie Dubois (RH)")
    
    # 5. Affichage des résultats
    print("\n--- ÉTAT FINAL DES EMPLOYÉS ---")
    for emp in gestion.employe_dao.lister_tous():
        print(f"  {emp}")
    
    # 6. Historiques
    print("\n--- HISTORIQUES ---")
    gestion.afficher_historique_employe(emp1.id)
    gestion.afficher_historique_employe(emp2.id)
    
    # Fermeture
    db.close()
    print("\n✓ Démonstration terminée")


# ============================================================================
# POINT D'ENTRÉE PRINCIPAL
# ============================================================================

def main():
    """
    Point d'entrée principal de l'application.
    Permet de choisir entre le mode démonstration et le mode interactif.
    """
    print("\n" + "="*70)
    print("SYSTÈME DE GESTION DES CONGÉS")
    print("="*70)
    print("\nMode de lancement :")
    print("1. Mode démonstration (scénario automatique)")
    print("2. Mode interactif (menu)")
    
    choix = input("\nVotre choix (1 ou 2) : ").strip()
    
    if choix == "1":
        scenario_demonstration()
    elif choix == "2":
        db = DatabaseManager("conges.db")
        db.connect()
        db.init_database()
        
        gestion = GestionConges(db)
        menu = MenuPrincipal(gestion)
        
        try:
            menu.executer()
        finally:
            db.close()
    else:
        print("Choix invalide")


if __name__ == "__main__":
    main()

