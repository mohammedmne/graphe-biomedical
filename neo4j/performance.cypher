// B1 AVANT index : NodeByLabelScan, 307 DB Hits
PROFILE MATCH (m:Medicament {nom: 'Medicament 77'}) RETURN m

// Creation de l'index
CREATE INDEX medicament_nom IF NOT EXISTS FOR (m:Medicament) ON (m.nom)
CALL db.awaitIndexes()

// B1 APRES index : NodeIndexSeek, 7 DB Hits
PROFILE MATCH (m:Medicament {nom: 'Medicament 77'}) RETURN m

// B2 : index issu de la contrainte, 5 DB Hits
PROFILE MATCH (m:Maladie {maladie_id: 'MAL001'}) RETURN m

// B3 : cout d'un parcours (206 puis 883 DB Hits)
PROFILE MATCH p = (a:Medicament {medicament_id: 'MED001'})-[:INTERAGIT_AVEC*1..2]-(b:Medicament) RETURN count(DISTINCT b)
PROFILE MATCH p = (a:Medicament {medicament_id: 'MED001'})-[:INTERAGIT_AVEC*1..3]-(b:Medicament) RETURN count(DISTINCT b)
