# Contribuer au catalogue

Merci de partager vos plans de cordage. Une fiche juste aide tous ceux qui cordent la même raquette.

*English below.*

## Ce qui est accepté

Seulement deux sources :

1. **la fiche de cordage du fabricant** (« stringing instructions »), donnée par son lien, son titre ou une photo ;
2. **vos propres relevés** : une raquette que vous avez cordée ou décordée vous-même, photographiée avant la coupe.

**Jamais une base protégée** : ni la base de l'USRSA, ni celle de l'ERSA, ni une copie de leurs fiches (sur un site de
revendeur, un forum, une appli…). Leurs données ne sont pas libres.

## La certification

Chaque proposition vaut certification :

> Je certifie que cette fiche vient de la fiche de cordage du fabricant ou de mes propres relevés, que je n'ai rien
> copié d'une base protégée (USRSA, ERSA ou leurs reprises), et j'accepte qu'elle soit publiée sous licence CC BY 4.0
> avec mon nom de compte parmi les contributeurs.

## Proposer une fiche

- **Depuis l'application** Tennis Compagnon : liez votre compte GitHub, puis « Proposer ce plan » ou « Signaler une
  erreur » depuis une fiche. La proposition part sur GitHub en votre nom.
- **Directement sur GitHub** : copiez une fiche voisine dans `rackets/<marque>/`, adaptez-la, et ouvrez une *pull
  request*. Remplissez au moins `brand`, `model`, `pattern`, `source` et `status: proposed` ; ajoutez votre compte dans
  `contributors`.

Les trous se comptent depuis le centre de la tête (`H`) ou de la gorge (`T`), de chaque côté : `8H`, `7T`. Si votre
fiche numérote autrement, convertissez, ou décrivez-le dans `notes` : un mainteneur s'en chargera.

## Avant d'envoyer

```sh
pip install pyyaml jsonschema
python3 tools/check.py
```

Le contrôle vérifie le format, les champs obligatoires et la cohérence du plan (aucun trou au-delà du cadre,
fourchette de tension dans le bon ordre, kilos et livres qui se correspondent). Il tourne aussi sur chaque
proposition ; un mainteneur la valide ensuite. Une fiche devient `verified` quand elle est confirmée par la fiche du
fabricant ou par plusieurs cordeurs.

---

## English

Only two sources are accepted: **the manufacturer's stringing instructions**, or **your own measurements**. Never a
protected database (USRSA, ERSA) or a copy of it. Each proposal certifies:

> I certify that this sheet comes from the manufacturer's stringing instructions or from my own measurements, that I
> copied nothing from a protected database (USRSA, ERSA or their copies), and I agree to its publication under
> CC BY 4.0 with my account name among the contributors.

Propose from the Tennis Compagnon app (link your GitHub account), or open a pull request with a sheet in
`rackets/<brand>/`. Holes are counted from the centre of the head (`H`) or of the throat (`T`). Run
`python3 tools/check.py` before sending.
