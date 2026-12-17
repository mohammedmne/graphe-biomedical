\# Graphe de connaissances biomédicales



Projet \*\*MongoDB + Neo4j\*\* : explorer les relations entre maladies, symptômes, médicaments et interactions connues.



> \*\*Données entièrement fictives. Aucun diagnostic médical n'est produit.\*\*

> L'outil montre uniquement des relations documentées, avec leur source. Il ne remplace pas un avis médical.



\## Problématique



Comment explorer les relations entre maladies, symptômes, médicaments et interactions connues ?



\- \*\*MongoDB\*\* conserve les fiches documentaires, avec leurs sources (données riches et variables).

\- \*\*Neo4j\*\* exploite les relations : liens indirects, chemins explicables, algorithmes de graphes.



\## Architecture



```

Fichiers JSON ──► MongoDB ──► script Python (MERGE) ──► Neo4j ──► Interface Streamlit

&#x20;               (source de vérité)                   (relations, chemins)

```



MongoDB est la \*\*source de vérité\*\*. Neo4j est une projection des relations, que l'on peut reconstruire à tout moment avec le script de synchronisation, sans créer de doublons.



\## Modèles



\### MongoDB : 4 collections (1 000 documents)



| Collection | Documents | Contenu |

|---|---|---|

| `maladies` | 100 | identifiant, nom, catégorie, liste d'identifiants de symptômes (référence), source (imbriquée) |

| `symptomes` | 150 | identifiant, nom, zone du corps, source (imbriquée) |

| `medicaments` | 150 | identifiant, nom, classe, liste d'identifiants de maladies traitées (référence), source (imbriquée) |

| `interactions` | 600 | identifiant, deux médicaments, gravité, description, source (imbriquée) |



Chaque collection a un \*\*index unique\*\* sur son identifiant métier et un schéma de validation `$jsonSchema`.



\### Neo4j : 5 catégories de nœuds, 5 types de relations



| Nœud | Nombre |

|---|---|

| `Maladie` | 100 |

| `Symptome` | 150 |

| `Medicament` | 150 |

| `ClasseTherapeutique` | 20 |

| `Source` | 80 |

| \*\*Total\*\* | \*\*500\*\* |



| Relation | Sens | Nombre |

|---|---|---|

| `PROVOQUE` | Maladie → Symptome | voir `validation.py` |

| `TRAITE` | Medicament → Maladie | voir `validation.py` |

| `INTERAGIT\_AVEC` (propriété `gravite`) | Medicament → Medicament | 600 |

| `APPARTIENT\_A` | Medicament → ClasseTherapeutique | 150 |

| `DOCUMENTE\_PAR` (propriété `annee`) | Maladie, Symptome ou Medicament → Source | 400 |



Le total dépasse \*\*1 500 relations\*\*. Chaque nœud conserve l'identifiant métier de MongoDB, ce qui permet la synchronisation sans doublons grâce à `MERGE`. Il n'existe aucune relation de type diagnostic.



\## Prérequis



\- Python 3.10 ou plus (testé avec Python 3.13)

\- MongoDB Community Server, port 27017 (MongoDB Compass facultatif)

\- Neo4j Desktop avec une instance démarrée (état \*Running\*), port 7687 (testé avec la version 2026.11)



\## Installation



```bat

git clone https://github.com/mohammedmne/graphe-biomedical.git

cd graphe-biomedical

pip install -r requirements.txt

```



Le mot de passe Neo4j se donne par \*\*variable d'environnement\*\*, jamais dans un fichier du dépôt :



```bat

set NEO4J\_PASSWORD=votre\_mot\_de\_passe

```



\- Dans PowerShell : `$env:NEO4J\_PASSWORD="votre\_mot\_de\_passe"`

\- Si le nom d'utilisateur n'est pas `neo4j` : `set NEO4J\_USER=votre\_nom`

\- La variable ne vit que dans la fenêtre du terminal : à refaire si vous la fermez.



\## Exécution (dans l'ordre, depuis la racine du projet)



\*\*1. Générer les données fictives et les importer dans MongoDB\*\*



```bat

python python\\generer\_donnees.py

python python\\importer\_mongodb.py

```



La génération utilise une graine fixe (`random.seed(42)`) : tout le monde obtient les mêmes données.



\*\*2. Appliquer les schémas de validation\*\*



Dans MongoDB Compass, pour chacune des 4 collections : onglet \*\*Validation\*\*, \*\*Add rule\*\*, mode texte, coller le schéma correspondant de `mongo\\schemas.js`, puis \*\*Apply\*\*.



\*\*3. Synchroniser vers Neo4j\*\* (rejouable : les totaux restent identiques à chaque exécution)



```bat

python python\\synchroniser\_neo4j.py

```



\*\*4. Calculer les algorithmes de graphes\*\*



```bat

python python\\algorithmes\_graphes.py

```



\*\*5. Valider l'ensemble\*\* (volumes, intégrité, cohérence MongoDB ↔ Neo4j)



