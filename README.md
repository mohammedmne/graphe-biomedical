# 🧬 Graphe de connaissances biomédicales

<p align="center">
  <strong>Explorer les relations entre maladies, symptômes, médicaments et interactions grâce aux bases de données NoSQL et aux graphes de connaissances.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/MongoDB-Database-47A248?logo=mongodb&logoColor=white" alt="MongoDB">
  <img src="https://img.shields.io/badge/Neo4j-Graph%20Database-008CC1?logo=neo4j&logoColor=white" alt="Neo4j">
  <img src="https://img.shields.io/badge/Streamlit-Interface-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Status-Academic%20Project-blue" alt="Project Status">
</p>

---

> ⚠️ **Avertissement :** Ce projet utilise exclusivement des données fictives et synthétiques. Il ne produit aucun diagnostic médical et ne doit pas être utilisé pour prendre des décisions médicales.

## 📌 Présentation du projet

Ce projet consiste à développer un **graphe de connaissances biomédicales** permettant d'explorer les relations entre différentes entités :

- 🦠 Maladies
- 🩺 Symptômes
- 💊 Médicaments
- ⚠️ Interactions médicamenteuses
- 🧪 Classes thérapeutiques
- 📚 Sources documentaires

L'objectif est de combiner deux technologies complémentaires :

- **MongoDB** : stockage des fiches documentaires, des informations détaillées et de leurs sources.
- **Neo4j** : représentation des relations, exploration des chemins et analyse du réseau grâce aux algorithmes de graphes.

Une interface interactive développée avec **Streamlit** permet de consulter et d'explorer les données.

## 🎯 Problématique

**Comment explorer efficacement les relations entre maladies, symptômes, médicaments et interactions connues à l'aide de bases de données NoSQL et de graphes de connaissances ?**

Le projet repose sur une architecture hybride :

- MongoDB assure la conservation des données documentaires et constitue la source de vérité.
- Neo4j exploite les relations entre les entités pour permettre des recherches complexes et des parcours explicables.
- Python assure la génération des données, leur importation, la synchronisation et les analyses.
- Streamlit fournit une interface interactive pour visualiser les résultats.

## 🏗️ Architecture du système

```text
             FICHIERS JSON
                   |
                   ▼
             ┌───────────┐
             │  MongoDB  │
             │           │
             │ Source de │
             │  vérité   │
             └─────┬─────┘
                   |
                   ▼
          ┌─────────────────┐
          │  Script Python  │
          │ Synchronisation │
          │      MERGE      │
          └────────┬────────┘
                   |
                   ▼
             ┌───────────┐
             │   Neo4j   │
             │           │
             │ Graphe de │
             │connaissances
             └─────┬─────┘
                   |
                   ▼
          ┌─────────────────┐
          │    Streamlit    │
          │ Interface Web   │
          └─────────────────┘
```

**Principe de synchronisation :**

MongoDB constitue la source de vérité. Neo4j représente une projection des relations extraites des documents MongoDB.

Le script Python utilise `MERGE` pour synchroniser les données sans créer de doublons. La base Neo4j peut ainsi être reconstruite à partir de MongoDB à tout moment.

## 🗄️ Modélisation des données

### 1. MongoDB — Stockage documentaire

Le système comporte **4 collections et 1 000 documents**.

| Collection | Documents | Contenu |
|---|---:|---|
| `maladies` | 100 | Identifiant, nom, catégorie, symptômes associés et source |
| `symptomes` | 150 | Identifiant, nom, zone du corps et source |
| `medicaments` | 150 | Identifiant, nom, classe, maladies traitées et source |
| `interactions` | 600 | Identifiant, deux médicaments, gravité, description et source |
| **Total** | **1 000** | |

**Sécurité et intégrité des données :**

- Index unique sur chaque identifiant métier.
- Validation des documents avec `$jsonSchema`.
- Sources documentaires intégrées aux fiches.
- Références entre collections par identifiants métier.

### 2. Neo4j — Graphe de connaissances

Le graphe comprend **5 catégories de nœuds et 5 types de relations**.

#### Catégories de nœuds

| Nœud | Nombre |
|---|---:|
| `Maladie` | 100 |
| `Symptome` | 150 |
| `Medicament` | 150 |
| `ClasseTherapeutique` | 20 |
| `Source` | 80 |
| **Total** | **500** |

#### Types de relations

| Relation | Sens | Description |
|---|---|---|
| `PROVOQUE` | Maladie → Symptôme | Association maladie-symptôme |
| `TRAITE` | Médicament → Maladie | Association médicament-maladie |
| `INTERAGIT_AVEC` | Médicament → Médicament | Interaction avec propriété `gravite` |
| `APPARTIENT_A` | Médicament → Classe thérapeutique | Classification thérapeutique |
| `DOCUMENTE_PAR` | Entité → Source | Traçabilité documentaire avec propriété `annee` |

