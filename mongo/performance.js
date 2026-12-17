//mesures AVANT index


//Requête R4 (interactions graves d’un médicament) :

stats(db.interactions.find({ gravite: 'elevee', $or: [ { medicament_a: 'MED001' }, { medicament_b: 'MED001' } ] }).explain('executionStats'))


//Requête R2 (maladies liées à un symptôme) :


stats(db.maladies.find({ symptomes: 'SYM010' }).explain('executionStats'))


//créer les index

//Pour R4, un index composé (deux champs ensemble). Comme la requête cherche le médicament en position A ou B, il faut un index par branche du $or :

db.interactions.createIndex({ medicament_a: 1, gravite: 1 })

db.interactions.createIndex({ medicament_b: 1, gravite: 1 })

//Pour R2, un index sur un champ qui contient une liste (MongoDB en fait un index « multikey » : une entrée par symptôme) :

db.maladies.createIndex({ symptomes: 1 })
