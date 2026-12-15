//Question : quels symptômes sont associés à MAL001, et quelle source le documente ?

MATCH (m:Maladie {maladie_id: 'MAL001'})-[:PROVOQUE]->(s:Symptome)
OPTIONAL MATCH (m)-[d:DOCUMENTE_PAR]->(src:Source)
RETURN m.nom AS maladie, collect(DISTINCT s.nom) AS symptomes, src.titre AS source, d.annee AS annee


//Question : quelles paires de maladies ont le plus de symptômes en commun ?

MATCH (a:Maladie)-[:PROVOQUE]->(s:Symptome)<-[:PROVOQUE]-(b:Maladie)
WHERE a.maladie_id < b.maladie_id
WITH a, b, collect(s.nom) AS communs
RETURN a.maladie_id AS maladie_a, b.maladie_id AS maladie_b, size(communs) AS nb_communs, communs
ORDER BY nb_communs DESC
LIMIT 10


//Question : quels symptômes deux maladies données ont-elles en commun ?

MATCH (a:Maladie {maladie_id: 'MAL050'})-[:PROVOQUE]->(s:Symptome)<-[:PROVOQUE]-(b:Maladie {maladie_id: 'MAL058'})
RETURN a.nom AS maladie_a, b.nom AS maladie_b, s.symptome_id AS id_symptome, s.nom AS symptome

//Quels médicaments sont indiqués pour une maladie donnée, et à quelle classe appartient chacun ?

MATCH (med:Medicament)-[:TRAITE]->(m:Maladie {maladie_id: 'MAL001'})
OPTIONAL MATCH (med)-[:APPARTIENT_A]->(c:ClasseTherapeutique)
RETURN med.nom AS medicament, c.nom AS classe
ORDER BY medicament

//Question : parmi les médicaments indiqués pour une même maladie, lesquels ont une interaction de gravité élevée ?

MATCH (a:Medicament)-[:TRAITE]->(m:Maladie)<-[:TRAITE]-(b:Medicament)
WHERE a.medicament_id < b.medicament_id
MATCH (a)-[i:INTERAGIT_AVEC]-(b)
WHERE i.gravite = 'elevee'
RETURN m.nom AS maladie, a.nom AS medicament_a, b.nom AS medicament_b, i.gravite AS gravite, i.source_id AS source
LIMIT 15


//Question : à partir de MED001, quels médicaments rencontre-t-on en suivant des interactions, et à quelle distance ?


MATCH p = (a:Medicament {medicament_id: 'MED001'})-[:INTERAGIT_AVEC*1..3]-(b:Medicament)
WHERE a <> b
RETURN b.medicament_id AS medicament, min(length(p)) AS distance
ORDER BY distance, medicament
LIMIT 20


//Question : par quel chemin deux médicaments sont-ils reliés ?


MATCH p = shortestPath((a:Medicament {medicament_id: 'MED001'})-[:INTERAGIT_AVEC|TRAITE*..6]-(b:Medicament {medicament_id: 'MED150'}))
RETURN p, length(p) AS sauts,
       [n IN nodes(p) | coalesce(n.nom, n.titre)] AS etapes,
       [r IN relationships(p) | type(r)] AS relations


//Question : pour les maladies où MED001 est indiqué, quels symptômes sont documentés ?


MATCH (med:Medicament {medicament_id: 'MED001'})-[:TRAITE]->(m:Maladie)-[:PROVOQUE]->(s:Symptome)
RETURN med.nom AS medicament, m.nom AS maladie, collect(s.nom) AS symptomes_documentes



//Question : pour une liste de médicaments, combien d'interactions chacun a-t-il, et de quelles gravités ?


UNWIND ['MED001', 'MED002', 'MED003'] AS id
MATCH (m:Medicament {medicament_id: id})
OPTIONAL MATCH (m)-[i:INTERAGIT_AVEC]-()
WITH m, count(i) AS nb_interactions, collect(i.gravite) AS gravites
RETURN m.nom AS medicament, nb_interactions, gravites


//Question : quels médicaments ont le plus d'interactions, et combien sont graves ?


MATCH (m:Medicament)-[i:INTERAGIT_AVEC]-()
WITH m, count(i) AS nb, sum(CASE WHEN i.gravite = 'elevee' THEN 1 ELSE 0 END) AS nb_graves
RETURN m.medicament_id AS id, m.nom AS medicament, nb, nb_graves
ORDER BY nb DESC
LIMIT 10
