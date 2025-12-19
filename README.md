# 🏛️ SafeCity — Tableau de bord de sécurité urbaine

SafeCity est une application d’analyse de la criminalité basée sur l’**Open Data** et l’**Intelligence Artificielle**.  
Elle vise à aider les collectivités locales à **comprendre les tendances**, **comparer les territoires** et **produire des analyses exploitables** grâce à des visualisations interactives et un assistant IA.

---

## 🎯 Objectifs du projet

- Visualiser les crimes et délits par **département**
- Comparer les territoires via des **taux pour 1 000 habitants**
- Analyser les **tendances temporelles** (France entière et départements)
- Générer des **classements** (Top taux / Top volume)
- Intégrer une **IA** pour :
  - répondre aux questions en langage naturel
  - produire un **rapport automatique PDF**

---

## 📊 Sources de données Open Data

| Source | Description |
|------|------------|
| **Ministère de l’Intérieur (SSMSI)** | Crimes et délits enregistrés par département |
| **INSEE** | Population par département (calcul des taux) |
| **data.gouv / IGN / OSM** | Contours géographiques des départements (GeoJSON) |

Ces sources sont croisées afin de produire des indicateurs **comparables et fiables**.

---

## 🧱 Architecture du projet

Le projet est volontairement structuré en **deux parties distinctes**.

### 1️⃣ Pipeline de données (ETL)

Le pipeline prépare les données une seule fois :

1. **Fetch**  
   Téléchargement des datasets Open Data
2. **Transform**  
   Nettoyage, normalisation, harmonisation des codes
3. **Enrich**  
   Jointure avec la population INSEE  
   Calcul du **taux pour 1 000 habitants**
4. **Store**  
   Export en fichiers **Parquet** optimisés

👉 Le dashboard consomme uniquement des données propres et optimisées.

---

### 2️⃣ Application (Dashboard)

- **Streamlit** : interface utilisateur
- **Plotly** : visualisations interactives
- **LiteLLM + Gemini** : assistant IA
- **ReportLab** : génération de rapports PDF

L’architecture est **modulaire**, lisible et maintenable.

---

## 🗺️ Fonctionnalités principales

### 📍 Carte choroplèthe
- Vue nationale par département
- Couleur = **taux pour 1 000 habitants**
- Hover : nom, faits, taux

### 📈 Analyses temporelles
- **France entière** : évolution annuelle globale
- **Comparaison départements** : évolution des faits par année

### 📊 Classements
- Top départements par **taux**
- Top départements par **volume de faits**

### 🤖 Intelligence Artificielle
- **Chatbot** : questions en langage naturel sur les statistiques
- **Rapport automatique PDF** :
  - synthèse des tendances
  - focus département
  - recommandations

---

## 🧠 Choix méthodologiques importants

- Le **taux/1000 habitants** est privilégié pour comparer les territoires
- Le **volume brut** est conservé pour mesurer l’ampleur réelle
- L’IA est utilisée comme **outil d’aide à la décision**, pas comme gadget
- **LiteLLM** rend l’application indépendante du fournisseur IA

---

## ⚙️ Installation & exécution
2️⃣ Se placer dans le dossier du projet
3️⃣ Créer et activer l’environnement virtuel
uv venv
.venv\Scripts\activate
👉 Le terminal doit afficher (safecity).

5️⃣ Configurer l’IA

Créer un fichier .env à la racine du projet :

MODEL_FAST=gemini/gemini-2.5-flash-lite
MODEL_SMART=gemini/gemini-2.5-flash-lite
GEMINI_API_KEY=VOTRE_CLE_API_GEMINI

6️⃣ Lancer le pipeline de données

Cette étape télécharge les données Open Data, les nettoie et génère les fichiers optimisés.

python -m pipeline.run_pipeline


Résultat attendu :

Saved: data/processed/safecity_enriched_XXXX.parquet

7️⃣ Lancer l’application
streamlit run app.py


Ouvrir ensuite le navigateur à l’adresse :

http://localhost:8501

🧪 Exemple de questions au chatbot
Quel département a le taux le plus élevé ?

Quelle est la tendance nationale cette année ?

Compare Paris et le Rhône sur les cambriolages

🚧 Difficultés rencontrées

Hétérogénéité des formats Open Data

Jointure population ↔ criminalité

Calculs fiables des indicateurs

UX : éviter la surcharge d’informations

Rendre les réponses IA précises et contextualisées

📚 Apprentissages

Importance d’un pipeline de données propre

Différence entre volume brut et indicateur normalisé

Intégration pertinente de l’IA dans un projet data

Conception d’un dashboard orienté décision publique

🚀 Perspectives d’évolution

Analyse mensuelle / saisonnalité

Détection automatique d’anomalies

Comparaison multi-années avancée

Ajout d’autres territoires ou échelles géographiques

Prédiction de tendances futures

👩‍💻 Auteur

Abdelhamid Maaroufi
Hajar Berouag
Projet réalisé dans le cadre du module Open Data & IA — Examen final

"# SAFECITY-abdelhamid--hajar-" 
