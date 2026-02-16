import bcrypt
import mysql.connector

# ================= CONNEXION BASE DE DONNÉES ================= #

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sante@2026",
        database="plateforme"
    )
    print("Connexion réussie à la base de données")
except mysql.connector.Error as err:
    print(f"Erreur de connexion : {err}")

curseur = conn.cursor()

# ================= VARIABLES DE SESSION ================= #

# Stocke l'utilisateur actuellement connecté
utilisateur_connecte = None
role_connecte = None


# ================= FONCTION HISTORIQUE ================= #

def ajouter_historique(action, id_user, id_ticket=None):
    """
    Enregistre toutes les actions importantes
    pour assurer la traçabilité du système
    """

    sql = """
    INSERT INTO historique (action, date_historique, id_utilisateurs, id_tickets)
    VALUES (%s, NOW(), %s, %s)
    """

    curseur.execute(sql, (action, id_user, id_ticket))
    conn.commit()


# ================= INSCRIPTION ================= #

def inscription():

    print("\n=== INSCRIPTION ===")

    nom = input("Nom : ")
    prenom = input("Prénom : ")
    email = input("Email : ")
    mot_de_passe = input("Mot de passe : ") 
    role = input ('entre role : ')

    # Encodage du mot de passe en bytes
    mot_de_passe_bytes = mot_de_passe.encode("utf-8")

    # Génération du hash sécurisé avec bcrypt
    hash_pw = bcrypt.hashpw(mot_de_passe_bytes, bcrypt.gensalt())

    sql = """
    INSERT INTO utilisateurs (nom, prenom, email, mot_de_passe,role)
    VALUES (%s, %s, %s, %s,%s)
    """

    curseur.execute(sql, (nom, prenom, email, hash_pw,role))
    conn.commit()

    print("Compte créé avec succès ")


# ================= CONNEXION ================= #

def connexion():

    global utilisateur_connecte
    global role_connecte

    print("\n=== CONNEXION ===")

    email = input("Email : ")
    mot_de_passe = input("Mot de passe : ")

    sql = "SELECT id_utilisateurs, mot_de_passe, role FROM utilisateurs WHERE email=%s"
    curseur.execute(sql, (email,))
    user = curseur.fetchone()

    if user is None:
        print("Utilisateur introuvable ")
        return

    id_user = user[0]
    hash_stocke = user[1]
    role = user[2]

    # Vérification du mot de passe
    if bcrypt.checkpw(mot_de_passe.encode("utf-8"), hash_stocke.encode("utf-8")):

        print("Connexion réussie ")

        utilisateur_connecte = id_user
        role_connecte = role

        # Historique connexion
        ajouter_historique("Connexion utilisateur", id_user)

    else:
        print("Mot de passe incorrect ")


# ================= CREATION TICKET ================= #

def creer_ticket():

    global utilisateur_connecte

    # Vérifie si l'utilisateur est connecté
    if utilisateur_connecte is None:
        print("Vous devez être connecté ")
        return

    print("\n=== CREATION TICKET ===")

    titre = input("Titre : ")
    description = input("Description : ")
    niveau = input("Niveau d'urgence : ")

    sql = """
    INSERT INTO tickets (titre, description, niveau_urgence, statut, id_utilisateurs)
    VALUES (%s, %s, %s, %s, %s)
    """

    curseur.execute(sql, (titre, description, niveau, "En attente", utilisateur_connecte))
    conn.commit()

    # Récupération de l'id du ticket créé
    id_ticket = curseur.lastrowid

    print("Ticket créé avec succès ")

    # Historique création ticket
    ajouter_historique("Création ticket", utilisateur_connecte, id_ticket)


# ================= AFFICHER TICKETS ================= #

def afficher_tickets():

    global role_connecte
    global utilisateur_connecte

    print("\n=== LISTE DES TICKETS ===")

    # Si admin → voir tous les tickets
    if role_connecte == "admin":
        sql = "SELECT * FROM tickets"
        curseur.execute(sql)

    # Sinon → voir uniquement ses tickets
    else:
        sql = "SELECT * FROM tickets WHERE id_utilisateurs=%s"
        curseur.execute(sql, (utilisateur_connecte,))

    tickets = curseur.fetchall()

    for ticket in tickets:
        print(ticket)


# ================= MODIFIER STATUT (ADMIN) ================= #

def modifier_statut():

    global role_connecte
    global utilisateur_connecte

    # Vérifie que seul l'admin peut modifier
    if role_connecte != "admin":
        print("Accès refusé  (Admin uniquement)")
        return

    id_ticket = input("ID du ticket à modifier : ")
    nouveau_statut = input("Nouveau statut : ")

    sql = "UPDATE tickets SET statut=%s WHERE id_tickets=%s"
    curseur.execute(sql, (nouveau_statut, id_ticket))
    conn.commit()

    print("Statut mis à jour ")

    # Historique modification
    ajouter_historique("Modification statut", utilisateur_connecte, id_ticket)


# ================= DECONNEXION ================= #

def deconnexion():

    global utilisateur_connecte
    global role_connecte

    utilisateur_connecte = None
    role_connecte = None

    print("Déconnexion réussie ")


# ================= MENU PRINCIPAL ================= #

def menu():

    while True:

        print("""
        1. Inscription
        2. Connexion
        3. Créer ticket
        4. Voir mes tickets
        5. Modifier statut (Admin)
        6. Déconnexion
        7. Quitter
        """)

        choix = input("Votre choix : ")

        if choix == "1":
            inscription()
        elif choix == "2":
            connexion()
        elif choix == "3":
            creer_ticket()
        elif choix == "4":
            afficher_tickets()
        elif choix == "5":
            modifier_statut()
        elif choix == "6":
            deconnexion()
        elif choix == "7":
            print("Au revoir ")
            break
        else:
            print("Choix invalide")


menu()
