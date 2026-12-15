//Question : quelles maladies sont classées « chronique » 


db.maladies.find({ categorie: 'chronique' }, { _id: 0, maladie_id: 1, nom: 1, categorie: 1 })


//Question : quelles fiches de maladies citent le symptôme SYM010 ?

db.maladies.find({ symptomes: 'SYM010' }, { _id: 0, maladie_id: 1, nom: 1, source: 1 })


//Question : quels médicaments sont indiqués pour la maladie MAL001 ?

db.medicaments.find({ traite: 'MAL001' }, { _id: 0, medicament_id: 1, nom: 1, classe: 1 })




//Question : quelles interactions de gravité élevée impliquent le médicament MED001 ?



db.interactions.find({
  gravite: 'elevee',
  $or: [{ medicament_a: 'MED001' }, { medicament_b: 'MED001' }]
}, { _id: 0, interaction_id: 1, medicament_a: 1, medicament_b: 1, gravite: 1 })



//Question : quelles maladies ont au moins 5 symptômes dans leur fiche ?
db.maladie


db.maladies.find({ $expr: { $gte: [{ $size: '$symptomes' }, 5] } }, { _id: 0, maladie_id: 1, nom: 1, symptomes: 1 })


//Question : combien y a-t-il de maladies par catégorie, et combien de symptômes en moyenne ?





db.maladies.aggregate([
  { $group: {
      _id: '$categorie',
      nb_maladies: { $sum: 1 },
      moyenne_symptomes: { $avg: { $size: '$symptomes' } }
  } },
  { $sort: { nb_maladies: -1 } }
])






//Question : quels sont les 5 symptômes cités par le plus de maladies, avec leur nom ?





db.maladies.aggregate([
  { $unwind: '$symptomes' },
  { $group: { _id: '$symptomes', nb_maladies: { $sum: 1 } } },
  { $sort: { nb_maladies: -1 } },
  { $limit: 5 },
  { $lookup: { from: 'symptomes', localField: '_id', foreignField: 'symptome_id', as: 'fiche' } },
  { $unwind: '$fiche' },
  { $project: { _id: 0, symptome_id: '$_id', nom: '$fiche.nom', zone_corps: '$fiche.zone_corps', nb_maladies: 1 } }
])







//Question : comment se répartissent les interactions par gravité, et quels médicaments sont impliqués dans le plus d'interactions ?



db.interactions.aggregate([
  { $facet: {
      par_gravite: [
        { $group: { _id: '$gravite', nb: { $sum: 1 } } },
        { $sort: { nb: -1 } }
      ],
      medicaments_les_plus_impliques: [
        { $project: { meds: ['$medicament_a', '$medicament_b'] } },
        { $unwind: '$meds' },
        { $group: { _id: '$meds', nb_interactions: { $sum: 1 } } },
        { $sort: { nb_interactions: -1 } },
        { $limit: 5 }
      ],
      total: [ { $count: 'nb' } ]
  } }
])