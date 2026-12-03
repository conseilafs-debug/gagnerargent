# GagnerPlus 2027 — guide de mise en ligne

Site éditorial statique (HTML/CSS/JS, sans serveur ni compilation). Prêt pour GitHub + Cloudflare Pages.
Aucun nom de domaine n'est réservé ni configuré. Les URL du sitemap/canonical utilisent une adresse **provisoire** (`https://gagnerplus-2027.pages.dev`) à remplacer (voir §7).

## 1. Créer le dépôt GitHub
Sur github.com : **New repository** → nom au choix (ex. `gagnerplus`) → *Private* ou *Public* → créer sans README.

## 2. Quels fichiers envoyer
**Tout le contenu de ce dossier** (index.html, dossiers articles/, categories/, budget/, temps/, assets/, tools/, robots.txt, sitemap.xml, _headers, favicon.svg, 404.html…). Depuis un terminal :
```
git init && git add . && git commit -m "Premier site"
git branch -M main
git remote add origin https://github.com/VOTRE-COMPTE/gagnerplus.git
git push -u origin main
```
(ou « Add file → Upload files » sur GitHub).

## 3. Connecter GitHub à Cloudflare Pages
Cloudflare → **Workers & Pages → Create → Pages → Connect to Git** → choisir le dépôt.

## 4. Branche
Production branch : **main**.

## 5. Commande de build
**Aucune** (laisser vide / « None »). Framework preset : *None*.

## 6. Répertoire de sortie
**`/`** (la racine du dépôt ; vous pouvez aussi laisser vide).

## 7. Mettre à jour le site / changer d'adresse
Modifier, `git commit`, `git push` : Cloudflare redéploie seul.
Quand vous aurez votre domaine, régénérez les URL (canonical, sitemap, robots, Open Graph) :
```
python3 tools/build.py https://votre-domaine.fr
```
puis commit + push. Le domaine personnalisé se branche ensuite dans Cloudflare Pages → Custom domains (à faire plus tard).

## 8. Ajouter un article
Ouvrir `tools/content/articles_c.py` (ou un autre fichier d'articles) et copier un bloc `A(slug=..., ...)`. Champs : slug, cat, title (≤ 45 car. idéal), h1, desc (≤ 155 car.), steps (illustration), related, body (mini-Markdown : `##`, `###`, `-`, tableaux `|`, `> note`, `[[slug|texte]]` pour un lien interne), faq, concl. Puis `python3 tools/build.py` et `python3 tools/check.py` (liens, titres, H1, JSON-LD). Le sitemap est mis à jour automatiquement.
Les 50 méthodes se modifient dans `tools/content/methods.py`.

## 9. Modifier les mentions légales
Texte dans `tools/content/pages_extra.py` (`MENTIONS_MD`), puis rebuild. Le nom du site affiché vient de `CFG["SITE_NAME"]` dans `tools/lib.py`.

## 10. Brancher Google AdSense (phase 3)
Dans `assets/js/config.js` : renseigner `ADSENSE_CLIENT` (ca-pub-…) et un identifiant de bloc par emplacement dans `ADSENSE_SLOTS` (`article-top`, `article-mid`, `sidebar`). Les emplacements restent masqués tant qu'ils sont vides, et ne se chargent qu'après consentement « Publicité ». Le bandeau cookies s'affiche automatiquement dès qu'AdSense ou des statistiques sont configurés. Attention : pour diffuser de la publicité dans l'UE, Google exige une plateforme de consentement certifiée ; prévoyez-la (ou le message Google) et mettez à jour la politique de confidentialité et la page Cookies.

## 11. Brancher une newsletter
Créer un formulaire chez le service choisi (Brevo, MailerLite, Buttondown…), copier son URL d'envoi (action) dans `NEWSLETTER_ENDPOINT` de `config.js`. Même principe pour le formulaire de contact (`CONTACT_ENDPOINT`, ex. Formspree). Le message « pas encore connecté » disparaît alors. Citez ensuite le service dans la politique de confidentialité.

## 12. Ajouter plus tard des produits numériques
Compléter `RESSOURCES_MD` (page Ressources) et créer des pages produit sur le modèle des pages existantes (fonction `simple_page` dans `tools/build.py`). Aucun produit n'est annoncé aujourd'hui.

## Contrôles
`python3 tools/check.py` vérifie liens internes, ancres, titres/descriptions uniques, H1, JSON-LD.
Le dossier `tools/` est public avec le site (sans donnée sensible).
