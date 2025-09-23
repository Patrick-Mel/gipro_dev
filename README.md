# Plateforme de gestion du cycle de vie des idées de projet

Application Django (FR) permettant de gérer la soumission, l'évaluation et le suivi des idées de projet.

## Fonctionnalités (squelette)
- Authentification Django prête (login/logout à configurer dans `accounts`)
- Base SQLite prête (`db.sqlite3`)
- Page d'accueil avec Bootstrap 5
- Configuration française (langue, fuseau `Europe/Paris`)

## Prérequis
- Python 3.10+
- PowerShell (Windows) ou shell équivalent

## Installation
1. Créez et activez un environnement virtuel:
   - Windows PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
2. Installez les dépendances:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. Appliquez les migrations et lancez le serveur:
   ```powershell
   python manage.py migrate
   python manage.py runserver
   ```
4. Ouvrez `http://127.0.0.1:8000/`.

## Prochaines étapes (conformément au cahier des charges)
- Créer l'app `accounts` (rôles: Contributeur, Reviewer, Admin; vues login/logout; dashboards)
- Créer l'app `ideas` (modèle Idée: titre, description, domaine, pièces jointes, statut, historique)
- Vues et templates pour soumission, revue, validation/rejet
- Tableau de bord avec statistiques simples
- Notifications (email/dashboard) sur changements d'état

## Authentification
Les URLs d'auth par défaut de Django sont disponibles sous `/accounts/` (ex: `/accounts/login/`). Le template `templates/registration/login.html` est fourni. Les redirections sont configurées: `LOGIN_REDIRECT_URL = 'home'`.

## Déploiement
Projet compatible hébergement classique. Pour production: configurer `ALLOWED_HOSTS`, `DEBUG=False`, collecte des statiques (`collectstatic`) et base (SQLite ou PostgreSQL).