Le graphe contient **plus de 1 500 relations**.

Chaque nœud conserve l'identifiant métier provenant de MongoDB, ce qui garantit une synchronisation cohérente grâce à `MERGE`.

Aucune relation de diagnostic n'est créée.

## ⚙️ Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python | Génération, importation, synchronisation et analyse |
| MongoDB | Stockage documentaire |
| Neo4j | Graphe de connaissances |
| Cypher | Requêtes et parcours du graphe |
| Streamlit | Interface interactive |
| NetworkX | Analyse des graphes |
| PageRank | Mesure de centralité |
| Louvain | Détection de communautés |

## 🚀 Installation et configuration

### Prérequis

- Python 3.10 ou supérieur (testé avec Python 3.13).
- MongoDB Community Server — port `27017`.
- Neo4j Desktop avec une instance démarrée (`Running`) — port `7687`.
- MongoDB Compass (facultatif).

### 1. Cloner le dépôt

```bash
git clone https://github.com/mohammedmne/graphe-biomedical.git

cd graphe-biomedical
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer les identifiants Neo4j

Le mot de passe Neo4j doit être fourni par une variable d'environnement et ne doit jamais être enregistré dans le dépôt.

**Windows — Invite de commandes (CMD) :**

```cmd
set NEO4J_PASSWORD=votre_mot_de_passe
```

**Windows — PowerShell :**

```powershell
$env:NEO4J_PASSWORD="votre_mot_de_passe"
```

Si le nom d'utilisateur Neo4j est différent de `neo4j` :

```powershell
$env:NEO4J_USER="votre_nom"
```

Ces variables restent disponibles uniquement dans la fenêtre du terminal courant.

## ▶️ Exécution du projet

Toutes les commandes doivent être exécutées depuis la racine du projet et dans l'ordre suivant.

### Étape 1 — Générer les données fictives

```bash
python python/generer_donnees.py
```

La génération utilise une graine fixe :

```python
random.seed(42)
```

Cela garantit la reproductibilité des jeux de données.

### Étape 2 — Importer les données dans MongoDB

```bash
python python/importer_mongodb.py
```

### Étape 3 — Appliquer les schémas de validation

Dans MongoDB Compass, pour chacune des quatre collections :

1. Ouvrir la collection.
2. Accéder à l'onglet **Validation**.
3. Cliquer sur **Add Rule**.
4. Sélectionner le mode texte.
5. Copier le schéma correspondant depuis `mongo/schemas.js`.
6. Cliquer sur **Apply**.

### Étape 4 — Synchroniser MongoDB avec Neo4j

```bash
python python/synchroniser_neo4j.py
```

La synchronisation est rejouable grâce à `MERGE` : les exécutions répétées ne doivent pas créer de doublons.

### Étape 5 — Exécuter les algorithmes de graphes

```bash
python python/algorithmes_graphes.py
```

### Étape 6 — Valider les données

```bash
python python/validation.py
```

Cette étape vérifie notamment les volumes, l'intégrité et la cohérence entre MongoDB et Neo4j.

### Étape 7 — Lancer l'application Streamlit

```bash
python -m streamlit run python/app.py
```

L'application sera accessible à l'adresse :

**http://localhost:8501**

## 🖥️ Aperçu de l'interface

L'application propose cinq onglets interactifs.

| Onglet | Fonctionnalité |
|---|---|
| 📊 Tableau de bord | Vue globale des données et statistiques |
| 📁 Fiches | Consultation des documents MongoDB |
| 🔗 Relations | Exploration des relations Neo4j |
| 🛤️ Chemin explicable | Visualisation des chemins entre entités |
| 📈 Analyse du réseau | Centralité et détection de communautés |

### 🔗 Relations — Neo4j

Visualisation des relations d'un médicament avec sa classe thérapeutique, ses indications et ses interactions, accompagnées des sources documentaires.

![Onglet Relations](docs/captures/app_relations.png)

### 📈 Analyse du réseau

Identification des dix médicaments les plus centraux selon PageRank, avec affichage de leur degré et de leur communauté Louvain.

![Onglet Analyse du réseau](docs/captures/app_analyse.png)

## 🔍 Requêtes et exploration

Le projet comprend plusieurs requêtes pour exploiter les deux bases de données.

### MongoDB

Fichier : `mongo/requetes.js`

**8 requêtes**, dont 3 pipelines d'agrégation utilisant :

- `$group`
- `$unwind`
- `$lookup`
- `$facet`

### Neo4j

Fichier : `neo4j/requetes.cypher`

**10 requêtes Cypher**, utilisant notamment :

- Parcours de longueur variable (`*1..3`).
- `shortestPath`.
- `OPTIONAL MATCH`.
- `WITH`.
- `UNWIND`.
- `collect`.

Ces requêtes permettent d'explorer les relations directes et indirectes entre les différentes entités.

## 🧠 Algorithmes de graphes

L'analyse porte sur le réseau d'interactions médicamenteuses :

- 150 médicaments.
- 600 interactions.
- Interactions pondérées selon leur gravité.

### 1. PageRank — Analyse de centralité

| Indicateur | Résultat |
|---|---:|
| Corrélation de Spearman avec le degré | **0,925** |
| Médicaments communs dans les deux Top 10 | **5** |

**Interprétation :**

PageRank suit de près le degré dans ce réseau aléatoire, mais permet de départager les médicaments ayant un degré identique grâce à la structure des connexions et aux pondérations utilisées.

### 2. Louvain — Détection de communautés

| Indicateur | Résultat |
|---|---:|
| Nombre de communautés | **10** |
| Taille des communautés | 11 à 19 médicaments |
| Modularité | **0,347** |
| Pureté obtenue | **0,200** |
| Pureté de référence aléatoire | 0,189 |

**Interprétation :**

Les communautés détectées ne correspondent pas directement aux classes thérapeutiques. Cela est attendu puisque les interactions et les classes thérapeutiques ont été générées indépendamment.

Les communautés décrivent donc la structure du réseau synthétique et non une réalité médicale.

## ⚡ Optimisation des performances

Les performances ont été étudiées avant et après la création des index.

### MongoDB

| Requête | Avant index | Après index |
|---|---|---|
| Interactions graves d'un médicament | COLLSCAN : 600 documents lus | OR de deux IXSCAN : 4 documents lus |
| Maladies associées à un symptôme | COLLSCAN : 100 documents lus | IXSCAN : 1 document lu |

Index utilisés :

- Index composés sur `medicament_a + gravite` et `medicament_b + gravite`.
- Index multikey sur `symptomes`.

### Neo4j

| Recherche | Avant index | Après index |
|---|---:|---:|
| Médicament par nom | NodeByLabelScan : 307 DB Hits | NodeIndexSeek : 7 DB Hits |
| Médicament par identifiant | — | 5 DB Hits |

Autres mesures :

| Opération | DB Hits |
|---|---:|
| Parcours en profondeur 2 | 206 |
| Parcours en profondeur 3 | 883 |

**Conclusion :**

Les index réduisent considérablement le travail effectué par les moteurs de recherche.

Sur ces petits volumes, les temps d'exécution de quelques millisecondes sont trop sensibles au bruit de mesure. L'analyse privilégie donc les documents lus et les DB Hits plutôt que les durées.

## ⚠️ Limites du projet

- **Données synthétiques :** toutes les données sont fictives et générées aléatoirement. Elles ne possèdent aucune valeur médicale.
- **Application locale :** l'application ne dispose pas d'authentification. Elle ne doit pas être déployée publiquement dans sa configuration actuelle.
- **Communautés artificielles :** les communautés Louvain représentent uniquement la structure du réseau fictif.
- **Sources très connectées :** les sources sont exclues des recherches de chemins afin d'éviter que deux entités quelconques soient reliées artificiellement par une source commune.
- **Interactions symétriques :** elles sont stockées dans un seul sens, mais exploitées dans les deux sens.
- **Performances :** les mesures ont été effectuées sur une seule machine et avec un nombre limité d'essais. Elles constituent des ordres de grandeur et non des garanties.

## 📂 Structure du projet

```text
graphe-biomedical/
│
├── README.md
├── requirements.txt
│
├── data/
│   └── Jeux de données JSON fictifs
│
├── docs/
│   ├── modèles/
│   └── captures/
│       ├── app_relations.png
│       └── app_analyse.png
│
├── mongo/
│   ├── schemas.js
│   ├── requetes.js
│   └── performance.js
│
├── neo4j/
│   ├── requetes.cypher
│   └── performance.cypher
│
└── python/
    ├── generer_donnees.py
    ├── importer_mongodb.py
    ├── synchroniser_neo4j.py
    ├── algorithmes_graphes.py
    ├── validation.py
    └── app.py
```

## 👥 Équipe du projet

Projet réalisé dans le cadre d'un travail académique.

| Membre | |
|---|---|
| Mohammed MOUMINE | |
| Malak ATIFI | |
| Ikram HAJJAD | |

---

<p align="center">
  <strong>Graphe de connaissances biomédicales</strong>
  <br>
  MongoDB × Neo4j × Python × Streamlit
  <br><br>
  <sub>Projet académique — Données entièrement fictives — 2026</sub>
</p>
