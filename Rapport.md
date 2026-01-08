#  Système de Gestion des Congés

## Description du projet

Application console en Python pour gérer les demandes de congés d'une petite entreprise (10-15 employés). Le système utilise la **programmation orientée objet (POO)** et une base de données **SQLite** pour la persistance des données.

Ce projet illustre les concepts clés de la POO : encapsulation, héritage, polymorphisme et abstraction, tout en intégrant une gestion réaliste de base de données.

---

##  Objectifs pédagogiques

-  Appliquer les principes de la POO en Python
-  Concevoir une architecture en couches (Métier, DAO, Service, Interface)
-  Utiliser SQLite pour la persistance des données
-  Implémenter l'héritage et le polymorphisme
-  Gérer les erreurs et valider les données
-  Séparer les responsabilités (Single Responsibility Principle)

---

##  Architecture du système

### Diagramme de classes simplifié

```
                    ┌─────────────────┐
                    │   Employe       │
                    ├─────────────────┤
                    │ - id            │
                    │ - matricule     │
                    │ - nom           │
                    │ - prenom        │
                    │ - service       │
                    │ - solde_conges  │
                    └─────────────────┘
                            △
                            │
                    ┌───────┴──────────┐
                    │                  │
        ┌───────────────────┐   ┌─────────────────┐
        │ DemandeConge      │   │ GestionConges   │
        │ (abstraite)       │   ├─────────────────┤
        ├───────────────────┤   │ + ajouter_emp() │
        │ - employe_id      │   │ + creer_demande()│
        │ - date_debut      │   │ + traiter()      │
        │ - date_fin        │   └─────────────────┘
        │ - type_conge      │            │
        │ - statut          │            │ utilise
        ├───────────────────┤            ▼
        │ + calculer_jours()│   ┌─────────────────┐
        └───────────────────┘   │  EmployeDAO     │
                △                │  DemandeDAO     │
                │                └─────────────────┘
       ┌────────┼────────┐                │
       │        │        │                │ accède
┌──────────┐ ┌─────────┐ ┌────────┐      ▼
│CongeAnnuel│ │CongeExc.│ │CongeMal│  ┌──────────┐
└──────────┘ └─────────┘ └────────┘  │conges.db │
                                      └──────────┘
```

### Architecture en couches

```
┌─────────────────────────────────────────┐
│     INTERFACE (MenuPrincipal)           │  ← Interaction utilisateur
├─────────────────────────────────────────┤
│     SERVICE (GestionConges)             │  ← Logique métier
├─────────────────────────────────────────┤
│     DAO (EmployeDAO, DemandeCongeDAO)   │  ← Accès aux données
├─────────────────────────────────────────┤
│     MÉTIER (Employe, DemandeConge)      │  ← Objets métier
├─────────────────────────────────────────┤
│     BASE DE DONNÉES (SQLite)            │  ← Persistance
└─────────────────────────────────────────┘
```

---

##  Modèle de données

### Table `employes`

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Identifiant unique |
| matricule | TEXT | UNIQUE, NOT NULL | Identifiant métier |
| nom | TEXT | NOT NULL | Nom de famille |
| prenom | TEXT | NOT NULL | Prénom |
| service | TEXT | - | Département |
| solde_conges | INTEGER | NOT NULL | Jours disponibles |

### Table `demandes_conge`

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Identifiant unique |
| employe_id | INTEGER | NOT NULL, FOREIGN KEY | Référence à l'employé |
| date_debut | TEXT | NOT NULL | Date début (YYYY-MM-DD) |
| date_fin | TEXT | NOT NULL | Date fin (YYYY-MM-DD) |
| type_conge | TEXT | NOT NULL | Annuel/Exceptionnel/Maladie |
| statut | TEXT | NOT NULL | En attente/Accepté/Refusé |
| commentaire | TEXT | - | Commentaire optionnel |

---

## 🔑 Concepts POO implémentés

### 1. **Encapsulation**

**Exemple dans la classe `Employe` :**
```python
class Employe:
    def __init__(self, matricule, nom, prenom, service, solde_conges):
        self.__matricule = matricule  # Attribut privé
        self.__solde_conges = solde_conges
    
    @property
    def solde_conges(self):
        return self.__solde_conges
    
    @solde_conges.setter
    def solde_conges(self, valeur):
        if valeur < 0:
            raise ValueError("Solde ne peut pas être négatif")
        self.__solde_conges = valeur
```

**Avantage :** Protection contre les valeurs invalides (solde négatif)

---

### 2. **Héritage**

**Hiérarchie des demandes de congé :**
```python
DemandeConge (abstraite)
    ├── CongeAnnuel
    ├── CongeExceptionnel
    └── CongeMaladie
```

**Code :**
```python
class DemandeConge(ABC):
    @abstractmethod
    def calculer_nombre_jours(self):
        pass

class CongeAnnuel(DemandeConge):
    def calculer_nombre_jours(self):
        # Compte uniquement les jours ouvrés
        return nb_jours_ouvres

class CongeExceptionnel(DemandeConge):
    def calculer_nombre_jours(self):
        # Compte tous les jours calendaires
        return nb_jours_calendaires
```

