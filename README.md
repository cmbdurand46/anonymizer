# 🔒 Anonymiseur de Texte

Application web d'anonymisation bidirectionnelle de textes en français avec préservation du formatage riche.

## 📋 Description

Cet outil permet d'anonymiser des textes contenant des données personnelles (noms, entreprises, lieux) tout en conservant le formatage (gras, italique, listes, etc.). L'anonymisation est **bidirectionnelle** : vous pouvez anonymiser un texte puis le dé-anonymiser ultérieurement.

### Fonctionnalités principales

- ✨ **Détection automatique** des entités nommées (personnes, organisations, lieux) en français
- 🔄 **Anonymisation bidirectionnelle** : anonymiser et dé-anonymiser
- 🎨 **Préservation du formatage riche** (gras, italique, titres, listes, etc.)
- 📋 **Copier/Coller** avec formatage vers Google Docs, Word, etc.
- 🗂️ **Mapping persistant** : réutilisez le même mapping pour plusieurs documents
- ➕ **Ajout manuel d'entités** pour affiner la détection
- 📊 **Statistiques en temps réel** sur les entités détectées
- 🔐 **Sécurité** : mappings stockés hors du dépôt Git

### Exemple

**Texte original :**
> Jean Dupont, directeur de TechCorp, a rencontré Marie Martin de DataSoft à Paris.

**Texte anonymisé :**
> PERSONNE_001, directeur de ENTREPRISE_001, a rencontré PERSONNE_002 de ENTREPRISE_002 à LIEU_001.

## 🚀 Installation

### Prérequis

- Python 3.7 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le dépôt**
   ```bash
   cd /chemin/vers/votre/repertoire
   git clone <url-du-repo>
   cd anonimyzer
   ```

2. **Créer un environnement virtuel**
   ```bash
   python3 -m venv venv
   ```

3. **Activer l'environnement virtuel**

   - Sur macOS/Linux :
     ```bash
     source venv/bin/activate
     ```

   - Sur Windows :
     ```bash
     venv\Scripts\activate
     ```

4. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

   Cette commande installe :
   - Flask (serveur web)
   - spaCy (traitement du langage naturel)
   - Le modèle français fr_core_news_sm

5. **Créer le répertoire pour les données** (en dehors du dépôt)
   ```bash
   mkdir ../documents
   ```

   ⚠️ **Important** : Les mappings et données sensibles sont stockés dans `../documents/` (un niveau au-dessus du projet) pour éviter qu'ils soient versionnés dans Git.

## 🎯 Utilisation

### Démarrer l'application

1. **Activer l'environnement virtuel** (si ce n'est pas déjà fait)
   ```bash
   source venv/bin/activate  # macOS/Linux
   # ou
   venv\Scripts\activate     # Windows
   ```

2. **Lancer le serveur web**
   ```bash
   python web_app.py
   ```

3. **Ouvrir l'application dans votre navigateur**
   ```
   http://127.0.0.1:5000
   ```

4. **Pour arrêter le serveur**
   - Appuyez sur `Ctrl+C` dans le terminal

### Utilisation de l'interface

#### 1. Anonymiser un texte

1. **Coller votre texte** dans le panneau "Texte Original"
   - Utilisez le bouton **📋 Coller** pour préserver le formatage
   - Ou tapez/collez directement avec Ctrl+V

2. **Cliquer sur 🔒 Anonymiser**
   - Les entités sont détectées automatiquement
   - Le texte anonymisé apparaît dans le panneau de droite avec le même formatage
   - Les statistiques s'affichent en bas

3. **Copier le résultat** avec le bouton **📄 Copier**
   - Le formatage est préservé lors du collage dans Google Docs, Word, etc.

#### 2. Dé-anonymiser un texte

1. **Coller le texte anonymisé** dans le panneau "Texte Anonymisé"
2. **Cliquer sur 🔓 Dé-anonymiser**
3. Le texte original réapparaît dans le panneau de gauche

#### 3. Gérer les mappings

- **🔄 Nouveau mapping** : Créer un nouveau mapping pour un nouveau projet
- **🗑️ Effacer le mapping** : Supprimer complètement le mapping actuel

#### 4. Ajouter des entités manuellement

Si une entité n'est pas détectée automatiquement :

1. Cliquez sur **➕ Ajouter** dans la section "Liste des Entités"
2. Entrez le nom de l'entité
3. Sélectionnez le type (Personne, Entreprise, Lieu, Autre)
4. L'entité est ajoutée au mapping et sera utilisée pour les prochaines anonymisations

## 📁 Structure des fichiers

```
anonimyzer/
├── venv/                      # Environnement virtuel (non versionné)
├── templates/
│   └── index.html            # Interface web
├── anonymizer.py             # Module d'anonymisation
├── cli_anonymizer.py         # Interface en ligne de commande
├── web_app.py                # Application Flask
├── requirements.txt          # Dépendances Python
├── .gitignore                # Fichiers exclus de Git
└── README.md                 # Ce fichier

../documents/                  # Répertoire de données (hors dépôt Git)
├── current_mapping.json      # Mapping actif
└── mapping_YYYYMMDD_HHMMSS.json  # Sauvegardes horodatées
```

## 🔐 Sécurité et confidentialité

### Stockage des données sensibles

Les fichiers de mapping contiennent les correspondances entre données réelles et anonymisées. **Ils ne doivent jamais être versionnés dans Git.**

- ✅ Les mappings sont stockés dans `../documents/` (hors du dépôt)
- ✅ Le `.gitignore` exclut tous les fichiers de mapping
- ✅ Les fichiers temporaires sont hors de contrôle de version

### Réutilisation des mappings

- Le fichier `current_mapping.json` contient le mapping actif
- Les mappings horodatés (`mapping_YYYYMMDD_HHMMSS.json`) sont créés automatiquement
- Vous pouvez réutiliser le même mapping pour plusieurs documents d'un même projet

### Recommandations

1. **Ne partagez jamais les fichiers de mapping** - ils contiennent les données originales
2. **Sauvegardez les mappings** si vous devez conserver la possibilité de dé-anonymiser
3. **Créez un nouveau mapping** pour chaque nouveau projet indépendant
4. **Vérifiez le texte anonymisé** avant de le partager

## 🛠️ Interface en ligne de commande

L'application inclut aussi une interface CLI :

```bash
# Anonymiser un fichier
python cli_anonymizer.py anonymize document.txt document_anon.txt

# Dé-anonymiser un fichier
python cli_anonymizer.py deanonymize document_anon.txt document_original.txt

# Afficher le rapport de mapping
python cli_anonymizer.py report mappings.json
```

## 🐛 Dépannage

### Le modèle spaCy n'est pas trouvé

Si vous obtenez une erreur concernant le modèle français :
```bash
python -m spacy download fr_core_news_sm
```

### Erreur d'accès au presse-papier

Les navigateurs requièrent une autorisation pour accéder au presse-papier. Si les boutons Coller/Copier ne fonctionnent pas :
1. Vérifiez que vous utilisez HTTPS ou localhost
2. Autorisez l'accès au presse-papier dans les permissions du navigateur

### Le serveur ne démarre pas

Vérifiez que :
1. L'environnement virtuel est activé
2. Toutes les dépendances sont installées : `pip install -r requirements.txt`
3. Le port 5000 n'est pas déjà utilisé

## 📝 Licence

Ce projet est fourni tel quel, sans garantie. Utilisez-le à vos propres risques.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

---

**Note** : Cette application utilise spaCy avec le modèle `fr_core_news_sm` pour la détection d'entités nommées en français. La précision de la détection dépend de ce modèle.
