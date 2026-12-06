# Capsules vidéo : un auteur, un livre, une minute

Vingt-quatre courts verticaux (1080 × 1920, environ une minute), un par jour de décembre 2026, repris ensuite sur les fiches auteur. Chaque vidéo présente un auteur du corpus et un de ses livres, lit une phrase sourcée et montre deux liens du mycélium.

| Fichier | Ce que c'est |
|---|---|
| `charte-video.md` | Le style et le scénario communs aux 24 vidéos |
| `plan-24-portes.md` | Les 24 auteurs, leur livre, leur scène d'ouverture, ce qui reste à sourcer |
| `scripts/01-elisee-reclus.md` | Le script de la première vidéo et la source de chaque fait |
| `01-elisee-reclus.mp4` | La première vidéo, brouillon avec voix provisoire |

## État au 6 décembre 2026

- La vidéo 01 (Élisée Reclus, *L'Homme et la Terre*) est montée de bout en bout : image, voix, musique.
- **La voix est provisoire.** C'est une voix locale (Kokoro), posée là pour caler la musique et l'image. La voix ElevenLabs prévue la remplacera ; les durées changeront un peu et tout se recale tout seul.
- **La musique est provisoire elle aussi.** Elle a été générée sur place avec MusicGen, dont le modèle est sous licence CC BY-NC : usage non commercial. Elle a été mesurée (tempo, niveaux), pas écoutée par une oreille humaine avant publication.
- Les 23 autres vidéos attendent la validation de celle-ci.

## Refaire une vidéo

Il faut Python 3 (avec `numpy` et `soundfile`), ffmpeg, Node, Blender 4.2 et les dépendances du dépôt (`npm install` à la racine, pour les polices).

```bash
cd design/film/capsules
python3 voice.py episodes/01-elisee-reclus.json --kokoro      # voix provisoire, une phrase par fichier
python3 mix.py   episodes/01-elisee-reclus.json               # pose la voix sur les temps de la musique
python3 build.py episodes/01-elisee-reclus.json               # écrit le projet et le plan de tournage 3D
blender -b -P plate.py -- 01-elisee-reclus --frames 1 1858    # rend le décor 3D, environ 1 h 40 sur 8 cœurs
python3 plate_encode.py 01-elisee-reclus
npx hyperframes check  01-elisee-reclus
npx hyperframes render 01-elisee-reclus -o 01-elisee-reclus.mp4
```

Avec la voix ElevenLabs, la clé se lit dans la variable d'environnement `ELEVENLABS_API_KEY` (jamais dans le dépôt) :

```bash
python3 voice.py episodes/01-elisee-reclus.json --voice <identifiant de voix> --tag mathis
python3 mix.py   episodes/01-elisee-reclus.json --voice mathis
```

puis `build.py`, Blender et le rendu comme ci-dessus.

## Comment c'est fait

- **Un fichier par vidéo** : `episodes/NN-auteur.json` contient le texte dit, les sous-titres, le livre, la citation, les liens et les sources affichées.
- **La voix est l'horloge.** `mix.py` pose chaque phrase sur la grille de la musique : une scène s'ouvre sur un temps, un déplacement de caméra dure un temps, la vidéo finit sur une barre de mesure.
- **Le décor est un plan 3D** rendu par Blender (`plate.py`) : la feuille du portrait qui se retourne, la ligne de sol, les racines qui poussent, la caméra qui se déplace. Aplats aux couleurs de la charte, sans lumière ni ombre.
- **Le texte est posé dessus** par HyperFrames (`template.html`) et suit la caméra image par image.
- Les dossiers `NN-auteur/` sont des dossiers de travail. Ce qui s'y régénère n'est pas versionné (voir `.gitignore`).