**Avantage :** Code commun factorisé, règles spécifiques par type

---

### 3. **Polymorphisme**

**Méthode `calculer_nombre_jours()` :**
- Même signature dans toutes les classes
- Comportement différent selon le type de congé
- Utilisation transparente sans connaître le type exact

**Exemple d'utilisation :**
```python
demande = CongeAnnuel(...)  # ou CongeExceptionnel, CongeMaladie
nb_jours = demande.calculer_nombre_jours()  # Appel polymorphe
```

---

### 4. **Abstraction**

**Classe abstraite `DemandeConge` :**
```python
from abc import ABC, abstractmethod

class DemandeConge(ABC):
    @abstractmethod
    def get_type_conge(self):
        pass
    
    @abstractmethod
    def calculer_nombre_jours(self):
        pass
```

**Avantage :** Force les sous-classes à implémenter les méthodes essentielles

---

##  Fonctionnalités principales

### Pour les employés
-  Créer une demande de congé
-  Consulter son historique
-  Voir son solde disponible

### Pour le responsable RH
-  Valider ou refuser les demandes
-  Voir toutes les demandes en attente
-  Consulter l'historique de chaque employé
-  Gérer les employés

### Validations automatiques
-  Date de fin > date de début
-  Solde suffisant
-  Employé existe en base
-  Prévention des soldes négatifs
-  Unicité des matricules

---

## Installation et utilisation

### Prérequis
- Python 3.7+
- Module `sqlite3` (inclus)

### Démarrage rapide
```bash
# 1. Initialiser la base avec données de test
python init_database.py --with-data

# 2. Lancer l'application
python gestion_conges.py

# 3. Choisir le mode (1 = démo, 2 = interactif)
```

📖 **Voir le [Guide d'exécution complet](GUIDE_EXECUTION.md)**

---

## 📂 Structure des fichiers

```
projet-conges/
│
├── gestion_conges.py          # Application principale (900+ lignes)
│   ├── Classes Métier         # Employe, DemandeConge, etc.
│   ├── Classes DAO            # Accès base de données
│   ├── Classe Service         # GestionConges
│   ├── Interface console      # MenuPrincipal
│   └── Scénarios de test      # Démonstration
│
├── README.md                  # RÉPONSES AUX QUESTIONS DE RÉFLEXION
├── conges.db                  # Base de données SQLite
├── GUIDE_EXECUTION.md         # Guide utilisateur détaillé
└── Rapport.md                 # Ce fichier
```

---

## 🧪 Tests et démonstration

### Scénario de test automatique

Le mode démonstration exécute automatiquement :
1. Création de 4 employés avec soldes différents
2. Création de 4 demandes (dont 1 invalide)
3. Validation par le RH (acceptation et refus)
4. Affichage des soldes mis à jour
5. Affichage des historiques

**Lancer :**
```bash
python gestion_conges.py
# Choisir : 1
```

---

### 5. Lien avec les concepts du cours

**Exemples concrets identifiés :**

| Concept | Localisation | Description |
|---------|-------------|-------------|
| **Encapsulation** | `Employe.__solde_conges` | Attributs privés + setters avec validation |
| **Héritage** | `CongeAnnuel extends DemandeConge` | Factorisation du code commun |
| **Polymorphisme** | `calculer_nombre_jours()` | Comportements différents, interface commune |
| **Abstraction** | `DemandeConge(ABC)` | Classe abstraite avec méthodes @abstractmethod |

**Intérêt de la POO :**
- Modélisation fidèle de la réalité métier
- Protection de l'intégrité des données
- Facilité d'évolution et de maintenance
- Code réutilisable et testable

**Apport de SQLite :**
- Persistance des données entre sessions
- Intégrité référentielle (clés étrangères)
- Requêtes complexes (jointures, agrégations)
- Simulation réaliste d'un SI d'entreprise

---

##  Évolutions possibles

### Court terme
- [ ] Interface web (Flask/Django)
- [ ] Export Excel des rapports
- [ ] Notifications par email
- [ ] Calendrier visuel des absences

### Moyen terme
- [ ] Authentification utilisateurs
- [ ] Workflow de validation multi-niveaux
- [ ] Gestion des jours fériés
- [ ] Historique des modifications

### Long terme
- [ ] API REST
- [ ] Application mobile
- [ ] Analytics et tableaux de bord
- [ ] Intégration avec systèmes RH existants

---

##  Contribution

Ce projet est un miniprojet pédagogique. Pour toute suggestion :
1. Identifier le problème ou l'amélioration
2. Proposer une solution respectant les principes POO
3. Tester la modification
4. Documenter les changements


---

## 👨‍💻 Auteur

Miniprojet N°2 - Gestion des Congés  
Programmation Orientée Objet en Python  
Année universitaire 2025-2026
Réalisé par: Elhouaoui hafsa 
---

## 📚 Ressources

- [Documentation Python](https://docs.python.org/3/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [PEP 8 - Style Guide](https://pep8.org/)
- [Real Python - OOP](https://realpython.com/python3-object-oriented-programming/)

---

**🎯 Objectif atteint : Système fonctionnel illustrant tous les concepts de POO avec persistance en base de données !**