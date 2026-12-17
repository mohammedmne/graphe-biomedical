// Etape 9 : mesures explain avant / apres index (a lancer dans mongosh, base biomedical)
function stats(e) { const s = e.executionStats; printjson({ nReturned: s.nReturned, docsExamined: s.totalDocsExamined, keysExamined: s.totalKeysExamined, ms: s.executionTimeMillis }); printjson(e.queryPlanner.winningPlan); }

// AVANT index
stats(db.interactions.find({ gravite: 'elevee', $or: [ { medicament_a: 'MED001' }, { medicament_b: 'MED001' } ] }).explain('executionStats'))
stats(db.maladies.find({ symptomes: 'SYM010' }).explain('executionStats'))

// Creation des index
db.interactions.createIndex({ medicament_a: 1, gravite: 1 })
db.interactions.createIndex({ medicament_b: 1, gravite: 1 })
db.maladies.createIndex({ symptomes: 1 })

// APRES index : relancer les deux memes requetes stats(...) ci-dessus
