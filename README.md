# Catalogue des plans de cordage

Un catalogue **ouvert** des plans de cordage des raquettes de tennis, alimenté par les joueurs et les cordeurs. Il
sert de base partagée à l'application Android **Tennis Compagnon** : choisir une raquette du catalogue remplit son
tamis, son plan et sa longueur de corde, et le tutoriel de cordage montre son plan.

Les bases de plans de référence (USRSA, ERSA) sont propriétaires. Celle-ci est libre : chacun peut la lire, la
réutiliser et la corriger.

*English below.*

## Ce qu'il contient

Une fiche par raquette, dans `rackets/<marque>/<modèle>.yaml` : un fichier texte lisible, dont l'historique Git garde
chaque modification et son auteur.

```yaml
# Wilson Blade 98 16x19 v10
brand: Wilson
model: Blade 98 16x19 v10
year: 2026
pattern: {mains: 16, crosses: 19}
mains_start: head
tension:
  kg: [21, 26]
  lb: [47, 57]
mains_skip: [8H, 8T]
one_piece:
  length_m: 11.0
  mains:
    tie_off: [6H]
  crosses:
    start: 8H
    tie_off: [7T]
source:
  type: manufacturer
  url: https://storage.googleapis.com/wilson-public/stringing/20260306_Blade_v10_98_16x19_StringingInstructions.pdf
status: proposed
```

- **Les trous** se comptent depuis le centre de la tête (**H**, *head*) ou de la gorge (**T**, *throat*), de chaque
  côté, en suivant le cadre : `8H` est le huitième trou depuis le centre de la tête. C'est la notation de Wilson et
  du livret de cordage de l'application ; les fiches qui numérotent autrement (HEAD : de 1 au centre de la gorge
  jusqu'au centre de la tête) sont converties.
- **Le format** est décrit par [schema/racket.schema.json](schema/racket.schema.json) : marque, modèle, année,
  tamis (cm² et in²), plan, **départ des montants** (`mains_start` : `head`, en tête, ou `throat`, à la gorge),
  fourchette de tension, trous sautés et partagés, nœuds et longueurs en une corde et en deux cordes, source, statut
  et contributeurs.
- **Le statut** : `proposed` (proposée) tant que personne ne l'a vérifiée ; `verified` (vérifiée) une fois confirmée
  par la fiche du fabricant ou par plusieurs cordeurs.

## L'amorce

Les premières fiches (décembre 2026) sont tirées des fiches de cordage publiées par les fabricants, par
[tools/seed.py](tools/seed.py) :

| Source | Fiches |
| - | - |
| Fiches de cordage Wilson ([wilson.com](https://www.wilson.com/en-us/pages/tennis-stringing-instructions)) | 83 |
| *HEAD Tennis Stringing Instructions 2021* | 26 |
| Fiche HEAD Radical MP 2023 | 1 |
| Site de Tecnifibre (plan et tamis seulement) | 1 |

Toutes sont `proposed` : extraites automatiquement, elles restent à comparer à la fiche du fabricant. Les valeurs
sont reprises telles que le fabricant les imprime, même quand ses kilos et ses livres ne se correspondent pas (une
note le dit). Laissées de côté pour l'instant : 96 fiches Wilson dont le texte est dessiné (illisible sans
reconnaissance de caractères), une fiche HEAD au texte désordonné, et deux pages HEAD qui donnent une seconde
version, différente, des Speed MP et Speed Pro.

Les documents des fabricants ne sont pas copiés ici : chaque fiche n'en reprend que les faits, avec le lien vers sa
source.

## Contribuer

Proposer un plan, corriger une fiche ou signaler une erreur : un formulaire sur GitHub
([nouvelle demande](https://github.com/Anthill-Software/tennis-compagnon-catalog/issues/new/choose)), ou une *pull
request* ; voir [CONTRIBUTING.md](CONTRIBUTING.md). Depuis l'application, il suffira de lier son compte GitHub. Chaque proposition est contrôlée automatiquement, puis validée
par un mainteneur.

```sh
pip install pyyaml jsonschema
python3 tools/check.py      # format, champs obligatoires, cohérence du plan
```

## Le paquet de l'application

À chaque modification de `main`, GitHub Actions contrôle toutes les fiches, puis publie le paquet que l'application
télécharge quand le réseau est là :
[catalog.json](https://github.com/Anthill-Software/tennis-compagnon-catalog/releases/download/catalog/catalog.json)
(toutes les fiches en un fichier, chacune avec son identifiant, son chemin sans extension). L'application en embarque
aussi une copie, pour fonctionner sans réseau. Le lire ne demande aucun compte.

```sh
python3 tools/package.py    # écrit dist/catalog.json
```

## Licence

Les données du catalogue sont publiées sous licence [Creative Commons Attribution 4.0 International](LICENSE)
(CC BY 4.0) : réutilisables par tous, à condition de citer le catalogue et ses contributeurs.

---

## English

An **open** catalogue of tennis racket stringing patterns, fed by players and stringers: the shared base of the
Android app **Tennis Compagnon**. One sheet per racket in `rackets/<brand>/<model>.yaml`, described by
[schema/racket.schema.json](schema/racket.schema.json). Holes are counted from the centre of the head (**H**) or of the
throat (**T**), on each side, as Wilson does.

The first sheets come from the manufacturers' published stringing instructions (Wilson, HEAD, Tecnifibre), extracted
by [tools/seed.py](tools/seed.py); all are `proposed` until checked against the manufacturer's sheet. Protected
databases (USRSA, ERSA) are never copied: see [CONTRIBUTING.md](CONTRIBUTING.md). Data under
[CC BY 4.0](LICENSE).