```bat

python python\\validation.py

```



\*\*6. Lancer l'interface interactive\*\*



```bat

python -m streamlit run python\\app.py

```



L'interface s'ouvre sur http://localhost:8501. Elle propose cinq onglets : tableau de bord, fiches (MongoDB), relations (Neo4j), chemin explicable (dessiné), analyse du réseau.



\## Aperçu de l'interface



Onglet \*\*Relations (Neo4j)\*\* : un médicament, sa classe, ses indications et ses interactions, avec la source de la fiche.



!\[Onglet Relations](docs/captures/app\_relations.png)



Onglet \*\*Analyse du réseau\*\* : les 10 médicaments les plus centraux (PageRank), avec leur degré et leur communauté Louvain.



!\[Onglet Analyse du réseau](docs/captures/app\_analyse.png)



\## Contenu du dépôt



```

graphe-biomedical/

├── README.md

├── requirements.txt

├── data/        jeux de données JSON (fictifs)

├── docs/        modèles, justifications, captures d'écran

├── mongo/       schemas.js, requetes.js, performance.js

├── neo4j/       requetes.cypher, performance.cypher

└── python/      generer\_donnees.py, importer\_mongodb.py, synchroniser\_neo4j.py,

&#x20;                algorithmes\_graphes.py, validation.py, app.py

```



\## Requêtes



\- \*\*MongoDB\*\* (`mongo/requetes.js`) : 8 requêtes, dont 3 pipelines d'agrégation (`$group`, `$unwind`, `$lookup`, `$facet`).

\- \*\*Neo4j\*\* (`neo4j/requetes.cypher`) : 10 requêtes Cypher, avec parcours de longueur variable (`\*1..3`), `shortestPath`, `OPTIONAL MATCH`, `WITH`, `UNWIND` et `collect`.



\## Algorithmes de graphes



Sur le réseau d'interactions entre médicaments (150 médicaments, 600 interactions, pondérées par la gravité) :



| Algorithme | Comparé à | Résultat |

|---|---|---|

| PageRank (centralité) | degré (nombre d'interactions) | corrélation de Spearman \*\*0,925\*\* ; \*\*5\*\* médicaments en commun sur les 10 premiers |

| Louvain (communautés) | classes thérapeutiques | \*\*10\*\* communautés (de 11 à 19 médicaments), modularité \*\*0,347\*\*, pureté \*\*0,2\*\* contre \*\*0,189\*\* pour des classes mélangées au hasard |



Lecture : PageRank suit de près le degré dans ce réseau aléatoire, mais départage les médicaments à degré égal grâce aux gravités. Les communautés de Louvain \*\*ne correspondent pas\*\* aux classes thérapeutiques, ce qui est attendu puisque les classes et les interactions ont été générées indépendamment.



\## Performances (avant / après index)



| Mesure | Avant index | Après index |

|---|---|---|

| MongoDB, interactions graves d'un médicament (index composés `medicament\_a`+`gravite` et `medicament\_b`+`gravite`) | `COLLSCAN`, \*\*600\*\* fiches lues | `OR` de deux `IXSCAN`, \*\*4\*\* fiches lues |

| MongoDB, maladies liées à un symptôme (index multikey sur `symptomes`) | `COLLSCAN`, \*\*100\*\* fiches lues | `IXSCAN`, \*\*1\*\* fiche lue |

| Neo4j, recherche d'un médicament par nom (index sur `Medicament.nom`) | `NodeByLabelScan`, \*\*307\*\* DB Hits | `NodeIndexSeek`, \*\*7\*\* DB Hits |



Autres mesures Neo4j : recherche par identifiant (index issu de la contrainte d'unicité) : \*\*5\*\* DB Hits ; parcours à partir d'un médicament : \*\*206\*\* DB Hits en profondeur 2, \*\*883\*\* en profondeur 3.



Sur ces petits volumes, les durées mesurées (quelques millisecondes) relèvent du bruit de mesure. On compare donc le \*\*travail effectué\*\* (fiches lues, DB Hits), pas le temps.



\## Limites



\- Données \*\*synthétiques et aléatoires\*\* : aucun résultat n'a de valeur médicale.

\- Application \*\*locale\*\*, sans authentification des utilisateurs : ne pas la mettre en ligne telle quelle.

\- La modularité de Louvain (0,347) est probablement proche de celle d'un graphe aléatoire de même taille : les communautés décrivent la structure du réseau fictif, pas une réalité médicale.

\- Les sources sont des nœuds très connectés : on les exclut des recherches de chemins, sinon deux entités quelconques seraient reliées par une source commune.

\- Les interactions sont stockées dans un sens mais lues dans les deux, car une interaction est symétrique.

\- Mesures de performance faites sur une seule machine, avec quelques essais : elles donnent un ordre de grandeur, pas une garantie.



\## Équipe



\- Mohammed MOUMINE

\- Malak ATIFI

\- Ikram HAJJAD



