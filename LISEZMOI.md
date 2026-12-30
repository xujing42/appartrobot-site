# AppartRobot — site prêt à mettre en ligne

## Contenu
- `site/` : le site complet (accueil, 3 guides, « Ma méthode », mentions légales, style). C'est ce dossier qu'on met en ligne.
- `config.json` : ton nom de domaine et tes liens affiliés.
- `configurer.py` : remplit le site à partir de `config.json`.

## Mettre en ligne (une seule fois)
1. Achète un nom de domaine (par exemple chez OVHcloud, Gandi ou Cloudflare).
2. Crée un compte gratuit Cloudflare Pages (ou Netlify) et dépose le dossier `site/`.
3. Relie ton domaine au site dans Cloudflare Pages.
4. Complète les mentions légales (`site/mentions-legales.html`) : ton nom, ton statut, ton adresse, ton e-mail et les coordonnées de l'hébergeur.
5. Écris ton domaine dans `config.json`, puis lance `python3 configurer.py` et redépose `site/`.

## Ajouter les liens affiliés (après acceptation)
Les boutons « Voir le prix du jour » restent cachés tant qu'il n'y a pas de lien.
1. Une fois accepté dans un programme (Roborock, Dreame…), crée le lien vers la fiche du modèle.
2. Colle-le dans `config.json` à la bonne clé (`roborock-saros-20`, `roborock-qrevo-curv-2-pro`, `dreame-x60-pro`).
3. Lance `python3 configurer.py` et redépose `site/`.

## Avant de publier
Revérifie les prix du jour cités dans les guides (ils datent du 16/12/2026).

## Le design
- `dessins.py` crée les dessins de `site/img/`. Un guide sans dessin utilise `defaut.svg`.
- `configurer.py` ajoute tout seul l'en-tête, le pied de page, le dessin et le sommaire des guides, et l'image des cartes de l'accueil.
- `site/accueil.js` contient les chiffres de l'outil de l'accueil : à corriger en même temps que les guides.
