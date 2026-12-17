# Interface Streamlit : MongoDB (fiches) + Neo4j (relations et chemins)
import os
import pandas as pd
import streamlit as st
from pymongo import MongoClient
from neo4j import GraphDatabase

st.set_page_config(page_title='Graphe biomedical', layout='wide')

MONGO_URI = 'mongodb://localhost:27017'
NEO4J_URI = 'bolt://localhost:7687'
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', '')


@st.cache_resource
def connexions():
    db = MongoClient(MONGO_URI)['biomedical']
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    return db, driver


def cypher(requete, **params):
    # lance une requete Cypher et renvoie une liste de dictionnaires
    _, driver = connexions()
    with driver.session() as s:
        return [r.data() for r in s.run(requete, **params)]


def q(texte):
    # met un texte entre guillemets (format DOT du dessin du chemin)
    return '"' + str(texte) + '"'


st.title('Graphe de connaissances biomedicales')
st.warning('Donnees entierement fictives. Cet outil explore des relations documentees : '
           'il ne produit aucun diagnostic et ne remplace pas un avis medical.')

if not NEO4J_PASSWORD:
    st.error('Mot de passe Neo4j manquant : tapez set NEO4J_PASSWORD=... dans le terminal, puis relancez.')
    st.stop()

db, _ = connexions()
try:
    db.command('ping')
    cypher('RETURN 1 AS ok')
except Exception as erreur:
    st.error('Connexion impossible (MongoDB lance ? Neo4j en Running ? mot de passe correct ?) : ' + str(erreur))
    st.stop()

meds = [m['medicament_id'] for m in db.medicaments.find({}, {'medicament_id': 1, '_id': 0}).sort('medicament_id', 1)]

onglets = st.tabs(['Tableau de bord', 'Fiches (MongoDB)', 'Relations (Neo4j)', 'Chemin explicable', 'Analyse du reseau'])

