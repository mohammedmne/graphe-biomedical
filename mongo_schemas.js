//maladie
{
  $jsonSchema: {
    bsonType: "object",
    required: ["maladie_id", "nom", "categorie", "symptomes", "source"],
    properties: {
      maladie_id: { bsonType: "string", pattern: "^MAL[0-9]{3}$" },
      nom: { bsonType: "string", minLength: 1 },
      categorie: { enum: ["infectieuse", "chronique", "inflammatoire", "metabolique"] },
      symptomes: {
        bsonType: "array",
        minItems: 1,
        items: { bsonType: "string", pattern: "^SYM[0-9]{3}$" }
      },
      source: {
        bsonType: "object",
        required: ["source_id", "titre", "annee"],
        properties: {
          source_id: { bsonType: "string" },
          titre: { bsonType: "string" },
          annee: { bsonType: "int", minimum: 1900, maximum: 2100 }
        }
      }
    }
  }
}

//  symptomes
{
  $jsonSchema: {
    bsonType: "object",
    required: ["symptome_id", "nom", "zone_corps", "source"],
    properties: {
      symptome_id: { bsonType: "string", pattern: "^SYM[0-9]{3}$" },
      nom: { bsonType: "string", minLength: 1 },
      zone_corps: { enum: ["tete", "thorax", "abdomen", "membres", "peau"] },
      source: {
        bsonType: "object",
        required: ["source_id", "titre", "annee"],
        properties: {
          source_id: { bsonType: "string" },
          titre: { bsonType: "string" },
          annee: { bsonType: "int", minimum: 1900, maximum: 2100 }
        }
      }
    }
  }
}
//medicaments
{
  $jsonSchema: {
    bsonType: "object",
    required: ["medicament_id", "nom", "classe", "traite", "source"],
    properties: {
      medicament_id: { bsonType: "string", pattern: "^MED[0-9]{3}$" },
      nom: { bsonType: "string", minLength: 1 },
      classe: { bsonType: "string", pattern: "^CLS[0-9]{2}$" },
      traite: {
        bsonType: "array",
        minItems: 1,
        items: { bsonType: "string", pattern: "^MAL[0-9]{3}$" }
      },
      source: {
        bsonType: "object",
        required: ["source_id", "titre", "annee"],
        properties: {
          source_id: { bsonType: "string" },
          titre: { bsonType: "string" },
          annee: { bsonType: "int", minimum: 1900, maximum: 2100 }
        }
      }
    }
  }
}
//interaction
{
  $jsonSchema: {
    bsonType: "object",
    required: ["interaction_id", "medicament_a", "medicament_b", "gravite", "source"],
    properties: {
      interaction_id: { bsonType: "string", pattern: "^INT[0-9]{4}$" },
      medicament_a: { bsonType: "string", pattern: "^MED[0-9]{3}$" },
      medicament_b: { bsonType: "string", pattern: "^MED[0-9]{3}$" },
      gravite: { enum: ["faible", "moderee", "elevee"] },
      description: { bsonType: "string" },
      source: {
        bsonType: "object",
        required: ["source_id", "titre", "annee"],
        properties: {
          source_id: { bsonType: "string" },
          titre: { bsonType: "string" },
          annee: { bsonType: "int", minimum: 1900, maximum: 2100 }
        }
      }
    }
  }
}