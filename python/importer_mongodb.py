# Importe data/*.json dans MongoDB et cree les index uniques (rejouable)
import json
import os
from pymongo import MongoClient

db = MongoClient('mongodb://localhost:27017')['biomedical']

for coll, cle in [('maladies', 'maladie_id'), ('symptomes', 'symptome_id'),
                  ('medicaments', 'medicament_id'), ('interactions', 'interaction_id')]:
    with open(os.path.join('data', coll + '.json'), encoding='utf-8') as f:
        docs = json.load(f)
    if db[coll].count_documents({}) == 0:
        db[coll].insert_many(docs)
    db[coll].create_index(cle, unique=True)
    print(coll, ':', db[coll].count_documents({}), 'documents')