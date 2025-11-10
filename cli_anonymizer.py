#!/usr/bin/env python3
"""
Interface en ligne de commande pour l'anonymiseur de texte.
Permet d'anonymiser/dé-anonymiser des fichiers ou du texte directement.
"""

import argparse
import sys
from pathlib import Path
from anonymizer import TextAnonymizer


def anonymize_file(input_file: str, output_file: str, mapping_file: str = None):
    """Anonymise un fichier texte"""
    # Si aucun fichier de mapping spécifié, créer un nom basé sur le fichier d'entrée
    if mapping_file is None:
        input_path = Path(input_file)
        # Créer le nom: nom_doc_mapping.json pour nom_doc.txt
        mapping_file = str(input_path.parent / f"{input_path.stem}_mapping.json")

    anonymizer = TextAnonymizer(mapping_file)

    # Lire le fichier d'entrée
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Anonymiser
    anonymized_text = anonymizer.anonymize(text, auto_detect=True)

    # Créer le répertoire de sortie s'il n'existe pas
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Écrire le résultat
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(anonymized_text)

    print(f"✓ Fichier anonymisé: {output_file}")
    print(f"✓ Mappings sauvegardés: {mapping_file}")
    return anonymizer


def deanonymize_file(input_file: str, output_file: str, mapping_file: str = None):
    """Dé-anonymise un fichier texte"""
    # Si aucun fichier de mapping spécifié, chercher le fichier correspondant
    if mapping_file is None:
        input_path = Path(input_file)
        # Pour document_anon.txt, chercher document_mapping.json
        # Retirer le suffixe _anon si présent
        stem = input_path.stem
        if stem.endswith('_anon'):
            base_name = stem[:-5]  # Enlever '_anon'
        else:
            base_name = stem
        mapping_file = str(input_path.parent / f"{base_name}_mapping.json")

    anonymizer = TextAnonymizer(mapping_file)

    # Lire le fichier d'entrée
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()

    # Dé-anonymiser
    original_text = anonymizer.deanonymize(text)

    # Créer le répertoire de sortie s'il n'existe pas
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Écrire le résultat
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(original_text)

    print(f"✓ Fichier dé-anonymisé: {output_file}")
    print(f"✓ Mappings utilisés: {mapping_file}")
    return anonymizer


def interactive_mode():
    """Mode interactif pour tester l'anonymisation"""
    print("\n=== MODE INTERACTIF D'ANONYMISATION ===\n")
    
    # Choisir ou créer un fichier de mapping
    mapping_file = input("Fichier de mapping (par défaut: mappings.json): ").strip()
    if not mapping_file:
        mapping_file = "mappings.json"
    
    anonymizer = TextAnonymizer(mapping_file)
    
    while True:
        print("\n" + "="*50)
        print("Options:")
        print("1. Anonymiser un texte")
        print("2. Dé-anonymiser un texte")
        print("3. Ajouter des entités manuellement")
        print("4. Voir les mappings actuels")
        print("5. Réinitialiser les mappings")
        print("6. Quitter")
        
        choix = input("\nVotre choix (1-6): ").strip()
        
        if choix == "1":
            print("\nEntrez le texte à anonymiser (terminez par une ligne vide):")
            lines = []
            while True:
                line = input()
                if not line:
                    break
                lines.append(line)
            
            text = "\n".join(lines)
            if text:
                anonymized = anonymizer.anonymize(text, auto_detect=True)
                print("\n=== TEXTE ANONYMISÉ ===")
                print(anonymized)
                anonymizer.save_mappings()
        
        elif choix == "2":
            print("\nEntrez le texte à dé-anonymiser (terminez par une ligne vide):")
            lines = []
            while True:
                line = input()
                if not line:
                    break
                lines.append(line)
            
            text = "\n".join(lines)
            if text:
                original = anonymizer.deanonymize(text)
                print("\n=== TEXTE ORIGINAL ===")
                print(original)
        
        elif choix == "3":
            print("\nAjout manuel d'entités")
            print("Format: nom,type (types: PERSON, ORG, LOC)")
            print("Exemple: Jean Dupont,PERSON")
            print("(ligne vide pour terminer)")
            
            entities = []
            while True:
                entry = input("Entité: ").strip()
                if not entry:
                    break
                try:
                    name, entity_type = entry.split(',')
                    entities.append((name.strip(), entity_type.strip().upper()))
                except:
                    print("Format invalide. Utilisez: nom,type")
            
            if entities:
                anonymizer.add_manual_entities(entities)
                anonymizer.save_mappings()
                print(f"✓ {len(entities)} entité(s) ajoutée(s)")
        
        elif choix == "4":
            print(anonymizer.get_mapping_report())
        
        elif choix == "5":
            confirm = input("Êtes-vous sûr de vouloir réinitialiser tous les mappings? (o/n): ")
            if confirm.lower() == 'o':
                anonymizer.reset_mappings()
                print("✓ Mappings réinitialisés")
        
        elif choix == "6":
            print("Au revoir!")
            break


def main():
    parser = argparse.ArgumentParser(
        description="Anonymiseur de texte bidirectionnel",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  
  # Anonymiser un fichier
  python cli_anonymizer.py -a document.txt document_anon.txt
  
  # Dé-anonymiser un fichier
  python cli_anonymizer.py -d document_anon.txt document_original.txt
  
  # Utiliser un fichier de mapping spécifique
  python cli_anonymizer.py -a document.txt document_anon.txt -m mon_mapping.json
  
  # Mode interactif
  python cli_anonymizer.py -i
        """
    )
    
    parser.add_argument('-a', '--anonymize', nargs=2, metavar=('INPUT', 'OUTPUT'),
                      help='Anonymiser INPUT vers OUTPUT')
    parser.add_argument('-d', '--deanonymize', nargs=2, metavar=('INPUT', 'OUTPUT'),
                      help='Dé-anonymiser INPUT vers OUTPUT')
    parser.add_argument('-m', '--mapping', default=None,
                      help='Fichier de mapping à utiliser (défaut: nom_fichier_mapping.json)')
    parser.add_argument('-i', '--interactive', action='store_true',
                      help='Mode interactif')
    parser.add_argument('-r', '--report', 
                      help='Afficher le rapport de mapping d\'un fichier')
    
    args = parser.parse_args()
    
    # Mode interactif
    if args.interactive:
        interactive_mode()
        return
    
    # Afficher un rapport
    if args.report:
        anonymizer = TextAnonymizer(args.report)
        print(anonymizer.get_mapping_report())
        return
    
    # Anonymiser
    if args.anonymize:
        input_file, output_file = args.anonymize
        anonymize_file(input_file, output_file, args.mapping)
        return
    
    # Dé-anonymiser
    if args.deanonymize:
        input_file, output_file = args.deanonymize
        deanonymize_file(input_file, output_file, args.mapping)
        return
    
    # Si aucune option, afficher l'aide
    parser.print_help()


if __name__ == "__main__":
    main()
