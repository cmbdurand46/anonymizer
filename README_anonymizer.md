# Système d'Anonymisation Réversible de Textes

## Description

Ce programme Python permet d'anonymiser des textes contenant des données personnelles (noms de personnes, d'entreprises, lieux) de manière réversible. Il maintient un mapping bidirectionnel qui permet de :

1. **Anonymiser** un texte A pour produire un texte B anonymisé
2. **Dé-anonymiser** le texte B pour retrouver le texte A original
3. **Dé-anonymiser** n'importe quel texte dérivé de B (résumés, commentaires, analyses)

## Fonctionnalités

- ✅ **Anonymisation bidirectionnelle** avec mapping persistant
- ✅ **Détection automatique** des entités nommées (avec spaCy)
- ✅ **Ajout manuel** d'entités à anonymiser
- ✅ **Sauvegarde/chargement** des mappings en JSON
- ✅ **Support des textes dérivés** (résumés, commentaires basés sur le texte anonymisé)
- ✅ **Interface en ligne de commande** complète
- ✅ **Mode interactif** pour tests rapides
- ✅ **Export des mappings** pour archivage

## Installation

```venv
# Dans le répertoire de votre projet
python3 -m venv venv

source venv/bin/activate



```bash
# Cloner ou télécharger les fichiers
# Installer les dépendances
pip install spacy

# Installer le modèle français pour la détection automatique (optionnel)
python -m spacy download fr_core_news_sm
```

## Structure des fichiers

```
anonymizer.py          # Classe principale TextAnonymizer
cli_anonymizer.py      # Interface en ligne de commande
requirements.txt       # Dépendances Python
README.md             # Cette documentation
```

## Utilisation

### 1. Mode Programmatique

```python
from anonymizer import TextAnonymizer

# Créer une instance
anonymizer = TextAnonymizer("mes_mappings.json")

# Texte original (A)
texte_A = "Jean Dupont de TechCorp a rencontré Marie Martin à Paris."

# Anonymiser -> Texte B
texte_B = anonymizer.anonymize(texte_A)
# Résultat: "PERSONNE_001 de ENTREPRISE_001 a rencontré PERSONNE_002 à LIEU_001."

# Créer un résumé basé sur B
resume = "PERSONNE_001 et PERSONNE_002 ont discuté pour ENTREPRISE_001"

# Dé-anonymiser le résumé
resume_original = anonymizer.deanonymize(resume)
# Résultat: "Jean Dupont et Marie Martin ont discuté pour TechCorp"
```

### 2. Mode Ligne de Commande

```bash
# Anonymiser un fichier
python cli_anonymizer.py -a document.txt document_anon.txt

# Dé-anonymiser un fichier
python cli_anonymizer.py -d document_anon.txt document_original.txt

# Utiliser un mapping spécifique
python cli_anonymizer.py -a doc.txt doc_anon.txt -m projet_x.json

# Mode interactif
python cli_anonymizer.py -i

# Voir le rapport de mapping
python cli_anonymizer.py -r mappings.json
```

### 3. Mode Interactif

Le mode interactif permet de :
- Anonymiser du texte en temps réel
- Dé-anonymiser du texte
- Ajouter manuellement des entités
- Voir les mappings actuels
- Réinitialiser les mappings

```bash
python cli_anonymizer.py -i
```

## Format des Mappings

Les mappings sont sauvegardés en JSON avec la structure suivante :

```json
{
  "forward": {
    "Jean Dupont": "PERSONNE_001",
    "TechCorp": "ENTREPRISE_001"
  },
  "reverse": {
    "PERSONNE_001": "Jean Dupont",
    "ENTREPRISE_001": "TechCorp"
  },
  "types": {
    "Jean Dupont": "PERSON",
    "TechCorp": "ORG"
  },
  "counters": {
    "PERSON": 2,
    "ORG": 1,
    "LOC": 1,
    "OTHER": 0
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

## Types d'Entités

- **PERSON** : Noms de personnes → PERSONNE_XXX
- **ORG** : Organisations/Entreprises → ENTREPRISE_XXX
- **LOC** : Lieux géographiques → LIEU_XXX
- **OTHER** : Autres entités → ENTITE_XXX

## Exemple Complet

```python
from anonymizer import TextAnonymizer

# Initialisation
anon = TextAnonymizer("projet_confidentiel.json")

# Texte original
texte = """
Le 15 janvier 2024, Jean Dupont, PDG de TechCorp, a annoncé
un partenariat avec Marie Martin de DataSoft. La signature 
aura lieu à Paris au siège de GlobalTech.
"""

# Définir des entités manuelles (optionnel)
entites = [
    ("Jean Dupont", "PERSON"),
    ("Marie Martin", "PERSON"),
    ("TechCorp", "ORG"),
    ("DataSoft", "ORG"),
    ("GlobalTech", "ORG"),
    ("Paris", "LOC")
]

# Anonymiser
texte_anon = anon.anonymize(texte, manual_entities=entites)
print(texte_anon)
# Le 15 janvier 2024, PERSONNE_001, PDG de ENTREPRISE_001, a annoncé
# un partenariat avec PERSONNE_002 de ENTREPRISE_002. La signature 
# aura lieu à LIEU_001 au siège de ENTREPRISE_003.

# Un analyste crée un résumé basé sur le texte anonymisé
resume = """
Points clés:
- PERSONNE_001 (ENTREPRISE_001) et PERSONNE_002 (ENTREPRISE_002) 
  s'associent
- Signature prévue à LIEU_001
- ENTREPRISE_003 accueille l'événement
"""

# Dé-anonymiser le résumé
resume_original = anon.deanonymize(resume)
print(resume_original)
# Points clés:
# - Jean Dupont (TechCorp) et Marie Martin (DataSoft) 
#   s'associent
# - Signature prévue à Paris
# - GlobalTech accueille l'événement

# Afficher le rapport
print(anon.get_mapping_report())
```

## Sécurité et Bonnes Pratiques

1. **Sauvegarde des mappings** : Les fichiers de mapping sont critiques pour la dé-anonymisation. Conservez-les en sécurité.

2. **Unicité des mappings** : Chaque projet devrait utiliser son propre fichier de mapping.

3. **Vérification** : Toujours vérifier le texte anonymisé avant de le partager.

4. **Export régulier** : Utilisez `export_mappings()` pour archiver les mappings.

## Limitations

- La détection automatique nécessite spaCy et le modèle français
- Les entités doivent être ajoutées avant l'anonymisation pour être reconnues
- Les remplacements sont sensibles à la casse (peut être modifié si nécessaire)
- Performance dépendante de la taille du texte et du nombre d'entités

## Résolution de Problèmes

**spaCy non installé** : Le programme fonctionne en mode manuel sans détection automatique

**Entités non détectées** : Ajouter manuellement avec `add_manual_entities()`

**Mappings perdus** : Sans le fichier de mapping, la dé-anonymisation est impossible

## License

MIT License - Utilisation libre avec attribution