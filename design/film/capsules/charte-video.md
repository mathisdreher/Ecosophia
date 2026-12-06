# Ecosophia · capsules vidéo — style et scénario communs

Valable pour les 24 vidéos de décembre et pour leur reprise sur les fiches auteur. Complète `design/brand.md` (section « Video capsules ») sans le contredire.

**Aucune référence au calendrier dans la vidéo** : ni numéro, ni « porte », ni « demain », ni mot de Noël, à l'image comme dans la voix. Le calendrier vit dans les posts. Une vidéo se regarde telle quelle en juillet sur une fiche auteur.

## Direction

- **Produit.** Une personne vous met un livre d'écologie politique entre les mains, en une minute, et vous dit qui l'a écrit.
- **Caractère.** Feutré, exact, à voix basse.
- **Monde.** Une table de lecture la nuit : une feuille de papier, du graphite, la terre sous la table.
- **Deux moments.** Le portrait au crayon sur sa feuille claire, seul élément lumineux de l'image. Puis la phrase lue, seule à l'écran, en Fraunces italique.
- **Signature.** La ligne de sol. Au-dessus, l'auteur et son livre. Dessous, les preuves : citations, sources, liens. Elle est tracée en premier et reste en dernier.

## Ce qu'on garde de Busnel, ce qu'on laisse