# ---------- 1. TABLEAU DE BORD ----------
with onglets[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Maladies', db.maladies.count_documents({}))
    c2.metric('Symptomes', db.symptomes.count_documents({}))
    c3.metric('Medicaments', db.medicaments.count_documents({}))
    c4.metric('Interactions', db.interactions.count_documents({}))
    nb_noeuds = cypher('MATCH (n) RETURN count(n) AS nb')[0]['nb']
    nb_relations = cypher('MATCH ()-[r]->() RETURN count(r) AS nb')[0]['nb']
    st.write('Graphe Neo4j :', nb_noeuds, 'noeuds et', nb_relations, 'relations')

    gauche, droite = st.columns(2)
    par_categorie = list(db.maladies.aggregate([
        {'$group': {'_id': '$categorie', 'nb': {'$sum': 1}}},
        {'$sort': {'nb': -1}}]))
    gauche.subheader('Maladies par categorie (MongoDB)')
    gauche.bar_chart(pd.DataFrame(par_categorie).set_index('_id'))
    par_gravite = list(db.interactions.aggregate([
        {'$group': {'_id': '$gravite', 'nb': {'$sum': 1}}},
        {'$sort': {'nb': -1}}]))
    droite.subheader('Interactions par gravite (MongoDB)')
    droite.bar_chart(pd.DataFrame(par_gravite).set_index('_id'))

# ---------- 2. FICHES MONGODB ----------
with onglets[1]:
    type_fiche = st.radio('Type de fiche', ['Maladie', 'Medicament', 'Symptome'], horizontal=True)
    collection, cle = {'Maladie': ('maladies', 'maladie_id'),
                       'Medicament': ('medicaments', 'medicament_id'),
                       'Symptome': ('symptomes', 'symptome_id')}[type_fiche]
    fiches = list(db[collection].find({}, {'_id': 0}).sort(cle, 1))
    par_id = {f[cle]: f for f in fiches}
    choix = st.selectbox('Fiche', list(par_id.keys()), format_func=lambda i: i + ' - ' + par_id[i]['nom'])
    fiche = par_id[choix]
    st.json(fiche)
    source = fiche['source']
    st.info('Source : ' + source['titre'] + ' (' + str(source['annee']) + ')')

# ---------- 3. RELATIONS NEO4J ----------
with onglets[2]:
    med = st.selectbox('Medicament', meds, key='rel_med')
    fiche_med = db.medicaments.find_one({'medicament_id': med}, {'_id': 0})
    st.write('Nom :', fiche_med['nom'], '| Source :', fiche_med['source']['titre'])
    classe = cypher('MATCH (m:Medicament {medicament_id: $id})-[:APPARTIENT_A]->(c:ClasseTherapeutique) '
                    'RETURN c.nom AS classe', id=med)
    if classe:
        st.write('Classe therapeutique :', classe[0]['classe'])

    st.subheader('Maladies pour lesquelles il est indique')
    indications = cypher('MATCH (m:Medicament {medicament_id: $id})-[:TRAITE]->(d:Maladie) '
                         'RETURN d.maladie_id AS maladie, d.nom AS nom, d.categorie AS categorie '
                         'ORDER BY maladie', id=med)
    st.dataframe(pd.DataFrame(indications))

    st.subheader('Interactions connues')
    gravites = st.multiselect('Gravites a afficher', ['faible', 'moderee', 'elevee'],
                              default=['faible', 'moderee', 'elevee'])
    interactions = cypher('MATCH (m:Medicament {medicament_id: $id})-[i:INTERAGIT_AVEC]-(o:Medicament) '
                          'WHERE i.gravite IN $g '
                          'RETURN o.medicament_id AS autre_medicament, o.nom AS nom, '
                          'i.gravite AS gravite, i.source_id AS source '
                          'ORDER BY gravite, autre_medicament', id=med, g=gravites)
    st.write(len(interactions), 'interaction(s)')
    st.dataframe(pd.DataFrame(interactions))

# ---------- 4. CHEMIN EXPLICABLE ----------
with onglets[3]:
    st.write('Chemin le plus court entre deux medicaments, en suivant les interactions '
             'et les indications. Les sources sont exclues du parcours : sinon tout serait relie a tout.')
    col_a, col_b, col_c = st.columns(3)
    depart = col_a.selectbox('Medicament de depart', meds, key='ch_a')
    arrivee = col_b.selectbox('Medicament darrivee', meds, index=len(meds) - 1, key='ch_b')
    max_sauts = col_c.slider('Longueur maximale (sauts)', 1, 6, 4)

    if depart == arrivee:
        st.info('Choisissez deux medicaments differents.')
    else:
        requete = ('MATCH p = shortestPath((a:Medicament {medicament_id: $a})'
                   '-[:INTERAGIT_AVEC|TRAITE*..' + str(int(max_sauts)) + ']-'
                   '(b:Medicament {medicament_id: $b})) '
                   'RETURN [n IN nodes(p) | {id: coalesce(n.medicament_id, n.maladie_id), '
                   'nom: n.nom, etiquette: labels(n)[0]}] AS noeuds, '
                   '[r IN relationships(p) | {relation: type(r), gravite: r.gravite, source: r.source_id}] AS rels')
        resultat = cypher(requete, a=depart, b=arrivee)
        if not resultat:
            st.info('Aucun chemin de cette longueur. Essayez une longueur maximale plus grande.')
        else:
            noeuds = resultat[0]['noeuds']
            rels = resultat[0]['rels']
            st.success('Chemin de ' + str(len(rels)) + ' saut(s)')

            dot = 'graph G { rankdir=LR; node [shape=box, style=filled];'
            for n in noeuds:
                couleur = 'lightblue' if n['etiquette'] == 'Medicament' else 'lightgreen'
                dot += ' ' + q(n['id']) + ' [label=' + q(n['id'] + ': ' + n['nom']) + ', fillcolor=' + couleur + '];'
            for i, r in enumerate(rels):
                dot += ' ' + q(noeuds[i]['id']) + ' -- ' + q(noeuds[i + 1]['id']) + ' [label=' + q(r['relation']) + '];'
            dot += ' }'
            st.graphviz_chart(dot)

            lignes = []
            for i, r in enumerate(rels):
                lignes.append({'de': noeuds[i]['id'], 'relation': r['relation'],
                               'vers': noeuds[i + 1]['id'], 'gravite': r['gravite'], 'source': r['source']})
            st.dataframe(pd.DataFrame(lignes))

# ---------- 5. ANALYSE DU RESEAU ----------
with onglets[4]:
    st.caption('Scores calcules a letape 8 (PageRank et Louvain) et ranges dans Neo4j.')
    top = cypher('MATCH (m:Medicament) WHERE m.pagerank IS NOT NULL '
                 'RETURN m.medicament_id AS id, m.nom AS nom, m.pagerank AS pagerank, '
                 'm.degre AS degre, m.communaute AS communaute '
                 'ORDER BY pagerank DESC LIMIT 10')
    if top:
        st.subheader('10 medicaments les plus centraux (PageRank)')
        st.dataframe(pd.DataFrame(top))
        communautes = cypher('MATCH (m:Medicament) WHERE m.communaute IS NOT NULL '
                             'RETURN m.communaute AS communaute, count(*) AS taille ORDER BY communaute')
        st.subheader('Taille des communautes (Louvain)')
        st.bar_chart(pd.DataFrame(communautes).set_index('communaute'))
        st.caption('Donnees synthetiques : ces groupes decrivent la structure du reseau fictif, pas une realite medicale.')
    else:
        st.info('Aucun score trouve : lancez dabord le programme algorithmes_graphes.py (etape 8).')