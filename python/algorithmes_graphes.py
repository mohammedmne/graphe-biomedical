# Algorithmes de graphes sur le reseau d'interactions entre medicaments
import os
import random
import networkx as nx
from scipy.stats import spearmanr
from neo4j import GraphDatabase

NEO4J_URI = 'bolt://localhost:7687'
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', '')
POIDS = {'faible': 1, 'moderee': 2, 'elevee': 3}


def charger_graphe(session):
    # construit le graphe NetworkX a partir de Neo4j
    G = nx.Graph()
    classes = {}
    requete_noeuds = ('MATCH (m:Medicament) '
                      'OPTIONAL MATCH (m)-[:APPARTIENT_A]->(c:ClasseTherapeutique) '
                      'RETURN m.medicament_id AS id, m.nom AS nom, c.classe_id AS classe')
    for r in session.run(requete_noeuds):
        G.add_node(r['id'], nom=r['nom'])
        classes[r['id']] = r['classe']
    requete_liens = ('MATCH (a:Medicament)-[i:INTERAGIT_AVEC]->(b:Medicament) '
                     'RETURN a.medicament_id AS a, b.medicament_id AS b, i.gravite AS gravite')
    for r in session.run(requete_liens):
        G.add_edge(r['a'], r['b'], weight=POIDS.get(r['gravite'], 1))
    return G, classes


def centralite(G):
    # Algorithme 1 : PageRank compare au degre
    degre = dict(G.degree())
    pagerank = nx.pagerank(G, weight='weight')
    ids = list(G.nodes())
    rho, _ = spearmanr([degre[n] for n in ids], [pagerank[n] for n in ids])
    top_degre = sorted(ids, key=lambda n: -degre[n])[:10]
    top_pr = sorted(ids, key=lambda n: -pagerank[n])[:10]
    commun = set(top_degre) & set(top_pr)
    return degre, pagerank, rho, top_degre, top_pr, commun


def purete(comms, classes):
    # part des medicaments qui ont la classe majoritaire de leur communaute
    total = 0
    for c in comms:
        compte = {}
        for n in c:
            compte[classes.get(n)] = compte.get(classes.get(n), 0) + 1
        total += max(compte.values())
    return total / sum(len(c) for c in comms)


def communautes(G, classes):
    # Algorithme 2 : Louvain compare aux classes therapeutiques
    comms = nx.community.louvain_communities(G, weight='weight', seed=42)
    modularite = nx.community.modularity(G, comms, weight='weight')
    p = purete(comms, classes)
    # reference : meme calcul avec des classes melangees au hasard
    random.seed(1)
    ids = list(classes.keys())
    valeurs = list(classes.values())
    total = 0
    for _ in range(20):
        random.shuffle(valeurs)
        total += purete(comms, dict(zip(ids, valeurs)))
    return comms, modularite, p, total / 20


def ecrire(session, degre, pagerank, comms):
    # enregistre les scores dans Neo4j (rejouable)
    lignes = []
    for num, c in enumerate(comms):
        for n in c:
            lignes.append({'id': n, 'degre': degre[n], 'pagerank': pagerank[n], 'communaute': num})
    session.run('UNWIND $rows AS row MATCH (m:Medicament {medicament_id: row.id}) '
                'SET m.degre = row.degre, m.pagerank = row.pagerank, m.communaute = row.communaute',
                rows=lignes)


def main():
    if not NEO4J_PASSWORD:
        raise SystemExit('Mot de passe manquant : $env:NEO4J_PASSWORD=... (etape 3)')
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    with driver.session() as s:
        G, classes = charger_graphe(s)
        print('Graphe :', G.number_of_nodes(), 'medicaments,', G.number_of_edges(), 'interactions')

        degre, pagerank, rho, top_degre, top_pr, commun = centralite(G)
        print('--- Algorithme 1 : centralite ---')
        print('Top 5 PageRank :')
        for n in top_pr[:5]:
            print(' ', n, G.nodes[n]['nom'], 'pagerank =', round(pagerank[n], 5), 'degre =', degre[n])
        print('Top 5 degre :')
        for n in top_degre[:5]:
            print(' ', n, G.nodes[n]['nom'], 'degre =', degre[n], 'pagerank =', round(pagerank[n], 5))
        print('Correlation de Spearman degre / PageRank :', round(rho, 3))
        print('Medicaments communs aux deux top 10 :', len(commun), 'sur 10')

        comms, modularite, p, base = communautes(G, classes)
        print('--- Algorithme 2 : communautes (Louvain) ---')
        print('Nombre de communautes :', len(comms))
        print('Tailles :', sorted([len(c) for c in comms], reverse=True))
        print('Modularite :', round(modularite, 3))
        print('Purete par rapport aux classes :', round(p, 3), '(reference au hasard :', round(base, 3), ')')

        ecrire(s, degre, pagerank, comms)
        print('Scores ecrits dans Neo4j (degre, pagerank, communaute)')
    driver.close()


if __name__ == '__main__':
    main()