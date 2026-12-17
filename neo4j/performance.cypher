//B1 : recherche par nom, AVANT puis APRÈS index

PROFILE MATCH (m:Medicament {nom: 'Medicament 77'}) RETURN m


//Création de l’index :

CREATE INDEX medicament_nom IF NOT EXISTS FOR (m:Medicament) ON (m.nom)


//B2 : un index déjà présent grâce à la contrainte

PROFILE MATCH (m:Maladie {maladie_id: 'MAL001'}) RETURN m


//B3 : coût d’un parcours de longueur variable


PROFILE MATCH p = (a:Medicament {medicament_id: 'MED001'})-[:INTERAGIT_AVEC*1..2]-(b:Medicament) RETURN count(DISTINCT b)


PROFILE MATCH p = (a:Medicament {medicament_id: 'MED001'})-[:INTERAGIT_AVEC*1..3]-(b:Medicament) RETURN count(DISTINCT b)