| On garde | On laisse |
|---|---|
| Ouvrir sur une scène datée, pas sur une idée | Les superlatifs (« chef-d'œuvre », « magnifique ») : la charte demande de cartographier, pas de noter |
| Donner le nom après la scène | Le « je » : la voix dit « vous », jamais « moi » |
| Tenir le livre : titre, année, ce qu'il fait | Le résumé de l'œuvre entière |
| Lire une phrase, une seule, mot pour mot | Les citations sans page |
| Dire qui lui a répondu | Le verdict |
| Finir en s'adressant au spectateur (« Relisez la phrase ») | L'appel à s'abonner |

## Format

- 1080 × 1920, 30 images/s, 55 à 65 s, en français.
- Tout texte tient dans la zone commune à TikTok, Reels et Shorts : x 120–888, y 288–1248, et x 120–780 sous y 840. D'où une colonne alignée à gauche.
- Sous y 1248 (là où les applications posent leurs boutons), seulement la terre et les racines.
- Sous-titres incrustés, toujours au même endroit (y 1040–1144), deux lignes au plus.
- Un seul montage, le même pour le post et pour la fiche auteur.

## Couleur

Thème Forêt de nuit, aplats, aucun dégradé, aucune lueur, aucune ombre.

| Rôle | Jeton | Valeur |
|---|---|---|
| Fond au-dessus du sol | `paper` | `#11150f` |
| Fond sous le sol | `humus-soft` | `#2b2016` |
| Texte | `ink` | `#ece6d8` |
| Dates, sources, méta | `ink-muted` | `#aca391` |
| Ligne de sol | `ink`, 3 px | |
| Feuille du portrait et page de titre | `paper` jour, encre `ink` jour | `#f3eee3`, `#2a2219` |
| Accent : mention « Sourcé », mots relus, spores au bout des racines | `moss` | `#9cc47a` |
| Racines et hyphes | `mycelium` | `#d8cba9` |
| Couche ou école | sa couleur, toujours avec son nom | `humus`, `branch-*` |

`lichen` n'apparaît que si une ligne simulée est montrée, avec la mention « Simulé » pendant toute sa durée. Ces capsules n'en contiennent pas.

## Typographie

| Usage | Police | Corps |
|---|---|---|
| Nom de l'auteur | Fraunces 500 | 80 |
| La phrase lue | Fraunces italique 400 | 120 |
| Titres de livres, accroche, ligne de fin | Fraunces 500 | 44–60 |
| Sous-titres (la voix) | Instrument Sans 500 | 42 |
| Dates, sources, URL, QID | IBM Plex Mono 400 | 28–30 |
| Mention « Sourcé » | Instrument Sans 600, capitales | 28 |

Rien sous 28 px. L'italique sert à la citation mot pour mot, à rien d'autre.

## Le décor

L'image est un seul plan en 3D, rendu dans Blender : une coupe dans le sol. Au-dessus de la ligne, la nuit et la feuille du portrait. Dessous, la terre, les racines et le mycélium. Toutes les surfaces sont des aplats aux couleurs de la charte, sans lumière ni ombre portée. Ce que la 3D apporte, c'est la caméra : déplacements, parallaxe, flou de mouvement, profondeur de champ.

- **La feuille** (768 × 512, coupe feuille : coins haut-droit et bas-gauche arrondis). Le portrait au recto, avec sa mention « dessin généré » ; la page de titre du livre au verso.
- **La ligne de sol** (y 1160 au repos). Sous elle, la source de ce qui est à l'écran.
- **Les racines** : elles poussent sous la ligne pendant toute la vidéo et servent de barre de progression. Une spore mousse marque le bout de chaque racine principale.
- **Le mycélium** : sous le portrait, une petite feuille par auteur lié.
- **Au loin**, des troncs à peine plus clairs que la nuit ; **devant l'objectif**, quelques poussières floues. Ils ne servent qu'à donner de la profondeur quand la caméra se déplace.
- **Le bloc titre** (y 892–1028) et **les sous-titres** (y 1040–1144) : du texte posé sur l'image, une information à la fois.
- **Le mot-symbole** : à la fin, il pousse depuis la ligne de sol, sa propre ligne posée sur celle de l'image.

## Mouvement

- Les objets poussent ou se retournent sur place. Rien n'entre en volant, rien ne rebondit. C'est la caméra qui voyage.
- **Quatre déplacements de caméra**, toujours les mêmes, chacun dure un temps de la musique et se pose quand la voix reprend :
  1. vers la phrase : travelling latéral jusqu'à un sol nu ;
  2. vers le fil : plongée en diagonale sous le sol, sous le portrait ;
  3. retour au portrait : remontée ;
  4. vers la fiche : travelling latéral de l'autre côté.
- Au repos, la caméra avance très lentement (2 à 3,5 %). Elle zoome autour de la marge gauche et de la ligne de sol : la ligne ne bouge pas à l'écran.
- **La feuille se retourne une fois**, au moment du livre : le portrait part de profil, la page de titre arrive. Les petites feuilles du mycélium arrivent de la même façon.
- Texte : flou 8 px → 0 et opacité, 0,28 s à l'entrée, 0,18 s à la sortie. Un titre posé ne bouge plus. Le texte sort avant chaque déplacement et revient après.
- La phrase lue apparaît mot à mot, calée sur la voix.
- Une hyphe se trace de celui qui a influencé vers celui qui a reçu. Points et deux flèches pour un dialogue, trait plein et une flèche pour une influence, petites croix pour une critique.

## Le scénario commun : sept temps

| # | Temps | Durée | La voix | L'image |
|---|---|---|---|---|
| 1 | La scène | 7–8 s | Une date, un lieu, un geste. Pas encore de nom | Le portrait, la date, une ligne d'accroche, dès la première image |
| 2 | Le nom | 8–10 s | « Il s'appelle… » et deux ou trois faits | Le nom, les dates, la couche ou l'école |
| 3 | Le livre | 10–12 s | Le titre, l'année, ce que le livre fait | La feuille se retourne : page de titre |
| 4 | La phrase | 8–9 s | Une phrase d'annonce, un silence, puis la citation, lentement | Travelling vers un sol nu. La citation seule, « Sourcé », la référence sous le sol |
| 5 | Le fil | 10–12 s | Qui il a lu, qui lui a répondu | La caméra plonge sous le portrait : deux liens du mycélium, datés |
| 6 | Relire | 6–8 s | Ce que la phrase dit, sans la juger | La caméra remonte au portrait, la phrase en petit, trois mots passent en mousse |
| 7 | La fiche | 5–7 s | « Sa fiche et ses sources sont sur Ecosophia. » | Travelling de l'autre côté. Le mot-symbole pousse sur la ligne de sol |

Budget : 130 à 140 mots. Au-delà, on dépasse 65 s.

## Règles d'écriture

- Phrases courtes, au présent. Une idée par phrase.
- Chaque fait a une source avant d'entrer dans le script : la fiche du corpus, ou une référence qu'on ajoute à `data/sources.yaml`.
- La citation fait 25 mots au plus et porte sa page (règle du validateur du dépôt). Sans citation vérifiée, le temps 4 affiche une graine du corpus, sans guillemets ni italique, avec la mention « Paraphrase ».
- Le temps 5 ne montre que des liens présents dans `data/links.yaml`.
- Pas de point d'exclamation, pas d'emoji, pas de « révolutionnaire », pas de classement.
- Auteurs vivants : rien sur la vie privée, seulement le travail publié.

## Son

- **Voix** : ElevenLabs, une seule pour toute la série, débit posé (`voice.py`). Tant que la prise n'existe pas, une voix locale provisoire (Kokoro) tient la place.
- **Musique** : un seul lit pour les 24 vidéos, piano feutré et cordes tenues, 72,7 battements par minute. Il est bouclé sur huit mesures.
- **Tout est calé sur la musique** (`mix.py`) :
  - une scène s'ouvre sur un temps ; dans une scène, une phrase commence sur un demi-temps ;
  - un déplacement de caméra dure exactement un temps et se pose quand la voix reprend ;
  - la citation a son propre temps, après un silence ;
  - la vidéo finit sur une barre de mesure.
- **Niveaux** : voix à −16 LUFS ; musique 17 dB sous la voix quand elle parle, un peu remontée entre les scènes ; la musique se retire sous la phrase d'annonce et revient avec la plongée qui suit la citation. La citation se dit presque sans musique. Crête à −1,5 dBTP au plus.
- La voix est l'horloge : `mix.py` écrit `assets/voice/timings.json`, et l'image entière (texte, caméra, racines) se recale dessus.

## Fabrication

```
episodes/NN-auteur.json   le script et les données d'une vidéo (seul fichier à écrire)
voice.py                  la voix (ElevenLabs, ou Kokoro en attendant)
music/                    le lit musical et sa grille de temps
mix.py                    pose la voix sur les temps → timings.json, voice.wav, music.wav
build.py                  épisode + gabarit → NN-auteur/index.html et plate/timeline.json
plate.py                  Blender : rend le plan 3D image par image
template.html             le gabarit commun du texte posé sur l'image
```

```bash
python3 voice.py episodes/01-elisee-reclus.json --kokoro        # ou --voice <id ElevenLabs> --tag <nom>
python3 mix.py   episodes/01-elisee-reclus.json                 # ou --voice <nom>
python3 build.py episodes/01-elisee-reclus.json
blender -b -P plate.py -- 01-elisee-reclus --frames 1 1858      # environ 1 h 40 sur 8 cœurs, sans carte graphique
python3 plate_encode.py 01-elisee-reclus
npx hyperframes render 01-elisee-reclus -o 01-elisee-reclus.mp4
```

Changer la voix change les durées : il faut alors relancer `mix.py`, `build.py` et le rendu Blender.
