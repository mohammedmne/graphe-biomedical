# Validation du projet : volumes, integrite, coherence MongoDB <-> Neo4j
import os
from pymongo import MongoClient
from neo4j import GraphDatabase

NEO4J_URI = 'bolt://localhost:7687'
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', '')
LABELS_ATTENDUS = {'Maladie', 'Symptome', 'Medicament', 'ClasseTherapeutique', 'Source'}
RELATIONS_ATTENDUES = {'PROVOQUE', 'TRAITE', 'INTERAGIT_AVEC', 'APPARTIENT_A', 'DOCUMENTE_PAR'}

resultats = []


def verifier(nom, condition, detail=''):
    resultats.append(bool(condition))
    print('[OK]    ' if condition else '[ECHEC] ', nom, detail)


def main():
    if not NEO4J_PASSWORD:
        raise SystemExit('Mot de passe manquant : set NEO4J_PASSWORD=... dans le terminal')
    db = MongoClient('mongodb://localhost:27017')['biomedical']
    maladies = list(db.maladies.find({}, {'_id': 0}))
    symptomes = list(db.symptomes.find({}, {'_id': 0}))
    medicaments = list(db.medicaments.find({}, {'_id': 0}))
    interactions = list(db.interactions.find({}, {'_id': 0}))
    total_docs = len(maladies) + len(symptomes) + len(medicaments) + len(interactions)

    print('--- 1. MongoDB : volume et structure ---')
    verifier('4 collections presentes',
             {'maladies', 'symptomes', 'medicaments', 'interactions'} <= set(db.list_collection_names()))
    verifier('Au moins 1000 documents', total_docs >= 1000, '(' + str(total_docs) + ')')
    for coll, cle in [('maladies', 'maladie_id'), ('symptomes', 'symptome_id'),
                      ('medicaments', 'medicament_id'), ('interactions', 'interaction_id')]:
        uniques = [i for i in db[coll].index_information().values() if i.get('unique') and i['key'] == [(cle, 1)]]
        verifier('Index unique sur ' + coll + '.' + cle, len(uniques) == 1)
        options = next(db.list_collections(filter={'name': coll}))['options']
        verifier('Schema de validation sur ' + coll, 'validator' in options)

    print('--- 2. MongoDB : integrite des references ---')
    ids_sym = {s['symptome_id'] for s in symptomes}
    ids_mal = {m['maladie_id'] for m in maladies}
    ids_med = {m['medicament_id'] for m in medicaments}
    verifier('Symptomes cites par les maladies existent',
             all(x in ids_sym for m in maladies for x in m['symptomes']))
    verifier('Maladies citees par les medicaments existent',
             all(x in ids_mal for m in medicaments for x in m['traite']))
    verifier('Medicaments des interactions existent',
             all(i['medicament_a'] in ids_med and i['medicament_b'] in ids_med for i in interactions))
    verifier('Aucune auto-interaction', all(i['medicament_a'] != i['medicament_b'] for i in interactions))
    paires = {frozenset((i['medicament_a'], i['medicament_b'])) for i in interactions}
    verifier('Aucune paire dupliquee', len(paires) == len(interactions))

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    with driver.session() as s:
        labels = {r['label']: r['nb'] for r in s.run('MATCH (n) RETURN labels(n)[0] AS label, count(*) AS nb')}
        rels = {r['type']: r['nb'] for r in s.run('MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS nb')}
        total_noeuds = sum(labels.values())
        total_rels = sum(rels.values())

        print('--- 3. Neo4j : volume et modele ---')
        verifier('Au moins 500 noeuds', total_noeuds >= 500, '(' + str(total_noeuds) + ')')
        verifier('Au moins 1500 relations', total_rels >= 1500, '(' + str(total_rels) + ')')
        verifier('5 categories de noeuds', set(labels) == LABELS_ATTENDUS, str(sorted(labels)))
        verifier('5 types de relations, aucun type de diagnostic', set(rels) == RELATIONS_ATTENDUES, str(sorted(rels)))
        nb_contraintes = s.run('SHOW CONSTRAINTS YIELD name RETURN count(name) AS nb').single()['nb']
        verifier('Au moins 5 contraintes d unicite', nb_contraintes >= 5, '(' + str(nb_contraintes) + ')')
        doublons = s.run('MATCH (m:Maladie) WITH m.maladie_id AS id, count(*) AS nb WHERE nb > 1 '
                         'RETURN count(*) AS d').single()['d']
        verifier('Aucune maladie en double dans Neo4j', doublons == 0)

        print('--- 4. Coherence MongoDB <-> Neo4j ---')
        sources = {d['source']['source_id'] for d in maladies + symptomes + medicaments + interactions}
        classes = {m['classe'] for m in medicaments}
        verifier('Noeuds Maladie = fiches maladies', labels.get('Maladie') == len(maladies))
        verifier('Noeuds Symptome = fiches symptomes', labels.get('Symptome') == len(symptomes))
        verifier('Noeuds Medicament = fiches medicaments', labels.get('Medicament') == len(medicaments))
        verifier('Noeuds ClasseTherapeutique = classes distinctes', labels.get('ClasseTherapeutique') == len(classes))
        verifier('Noeuds Source = sources distinctes', labels.get('Source') == len(sources))
        verifier('PROVOQUE = liens maladie-symptome des fiches',
                 rels.get('PROVOQUE') == sum(len(set(m['symptomes'])) for m in maladies))
        verifier('TRAITE = liens medicament-maladie des fiches',
                 rels.get('TRAITE') == sum(len(set(m['traite'])) for m in medicaments))
        verifier('APPARTIENT_A = un lien par medicament', rels.get('APPARTIENT_A') == len(medicaments))
        verifier('INTERAGIT_AVEC = une relation par interaction', rels.get('INTERAGIT_AVEC') == len(interactions))
        verifier('DOCUMENTE_PAR = maladies + symptomes + medicaments',
                 rels.get('DOCUMENTE_PAR') == len(maladies) + len(symptomes) + len(medicaments))
    driver.close()

    print('Bilan :', sum(resultats), 'verifications reussies sur', len(resultats))


if __name__ == '__main__':
    main()