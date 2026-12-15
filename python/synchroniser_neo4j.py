# Synchronise MongoDB -> Neo4j (rejouable, sans doublons grace a MERGE)
import os
from pymongo import MongoClient
from neo4j import GraphDatabase

MONGO_URI = 'mongodb://localhost:27017'
NEO4J_URI = 'bolt://localhost:7687'
NEO4J_USER = os.environ.get('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD', '')

# Contraintes d'unicite cote Neo4j (elles creent aussi un index)
CONTRAINTES = [
    'CREATE CONSTRAINT maladie_id IF NOT EXISTS FOR (n:Maladie) REQUIRE n.maladie_id IS UNIQUE',
    'CREATE CONSTRAINT symptome_id IF NOT EXISTS FOR (n:Symptome) REQUIRE n.symptome_id IS UNIQUE',
    'CREATE CONSTRAINT medicament_id IF NOT EXISTS FOR (n:Medicament) REQUIRE n.medicament_id IS UNIQUE',
    'CREATE CONSTRAINT classe_id IF NOT EXISTS FOR (n:ClasseTherapeutique) REQUIRE n.classe_id IS UNIQUE',
    'CREATE CONSTRAINT source_id IF NOT EXISTS FOR (n:Source) REQUIRE n.source_id IS UNIQUE',
]


def envoyer(session, requete, lignes, taille=500):
    # envoie les donnees a Neo4j par paquets de 500
    for i in range(0, len(lignes), taille):
        session.run(requete, rows=lignes[i:i + taille])


def main():
    if not NEO4J_PASSWORD:
        raise SystemExit('Mot de passe manquant : faites set NEO4J_PASSWORD=... (etape 4)')

    db = MongoClient(MONGO_URI)['biomedical']
    maladies = list(db.maladies.find({}, {'_id': 0}))
    symptomes = list(db.symptomes.find({}, {'_id': 0}))
    medicaments = list(db.medicaments.find({}, {'_id': 0}))
    interactions = list(db.interactions.find({}, {'_id': 0}))
    print('Lu dans MongoDB :', len(maladies), 'maladies,', len(symptomes), 'symptomes,',
          len(medicaments), 'medicaments,', len(interactions), 'interactions')

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    with driver.session() as s:
        for c in CONTRAINTES:
            s.run(c)

        # ---------- NOEUDS ----------
        sources = {}
        for d in maladies + symptomes + medicaments + interactions:
            sources[d['source']['source_id']] = d['source']['titre']
        envoyer(s, 'UNWIND $rows AS row MERGE (n:Source {source_id: row.source_id}) SET n.titre = row.titre',
                [{'source_id': k, 'titre': v} for k, v in sources.items()])

        envoyer(s, 'UNWIND $rows AS row MERGE (n:Maladie {maladie_id: row.maladie_id}) SET n.nom = row.nom, n.categorie = row.categorie',
                maladies)
        envoyer(s, 'UNWIND $rows AS row MERGE (n:Symptome {symptome_id: row.symptome_id}) SET n.nom = row.nom, n.zone_corps = row.zone_corps',
                symptomes)
        envoyer(s, 'UNWIND $rows AS row MERGE (n:Medicament {medicament_id: row.medicament_id}) SET n.nom = row.nom',
                medicaments)

        classes = sorted({m['classe'] for m in medicaments})
        envoyer(s, 'UNWIND $rows AS row MERGE (n:ClasseTherapeutique {classe_id: row.classe_id}) SET n.nom = row.nom',
                [{'classe_id': c, 'nom': 'Classe ' + c} for c in classes])

        # ---------- RELATIONS ----------
        # PROVOQUE : Maladie -> Symptome
        envoyer(s, 'UNWIND $rows AS row MATCH (a:Maladie {maladie_id: row.a}) MATCH (b:Symptome {symptome_id: row.b}) MERGE (a)-[:PROVOQUE]->(b)',
                [{'a': m['maladie_id'], 'b': sid} for m in maladies for sid in m['symptomes']])

        # TRAITE : Medicament -> Maladie
        envoyer(s, 'UNWIND $rows AS row MATCH (a:Medicament {medicament_id: row.a}) MATCH (b:Maladie {maladie_id: row.b}) MERGE (a)-[:TRAITE]->(b)',
                [{'a': m['medicament_id'], 'b': mid} for m in medicaments for mid in m['traite']])

        # APPARTIENT_A : Medicament -> ClasseTherapeutique
        envoyer(s, 'UNWIND $rows AS row MATCH (a:Medicament {medicament_id: row.a}) MATCH (b:ClasseTherapeutique {classe_id: row.b}) MERGE (a)-[:APPARTIENT_A]->(b)',
                [{'a': m['medicament_id'], 'b': m['classe']} for m in medicaments])

        # INTERAGIT_AVEC : Medicament -> Medicament (avec gravite)
        envoyer(s, 'UNWIND $rows AS row MATCH (a:Medicament {medicament_id: row.a}) MATCH (b:Medicament {medicament_id: row.b}) MERGE (a)-[r:INTERAGIT_AVEC {interaction_id: row.interaction_id}]->(b) SET r.gravite = row.gravite, r.source_id = row.source_id',
                [{'a': i['medicament_a'], 'b': i['medicament_b'], 'gravite': i['gravite'],
                  'interaction_id': i['interaction_id'], 'source_id': i['source']['source_id']}
                 for i in interactions])

        # DOCUMENTE_PAR : (Maladie | Symptome | Medicament) -> Source
        for label, cle, docs in [('Maladie', 'maladie_id', maladies),
                                 ('Symptome', 'symptome_id', symptomes),
                                 ('Medicament', 'medicament_id', medicaments)]:
            requete = ('UNWIND $rows AS row MATCH (a:' + label + ' {' + cle + ': row.a}) '
                       'MATCH (b:Source {source_id: row.b}) '
                       'MERGE (a)-[r:DOCUMENTE_PAR]->(b) SET r.annee = row.annee')
            envoyer(s, requete,
                    [{'a': d[cle], 'b': d['source']['source_id'], 'annee': d['source']['annee']} for d in docs])

        # ---------- BILAN ----------
        print('--- Noeuds ---')
        total_n = 0
        for ligne in s.run('MATCH (n) RETURN labels(n)[0] AS label, count(*) AS nb ORDER BY label'):
            print(ligne['label'], ligne['nb'])
            total_n += ligne['nb']
        print('Total noeuds :', total_n)
        print('--- Relations ---')
        total_r = 0
        for ligne in s.run('MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS nb ORDER BY type'):
            print(ligne['type'], ligne['nb'])
            total_r += ligne['nb']
        print('Total relations :', total_r)
    driver.close()


if __name__ == '__main__':
    main()