<div align="center">

# TawsilTech AI

### Plateforme intelligente de gestion et de suivi des livraisons

Une solution composée d'une API de gestion et d'une interface web pour piloter les colis, les livreurs et les opérations de livraison.

[![Python](https://img.shields.io/badge/Python-3.14%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)

[API & Backend](#backend--api) · [Interface Web](#interface-web) · [Démarrage local](#démarrage-local) · [Documentation API](#documentation-api)

</div>

---

## Présentation

TawsilTech AI est un système de gestion des livraisons (SDMS). Le backend expose une API REST pour gérer les données et les opérations métier. Le frontend fournit les interfaces adaptées aux administrateurs, aux clients et aux livreurs.

| Partie | Technologies | Dépôt |
| --- | --- | --- |
| **Backend & API** | Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL | Ce dépôt |
| **Frontend** | React, TypeScript, Vite, Axios | [aminelebrini/Tawsil-Tech](https://github.com/aminelebrini/Tawsil-Tech) |

## Fonctionnalités

### Backend & API

- Authentification et gestion de session par jeton.
- Gestion des clients, destinataires, colis, livreurs et zones.
- Affectation des colis et mise à jour de leur statut.
- Consultation du suivi et de l'historique des colis.
- Chatbot connecté à un fournisseur compatible avec l'API OpenAI Chat Completions.
- API REST documentée automatiquement avec FastAPI.
- Accès à PostgreSQL et gestion du schéma avec Alembic.

### Chatbot LLM

L'API expose `POST /chatbot/` pour envoyer un message au modèle configuré. Cette route nécessite un jeton Bearer valide, obtenu via `POST /auth/login`. Le message doit contenir entre 1 et 4 000 caractères ; les espaces de début et de fin sont supprimés.

```http
POST /chatbot/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "message": "Comment suivre mon colis ?"
}
```

Réponse :

```json
{
  "reply": "Pour suivre votre colis, utilisez son numéro de suivi..."
}
```

Le backend transmet le message au fournisseur avec le modèle spécifié et sans activer le streaming. Chaque requête est indépendante : l'historique de conversation n'est pas conservé ni transmis. Si le fournisseur est indisponible ou renvoie une réponse invalide, l'API répond avec le statut `502 Bad Gateway`.

Configurez le fournisseur dans le `.env` du backend :

| Variable | Description |
| --- | --- |
| `LLM_API_URL` | URL complète de l'endpoint compatible Chat Completions |
| `LLM_API_KEY` | Clé d'accès au fournisseur |
| `LLM_MODEL` | Identifiant du modèle à utiliser |
| `LLM_TIMEOUT_SECONDS` | Délai maximal d'attente en secondes (15 par défaut) |

### Interface Web

Le [frontend Tawsil-Tech](https://github.com/aminelebrini/Tawsil-Tech) est l'interface utilisateur du système. Il communique avec cette API via HTTP et propose notamment :

- Un tableau de bord et des espaces selon le rôle : administrateur, client ou livreur.
- Des écrans de gestion des colis, destinataires, livreurs et zones.
- La consultation du suivi des colis.
- Des écrans de connexion et de création de compte.

L'URL de l'API peut être personnalisée avec `VITE_API_URL`. Sans cette variable, l'interface utilise `http://localhost:8000`.

## Architecture

```text
┌─────────────────────────────────────┐       HTTP / JSON       ┌────────────────────────────────────┐
│ Frontend — React + TypeScript + Vite │ ──────────────────────► │ Backend — FastAPI                  │
│ Dépôt : aminelebrini/Tawsil-Tech     │                         │ Auth, colis, clients, suivi, etc.  │
└─────────────────────────────────────┘                         └──────────────────┬─────────────────┘
                                                                                   │ SQLAlchemy
                                                                                   ▼
                                                                  ┌────────────────────────────────────┐
                                                                  │ PostgreSQL                        │
                                                                  └────────────────────────────────────┘
```

## Démarrage local

Le frontend et le backend sont deux projets distincts : démarrez-les chacun dans un terminal séparé.

### 1. Backend

**Prérequis :** Python 3.14 ou supérieur et une instance PostgreSQL accessible.

Depuis la racine de ce dépôt :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Modifiez `.env` et renseignez au minimum une URL PostgreSQL valide, une `SECRET_KEY` d'au moins 32 caractères, ainsi que `LLM_API_URL`, `LLM_API_KEY` et `LLM_MODEL`. L'URL doit pointer vers un endpoint compatible avec Chat Completions. `LLM_TIMEOUT_SECONDS` est facultatif et vaut 15 secondes par défaut. Les paramètres et valeurs d'exemple sont décrits dans [.env.example](.env.example).

Appliquez les migrations puis lancez l'API :

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Par défaut, l'API est disponible à l'adresse `http://localhost:8000`.

### 2. Frontend

Dans un autre terminal, récupérez puis démarrez le dépôt de l'interface :

```bash
git clone https://github.com/aminelebrini/Tawsil-Tech.git
cd Tawsil-Tech
npm install
npm run dev
```

Vite affiche l'adresse locale de l'interface au démarrage (par défaut `http://localhost:5173`). Pour utiliser une autre adresse d'API, créez un fichier `.env` dans le dépôt frontend et ajoutez :

```dotenv
VITE_API_URL=http://localhost:8000
```

### Vérifier l'installation

- API : ouvrez [`http://localhost:8000/docs`](http://localhost:8000/docs) pour explorer et tester les routes.
- Interface : ouvrez l'adresse locale affichée par Vite.

## Documentation API

FastAPI génère les pages de documentation à partir des routes disponibles :

- **Swagger UI :** [`/docs`](http://localhost:8000/docs)
- **ReDoc :** [`/redoc`](http://localhost:8000/redoc)

Les principales ressources de l'API comprennent `/auth`, `/chatbot`, `/clients`, `/destinataires`, `/colis`, `/historique`, `/zones` et `/livreur`.

## Structure du backend

```text
app/
├── core/       # Configuration, base de données, erreurs et journalisation
└── modules/    # Modules métier et routes de l'API
    ├── auth/
    ├── clients/
    ├── colis/
    ├── destinataires/
    ├── historique/
    ├── livreurs/
    └── zones/
alembic/        # Migrations de base de données
tests/          # Tests automatisés
```
