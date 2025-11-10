import re
import json
import hashlib
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import spacy
from pathlib import Path


@dataclass
class AnonymizationMapping:
    """Stocke les correspondances entre données originales et anonymisées"""
    original: str
    anonymous: str
    entity_type: str
    context: Optional[str] = None


class TextAnonymizer:
    """
    Système d'anonymisation bidirectionnel pour textes contenant des données personnelles.
    Permet l'anonymisation et la dé-anonymisation de textes et de leurs dérivés.
    """
    
    def __init__(self, mapping_file: str = "anonymization_mapping.json"):
        """
        Initialise l'anonymiseur avec un fichier de mapping.
        
        Args:
            mapping_file: Chemin vers le fichier JSON de sauvegarde des mappings
        """
        self.mapping_file = Path(mapping_file)
        self.forward_mapping: Dict[str, str] = {}  # original -> anonymisé
        self.reverse_mapping: Dict[str, str] = {}  # anonymisé -> original
        self.entity_types: Dict[str, str] = {}  # entité -> type
        
        # Charger le modèle spaCy pour la reconnaissance d'entités nommées
        try:
            self.nlp = spacy.load("fr_core_news_sm")
        except:
            print("Modèle spaCy français non trouvé. Installation: python -m spacy download fr_core_news_sm")
            print("Utilisation du mode manuel sans détection automatique.")
            self.nlp = None
        
        # Compteurs pour générer des identifiants uniques
        self.counters = {
            "PERSON": 0,
            "ORG": 0,
            "LOC": 0,
            "OTHER": 0
        }
        
        # Charger les mappings existants si le fichier existe
        self.load_mappings()
    
    def load_mappings(self):
        """Charge les mappings depuis le fichier de sauvegarde"""
        if self.mapping_file.exists():
            try:
                with open(self.mapping_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.forward_mapping = data.get('forward', {})
                    self.reverse_mapping = data.get('reverse', {})
                    self.entity_types = data.get('types', {})
                    self.counters = data.get('counters', self.counters)
                    print(f"Mappings chargés depuis {self.mapping_file}")
            except Exception as e:
                print(f"Erreur lors du chargement des mappings: {e}")
    
    def save_mappings(self):
        """Sauvegarde les mappings dans le fichier"""
        data = {
            'forward': self.forward_mapping,
            'reverse': self.reverse_mapping,
            'types': self.entity_types,
            'counters': self.counters,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(self.mapping_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Mappings sauvegardés dans {self.mapping_file}")
    
    def generate_anonymous_id(self, entity_type: str) -> str:
        """
        Génère un identifiant anonyme unique pour un type d'entité.
        
        Args:
            entity_type: Type d'entité (PERSON, ORG, LOC, OTHER)
            
        Returns:
            Identifiant anonyme formaté
        """
        self.counters[entity_type] += 1
        
        if entity_type == "PERSON":
            return f"PERSONNE_{self.counters[entity_type]:03d}"
        elif entity_type == "ORG":
            return f"ENTREPRISE_{self.counters[entity_type]:03d}"
        elif entity_type == "LOC":
            return f"LIEU_{self.counters[entity_type]:03d}"
        else:
            return f"ENTITE_{self.counters[entity_type]:03d}"
    
    def detect_entities_automatic(self, text: str) -> List[Tuple[str, str]]:
        """
        Détecte automatiquement les entités nommées avec spaCy.
        
        Args:
            text: Texte à analyser
            
        Returns:
            Liste de tuples (entité, type)
        """
        if not self.nlp:
            return []
        
        doc = self.nlp(text)
        entities = []
        
        for ent in doc.ents:
            if ent.label_ in ["PER", "PERSON"]:
                entities.append((ent.text, "PERSON"))
            elif ent.label_ in ["ORG", "ORGANIZATION"]:
                entities.append((ent.text, "ORG"))
            elif ent.label_ in ["LOC", "LOCATION", "GPE"]:
                entities.append((ent.text, "LOC"))
        
        return entities
    
    def add_manual_entities(self, entities: List[Tuple[str, str]]):
        """
        Ajoute manuellement des entités à anonymiser.
        
        Args:
            entities: Liste de tuples (nom_entité, type_entité)
        """
        for entity, entity_type in entities:
            if entity not in self.forward_mapping:
                anonymous_id = self.generate_anonymous_id(entity_type)
                self.forward_mapping[entity] = anonymous_id
                self.reverse_mapping[anonymous_id] = entity
                self.entity_types[entity] = entity_type
                print(f"Ajouté: {entity} -> {anonymous_id}")
    
    def anonymize(self, text: str, auto_detect: bool = True, 
                  manual_entities: List[Tuple[str, str]] = None) -> str:
        """
        Anonymise un texte en remplaçant les entités sensibles.
        
        Args:
            text: Texte original (A)
            auto_detect: Utiliser la détection automatique d'entités
            manual_entities: Liste manuelle d'entités à anonymiser
            
        Returns:
            Texte anonymisé (B)
        """
        # Détection automatique des entités
        if auto_detect and self.nlp:
            auto_entities = self.detect_entities_automatic(text)
            for entity, entity_type in auto_entities:
                if entity not in self.forward_mapping:
                    anonymous_id = self.generate_anonymous_id(entity_type)
                    self.forward_mapping[entity] = anonymous_id
                    self.reverse_mapping[anonymous_id] = entity
                    self.entity_types[entity] = entity_type
        
        # Ajout des entités manuelles
        if manual_entities:
            self.add_manual_entities(manual_entities)
        
        # Remplacer les entités dans le texte
        # Trier par longueur décroissante pour éviter les remplacements partiels
        anonymized_text = text
        for original in sorted(self.forward_mapping.keys(), key=len, reverse=True):
            anonymous = self.forward_mapping[original]
            # Utiliser des limites de mots Unicode-aware pour éviter les remplacements partiels
            # (?<!\w) = pas de caractère alphanum avant, (?!\w) = pas de caractère alphanum après
            pattern = r'(?<!\w)' + re.escape(original) + r'(?!\w)'
            anonymized_text = re.sub(pattern, anonymous, anonymized_text, flags=re.IGNORECASE | re.UNICODE)
        
        # Sauvegarder les mappings
        self.save_mappings()
        
        return anonymized_text
    
    def deanonymize(self, text: str) -> str:
        """
        Dé-anonymise un texte en restaurant les entités originales.
        
        Args:
            text: Texte anonymisé (B) ou dérivé
            
        Returns:
            Texte avec entités originales restaurées (A)
        """
        deanonymized_text = text

        # Remplacer les identifiants anonymes par les originaux
        for anonymous in sorted(self.reverse_mapping.keys(), key=len, reverse=True):
            original = self.reverse_mapping[anonymous]
            # Utiliser des limites de mots Unicode-aware
            pattern = r'(?<!\w)' + re.escape(anonymous) + r'(?!\w)'
            deanonymized_text = re.sub(pattern, original, deanonymized_text, flags=re.UNICODE)

        return deanonymized_text
    
    def get_mapping_report(self) -> str:
        """
        Génère un rapport des correspondances actuelles.
        
        Returns:
            Rapport formaté des mappings
        """
        report = "=== RAPPORT D'ANONYMISATION ===\n\n"
        
        if not self.forward_mapping:
            return report + "Aucune entité enregistrée.\n"
        
        # Grouper par type
        by_type = {}
        for entity, anonymous in self.forward_mapping.items():
            entity_type = self.entity_types.get(entity, "OTHER")
            if entity_type not in by_type:
                by_type[entity_type] = []
            by_type[entity_type].append((entity, anonymous))
        
        # Afficher par catégorie
        for entity_type, mappings in by_type.items():
            report += f"\n{entity_type}:\n"
            report += "-" * 40 + "\n"
            for original, anonymous in sorted(mappings):
                report += f"  {original:30s} -> {anonymous}\n"
        
        report += f"\nTotal: {len(self.forward_mapping)} entités anonymisées\n"
        return report
    
    def reset_mappings(self):
        """Réinitialise tous les mappings"""
        self.forward_mapping.clear()
        self.reverse_mapping.clear()
        self.entity_types.clear()
        self.counters = {"PERSON": 0, "ORG": 0, "LOC": 0, "OTHER": 0}
        print("Mappings réinitialisés")
    
    def export_mappings(self, filename: str):
        """
        Exporte les mappings dans un fichier séparé.
        
        Args:
            filename: Nom du fichier d'export
        """
        export_data = {
            'mappings': [
                {
                    'original': original,
                    'anonymous': anonymous,
                    'type': self.entity_types.get(original, "OTHER")
                }
                for original, anonymous in self.forward_mapping.items()
            ],
            'timestamp': datetime.now().isoformat()
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        print(f"Mappings exportés vers {filename}")


# Exemple d'utilisation
if __name__ == "__main__":
    # Créer une instance de l'anonymiseur
    anonymizer = TextAnonymizer("my_mappings.json")
    
    # Texte original (A)
    texte_original = """
    Jean Dupont, directeur de TechCorp, a rencontré Marie Martin de DataSoft
    à Paris pour discuter du nouveau projet. L'entreprise GlobalTech est également
    intéressée par cette collaboration. Michel Bernard participera à la réunion
    de lundi prochain au siège de TechCorp situé à Lyon.
    """
    
    print("=== TEXTE ORIGINAL (A) ===")
    print(texte_original)
    
    # Définir des entités manuelles supplémentaires si nécessaire
    entites_manuelles = [
        ("Jean Dupont", "PERSON"),
        ("Marie Martin", "PERSON"),
        ("Michel Bernard", "PERSON"),
        ("TechCorp", "ORG"),
        ("DataSoft", "ORG"),
        ("GlobalTech", "ORG"),
        ("Paris", "LOC"),
        ("Lyon", "LOC")
    ]
    
    # Anonymiser le texte
    print("\n=== ANONYMISATION ===")
    texte_anonymise = anonymizer.anonymize(
        texte_original,
        auto_detect=True,  # Utiliser la détection automatique si spaCy est installé
        manual_entities=entites_manuelles  # Ajouter des entités manuelles
    )
    
    print("\n=== TEXTE ANONYMISÉ (B) ===")
    print(texte_anonymise)
    
    # Créer un texte dérivé (résumé ou commentaire basé sur B)
    texte_derive = """
    Résumé de la réunion:
    PERSONNE_001 de ENTREPRISE_001 et PERSONNE_002 de ENTREPRISE_002 ont discuté
    d'une collaboration. ENTREPRISE_003 est intéressée. La prochaine réunion
    aura lieu à LIEU_002 avec PERSONNE_003.
    """
    
    print("\n=== TEXTE DÉRIVÉ (basé sur B) ===")
    print(texte_derive)
    
    # Dé-anonymiser le texte B
    print("\n=== DÉ-ANONYMISATION DE B ===")
    texte_restaure = anonymizer.deanonymize(texte_anonymise)
    print(texte_restaure)
    
    # Dé-anonymiser le texte dérivé
    print("\n=== DÉ-ANONYMISATION DU TEXTE DÉRIVÉ ===")
    texte_derive_restaure = anonymizer.deanonymize(texte_derive)
    print(texte_derive_restaure)
    
    # Afficher le rapport de mapping
    print("\n" + anonymizer.get_mapping_report())
    
    # Exporter les mappings
    anonymizer.export_mappings("export_mappings.json")
