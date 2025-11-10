#!/usr/bin/env python3
"""
Application web pour l'anonymisation de texte.
Interface avec deux volets : texte original et texte anonymisé.
"""

from flask import Flask, render_template, request, jsonify
from pathlib import Path
import sys
from datetime import datetime
from anonymizer import TextAnonymizer

app = Flask(__name__)

# Répertoire pour les fichiers temporaires (hors du repo)
DOCUMENTS_DIR = Path(__file__).parent.parent / "documents"
DOCUMENTS_DIR.mkdir(exist_ok=True)

# Fichier de mapping actuel
CURRENT_MAPPING_FILE = DOCUMENTS_DIR / "current_mapping.json"


@app.route('/')
def index():
    """Page principale de l'application"""
    return render_template('index.html')


@app.route('/anonymize', methods=['POST'])
def anonymize():
    """
    Anonymise le texte envoyé.
    Réutilise le mapping existant s'il y en a un, sinon en crée un nouveau.
    Supporte le HTML riche.
    """
    try:
        data = request.get_json()
        text = data.get('text', '')
        html = data.get('html', '')
        force_new = data.get('force_new', False)  # Option pour forcer un nouveau mapping

        if not text.strip():
            return jsonify({'error': 'Le texte ne peut pas être vide'}), 400

        # Déterminer quel mapping utiliser
        is_new_mapping = False
        if CURRENT_MAPPING_FILE.exists() and not force_new:
            # Réutiliser le mapping existant
            mapping_file = CURRENT_MAPPING_FILE
            anonymizer = TextAnonymizer(str(mapping_file))
        else:
            # Créer un nouveau mapping avec timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            mapping_file = DOCUMENTS_DIR / f"mapping_{timestamp}.json"
            anonymizer = TextAnonymizer(str(mapping_file))
            is_new_mapping = True

        # Anonymiser le texte brut
        anonymized_text = anonymizer.anonymize(text, auto_detect=True)

        # Si c'est un nouveau mapping, le copier vers current_mapping.json
        if is_new_mapping and mapping_file != CURRENT_MAPPING_FILE:
            import shutil
            shutil.copy(str(mapping_file), str(CURRENT_MAPPING_FILE))

        # Si du HTML est fourni, anonymiser le HTML en préservant les balises
        anonymized_html = None
        if html and html.strip():
            import re
            anonymized_html = html
            # Remplacer les entités dans le HTML (en dehors des balises)
            for original in sorted(anonymizer.forward_mapping.keys(), key=len, reverse=True):
                anonymous = anonymizer.forward_mapping[original]
                # Utiliser un regex Unicode-aware qui évite de remplacer dans les balises HTML
                pattern = r'(?<!\w)' + re.escape(original) + r'(?!\w)(?![^<>]*>)'
                anonymized_html = re.sub(pattern, anonymous, anonymized_html, flags=re.IGNORECASE | re.UNICODE)

        # Récupérer les statistiques
        stats = {
            'persons': anonymizer.counters.get('PERSON', 0),
            'organizations': anonymizer.counters.get('ORG', 0),
            'locations': anonymizer.counters.get('LOC', 0),
            'total': len(anonymizer.forward_mapping)
        }

        return jsonify({
            'success': True,
            'anonymized_text': anonymized_text,
            'anonymized_html': anonymized_html,
            'stats': stats,
            'mapping_file': mapping_file.name
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/deanonymize', methods=['POST'])
def deanonymize():
    """
    Dé-anonymise le texte en utilisant le dernier mapping créé.
    Supporte le HTML riche.
    """
    try:
        data = request.get_json()
        text = data.get('text', '')
        html = data.get('html', '')

        if not text.strip():
            return jsonify({'error': 'Le texte ne peut pas être vide'}), 400

        # Vérifier que le mapping actuel existe
        if not CURRENT_MAPPING_FILE.exists():
            return jsonify({
                'error': 'Aucun mapping disponible. Veuillez d\'abord anonymiser un texte.'
            }), 400

        # Utiliser le mapping actuel
        anonymizer = TextAnonymizer(str(CURRENT_MAPPING_FILE))

        # Dé-anonymiser le texte brut
        original_text = anonymizer.deanonymize(text)

        # Si du HTML est fourni, dé-anonymiser le HTML en préservant les balises
        original_html = None
        if html and html.strip():
            import re
            original_html = html
            # Remplacer les identifiants anonymes dans le HTML (en dehors des balises)
            for anonymous in sorted(anonymizer.reverse_mapping.keys(), key=len, reverse=True):
                original = anonymizer.reverse_mapping[anonymous]
                # Utiliser un regex Unicode-aware qui évite de remplacer dans les balises HTML
                pattern = r'(?<!\w)' + re.escape(anonymous) + r'(?!\w)(?![^<>]*>)'
                original_html = re.sub(pattern, original, original_html, flags=re.UNICODE)

        return jsonify({
            'success': True,
            'original_text': original_text,
            'original_html': original_html
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/clear', methods=['POST'])
def clear():
    """
    Efface le mapping actuel.
    """
    try:
        if CURRENT_MAPPING_FILE.exists():
            CURRENT_MAPPING_FILE.unlink()

        return jsonify({
            'success': True,
            'message': 'Mapping effacé avec succès'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/status', methods=['GET'])
def status():
    """
    Retourne l'état du mapping actuel.
    """
    has_mapping = CURRENT_MAPPING_FILE.exists()

    stats = None
    if has_mapping:
        try:
            anonymizer = TextAnonymizer(str(CURRENT_MAPPING_FILE))
            stats = {
                'persons': anonymizer.counters.get('PERSON', 0),
                'organizations': anonymizer.counters.get('ORG', 0),
                'locations': anonymizer.counters.get('LOC', 0),
                'total': len(anonymizer.forward_mapping)
            }
        except:
            pass

    return jsonify({
        'has_mapping': has_mapping,
        'stats': stats
    })


@app.route('/get_entities', methods=['GET'])
def get_entities():
    """
    Retourne la liste de toutes les entités du mapping actuel.
    """
    try:
        if not CURRENT_MAPPING_FILE.exists():
            return jsonify({
                'success': True,
                'entities': []
            })

        anonymizer = TextAnonymizer(str(CURRENT_MAPPING_FILE))

        # Créer une liste d'entités avec leurs informations
        entities = []
        for original, anonymous in anonymizer.forward_mapping.items():
            entity_type = anonymizer.entity_types.get(original, 'OTHER')
            entities.append({
                'original': original,
                'anonymous': anonymous,
                'type': entity_type
            })

        # Trier par type puis par nom
        entities.sort(key=lambda x: (x['type'], x['original']))

        return jsonify({
            'success': True,
            'entities': entities
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/add_entity', methods=['POST'])
def add_entity():
    """
    Ajoute manuellement une entité au mapping actuel.
    """
    try:
        data = request.get_json()
        original = data.get('original', '').strip()
        entity_type = data.get('type', 'OTHER').upper()

        if not original:
            return jsonify({'error': 'Le nom de l\'entité ne peut pas être vide'}), 400

        if entity_type not in ['PERSON', 'ORG', 'LOC', 'OTHER']:
            return jsonify({'error': 'Type d\'entité invalide'}), 400

        # Charger ou créer le mapping
        if CURRENT_MAPPING_FILE.exists():
            anonymizer = TextAnonymizer(str(CURRENT_MAPPING_FILE))
        else:
            # Créer un nouveau mapping
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            mapping_file = DOCUMENTS_DIR / f"mapping_{timestamp}.json"
            anonymizer = TextAnonymizer(str(mapping_file))
            import shutil
            shutil.copy(str(mapping_file), str(CURRENT_MAPPING_FILE))

        # Vérifier si l'entité existe déjà
        if original in anonymizer.forward_mapping:
            return jsonify({
                'error': f'L\'entité "{original}" existe déjà',
                'anonymous': anonymizer.forward_mapping[original]
            }), 400

        # Ajouter l'entité
        anonymizer.add_manual_entities([(original, entity_type)])
        anonymizer.save_mappings()

        return jsonify({
            'success': True,
            'original': original,
            'anonymous': anonymizer.forward_mapping[original],
            'type': entity_type
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("ANONYMISEUR DE TEXTE - Interface Web")
    print("=" * 60)
    print(f"Répertoire des documents temporaires: {DOCUMENTS_DIR}")
    print(f"Fichier de mapping actuel: {CURRENT_MAPPING_FILE}")
    print("\nAccès à l'application: http://127.0.0.1:5000")
    print("Appuyez sur Ctrl+C pour arrêter le serveur")
    print("=" * 60)

    app.run(debug=True, host='127.0.0.1', port=5000)
