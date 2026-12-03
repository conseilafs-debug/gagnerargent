# -*- coding: utf-8 -*-
"""50 méthodes. Format d'une ligne :
id|nom|famille|mode|coutMin|coutTexte|difficulté(1-3)|h/sem|palier(1-3)|compétences|apprendre(0/1)|seul(0/1)|domicile(0/1)|article|description|avantage|inconvénient
Palier : 1 = quelques dizaines d'euros possibles, 2 = complément régulier possible, 3 = activité professionnelle possible.
Valeurs indicatives, sans garantie : les résultats varient fortement."""

FAMILIES = {
    "services": "Services en ligne et freelance",
    "contenu": "Contenus, audience et produits numériques",
    "ia": "Services liés à l'IA et à l'automatisation",
    "local": "Services et activités locales",
    "objets": "Objets, artisanat et matériel",
}

RAW = """
redaction-web|Rédaction web freelance|services|web|0|0 € (un ordinateur suffit)|2|8|3|ecriture,marketing|1|1|1|vendre-ses-competences-sur-internet|Écrire des articles, fiches produits ou pages de site pour des entreprises et des éditeurs.|Peu de matériel, demande récurrente des sites et des TPE.|Les premiers tarifs sont souvent bas et la concurrence est forte.
creation-sites|Création de sites pour petites structures|services|web|0|0 à 100 € (outils et hébergement)|3|10|3|informatique,graphisme,marketing|1|1|1|creer-un-site-qui-rapporte|Concevoir des sites vitrines pour artisans, associations ou commerces locaux.|Offre claire, valeur visible pour le client, missions récurrentes (maintenance).|Il faut maîtriser des outils techniques et gérer la relation client.
creation-contenu-entreprises|Création de contenu pour entreprises|services|web|0|0 à 50 €|2|8|3|ecriture,graphisme,marketing|1|1|1||Produire textes, visuels ou posts pour des marques qui manquent de temps.|Se combine bien avec d'autres services (réseaux, newsletters).|Demande de la régularité et de la compréhension de chaque client.
community-management|Community management|services|web|0|0 € (outils gratuits au départ)|2|8|3|marketing,ecriture,relationnel|1|1|1||Animer les comptes sociaux d'une TPE ou d'un commerce local.|Besoin réel chez les petits commerces ; revenus récurrents possibles.|Disponibilité attendue, résultats mesurables mais lents à obtenir.
assistance-virtuelle|Assistance virtuelle|services|web|0|0 € (ordinateur, connexion)|2|10|3|organisation,relationnel,informatique|1|1|1||Gérer à distance agenda, e-mails, factures ou tâches administratives pour un indépendant.|Compétences de bureau déjà utiles ; clients fidèles possibles.|Il faut inspirer confiance et respecter la confidentialité.
microservices|Microservices en ligne|services|web|0|0 à 30 €|1|5|1|ecriture,graphisme,informatique|0|1|1||Proposer de petites prestations à prix fixe (relecture, mise en page, retouche, saisie).|Démarrage rapide, test d'une offre sans gros engagement.|Les prix sont souvent bas ; la visibilité est difficile au départ.
traduction|Traduction freelance|services|web|0|0 à 50 €|3|8|3|langues,ecriture|1|1|1||Traduire documents, sites ou sous-titres entre deux langues que vous maîtrisez vraiment.|Compétence rare à bon niveau ; missions variées.|Exige un très bon niveau ; la traduction automatique pèse sur certains marchés.
relecture-correction|Relecture et correction de textes|services|web|0|0 € (un bon dictionnaire et un correcteur)|2|6|2|ecriture|0|1|1||Corriger orthographe, grammaire et cohérence pour auteurs, étudiants et entreprises.|Très accessible si vous maîtrisez la langue ; flexible.|Le prix à la page est souvent comprimé ; les outils automatiques concurrencent le bas de gamme.
creation-graphique|Création graphique (logos, visuels)|services|web|0|0 à 100 €|3|10|3|graphisme,marketing|1|1|1||Réaliser logos, supports de communication et visuels pour réseaux sociaux.|Portfolio visuel facile à montrer ; forte demande des petites structures.|Marché concurrentiel ; il faut gérer les retours et révisions des clients.
montage-video|Montage vidéo à la demande|services|web|0|0 à 100 €|3|10|3|informatique,graphisme|1|1|1||Monter des vidéos pour créateurs et entreprises (rythme, sous-titres, formats courts).|Besoin récurrent des créateurs ; fichiers livrables à distance.|Ordinateur assez puissant souvent nécessaire ; délais serrés.
transcription|Transcription et sous-titrage|services|web|0|0 € (ordinateur, casque)|1|6|1|ecriture,langues|0|1|1||Transformer des enregistrements audio ou vidéo en texte ou sous-titres.|Aucun diplôme requis ; démarrage simple.|Les outils automatiques tirent les prix vers le bas ; travail répétitif.
secretariat-distance|Secrétariat à distance|services|web|0|0 € (ordinateur, outils bureautiques)|2|10|3|organisation,relationnel|0|1|1||Taper des courriers, gérer des dossiers et des rendez-vous pour des professionnels.|Compétences administratives transférables ; clientèle locale ou en ligne.|Il faut trouver des clients réguliers et rester rigoureux.
cours-visio|Soutien scolaire en visioconférence|services|web|0|0 € (ordinateur, webcam)|2|6|2|enseignement,relationnel|0|1|1||Aider des élèves ou étudiants dans une matière que vous maîtrisez, à distance.|Demande stable et saisonnière ; vous fixez vos horaires.|Disponibilité en soirée ou le week-end ; le bouche-à-oreille compte beaucoup.
tutorat-competences|Tutorat de compétences (langues, informatique, outils)|services|mixte|0|0 à 50 €|2|5|2|enseignement,informatique,langues|1|1|1||Enseigner à des adultes une compétence concrète : Excel, anglais, outils numériques.|Valorise l'expérience ; prix horaire souvent supérieur aux services basiques.|Il faut savoir pédagogiquement structurer et trouver des élèves.
newsletter|Création de newsletter|contenu|web|0|0 à 20 € (outil d'envoi gratuit au départ)|2|5|2|ecriture,marketing|1|1|1|plusieurs-sources-de-revenus|Publier régulièrement à une audience abonnée, puis monétiser via sponsoring ou produits.|Audience qui vous appartient ; fidélité forte à long terme.|Les revenus arrivent tard ; demande de régularité sur des mois.
blogging|Blog ou site éditorial|contenu|web|0|20 à 100 € (hébergement, nom de domaine)|3|8|3|ecriture,informatique,marketing|1|1|1|vivre-d-un-site-internet|Créer un site de contenu utile sur un sujet précis, référencé dans Google.|Actif durable ; plusieurs formes de monétisation possibles.|Le référencement est lent et incertain ; il faut souvent plusieurs mois avant les premiers visiteurs.
youtube|Chaîne YouTube|contenu|web|0|0 à 300 € (selon matériel)|3|10|3|ecriture,photo,marketing|1|1|1||Publier des vidéos sur un thème pour construire une audience.|Format puissant pour expliquer et démontrer.|Production chronophage ; revenus publicitaires possibles seulement avec une audience importante.
podcast|Podcast|contenu|web|0|0 à 150 €|2|6|2|ecriture,relationnel|1|0|1||Enregistrer des épisodes audio sur un sujet et bâtir une audience fidèle.|Matériel léger ; format qui crée de la proximité.|Croissance lente ; monétisation difficile au début.
createur-reseaux|Créateur de contenu sur les réseaux sociaux|contenu|web|0|0 à 100 €|2|10|2|photo,marketing,ecriture|1|1|1||Publier du contenu régulier sur une plateforme pour constituer une audience.|Démarrage gratuit ; opportunités de partenariats possibles.|Algorithmes changeants ; résultats très inégaux ; forte dépendance aux plateformes.
produits-numeriques|Vente de produits numériques (checklists, guides)|contenu|web|0|0 à 50 €|2|8|2|ecriture,organisation,graphisme|1|1|1|creer-un-site-qui-rapporte|Créer un document réutilisable (guide, checklist, tableau) et le vendre en ligne.|Coût marginal faible : un même produit peut être vendu plusieurs fois.|Il faut une audience ou une visibilité ; la création initiale prend du temps.
templates|Modèles et templates (tableurs, CV, plannings)|contenu|web|0|0 à 30 €|2|6|2|organisation,informatique,graphisme|1|1|1||Concevoir des modèles prêts à l'emploi pour un public précis.|Valeur concrète et rapide à comprendre pour l'acheteur.|Marché encombré ; il faut se différencier par la qualité et un public ciblé.
ebooks|Ebooks et guides PDF|contenu|web|0|0 à 50 €|2|10|2|ecriture|1|1|1||Rédiger un guide approfondi sur un sujet que vous connaissez bien.|Valorise une expertise ; produit réutilisable.|Rédaction longue ; la promotion est souvent le vrai défi.
formations-en-ligne|Formations en ligne|contenu|web|50|50 à 500 € (matériel, plateforme)|3|12|3|enseignement,ecriture,marketing|1|1|1||Structurer une expertise en parcours pédagogique vendu en ligne.|Fort potentiel quand l'expertise est reconnue.|Gros investissement en temps ; il faut convaincre et accompagner.
print-on-demand|Impression à la demande (affiches, objets)|objets|web|0|0 à 50 €|2|6|2|graphisme|1|1|1||Créer des designs vendus sur des produits imprimés à la commande.|Pas de stock à gérer.|Marges faibles, concurrence forte, conformité des droits des visuels à vérifier.
etudes-remunerees|Études et tests rémunérés|services|web|0|0 €|1|3|1|aucune|0|1|1||Répondre à des enquêtes ou tester des sites contre une petite rémunération.|Accessible à tous, sans compétence particulière.|Gains très faibles ; attention aux sites douteux qui demandent de payer.
banques-images|Contribution à des banques de photos ou vidéos|objets|web|0|0 à 500 € (selon matériel déjà possédé)|2|6|1|photo|1|1|1||Proposer vos photos ou vidéos à des plateformes qui les revendent sous licence.|Revenus possibles sur des contenus déjà réalisés.|Marché saturé ; la part reversée est faible ; qualité technique exigée.
achat-revente|Achat-revente d'objets d'occasion|objets|mixte|50|50 à 500 € (stock de départ)|2|8|2|marketing,organisation|1|1|1||Acheter des objets sous-cotés et les revendre sur des plateformes.|Démarrage progressif ; vous testez vite ce qui se vend.|Immobilise de l'argent ; temps de tri et d'envoi ; réglementation à vérifier selon l'ampleur.
boutique-niche|Boutique en ligne de niche|objets|web|500|500 à 3 000 € (stock, site, marketing)|3|15|3|marketing,informatique|1|0|1||Vendre un type de produits précis à un public ciblé via votre propre site.|Contrôle de la marque et de la relation client.|Risque financier, logistique, service après-vente, forte concurrence.
social-local|Gestion de réseaux pour commerces locaux|services|mixte|0|0 à 50 €|2|8|3|marketing,relationnel,photo|1|1|1||Aider les commerçants de votre ville à communiquer en ligne.|Proximité, confiance, bouche-à-oreille.|Les budgets des commerces sont souvent serrés ; il faut démontrer l'utilité.
cv-linkedin|Rédaction de CV, lettres et profils professionnels|services|web|0|0 €|1|5|1|ecriture,relationnel|0|1|1||Aider des particuliers à présenter clairement leur parcours.|Aide concrète ; clientèle de proximité ou en ligne.|Résultats dépendants du marché de l'emploi ; confiance à construire.
automatisation-tpe|Automatisation de tâches pour petites entreprises|ia|web|0|0 à 100 €|3|10|3|informatique,organisation|1|1|1|utiliser-l-ia-pour-developper-une-activite|Relier des outils pour automatiser des tâches répétitives (factures, e-mails, tableaux).|Valeur claire : le client gagne du temps.|Il faut comprendre les besoins métier ; les outils changent vite.
contenus-ia-relus|Rédaction assistée par IA, relue et corrigée|ia|web|0|0 à 30 €|2|8|2|ecriture,marketing|1|1|1|20-services-avec-l-ia|Produire des contenus plus vite avec l'IA, puis les vérifier et les adapter vous-même.|Gain de temps possible sur les brouillons.|Le contrôle humain est indispensable ; la qualité fait la différence.
outils-ia-tpe|Mise en place d'outils IA pour TPE|ia|mixte|0|0 à 100 €|3|8|3|informatique,relationnel|1|1|1|utiliser-l-ia-pour-developper-une-activite|Installer et paramétrer des assistants IA ou outils d'automatisation chez des clients.|Besoin croissant chez les petites structures.|Exige une vraie expertise et des garanties sur les données du client.
formation-ia|Ateliers et accompagnement à l'IA|ia|mixte|0|0 à 100 €|3|6|3|enseignement,informatique,relationnel|1|1|1|20-services-avec-l-ia|Former particuliers ou professionnels à utiliser l'IA de façon utile et prudente.|Demande de pédagogie et de conseils concrets.|Sujet qui évolue vite ; il faut rester à jour.
visuels-ia|Création de visuels assistée par IA|ia|web|0|0 à 30 €|2|6|2|graphisme|1|1|1|20-services-avec-l-ia|Produire des illustrations ou visuels avec l'IA, retouchés et adaptés à un besoin précis.|Rapide pour tester des concepts.|Droits d'usage, originalité et qualité à vérifier ; marché saturé.
services-personne|Services à la personne (ménage, repassage)|local|local|0|0 à 100 € (produits, matériel)|1|8|2|organisation,relationnel|0|1|0||Proposer des services de ménage ou d'entretien à des particuliers.|Demande locale constante ; démarrage rapide.|Travail physique ; certaines activités ont des règles particulières à vérifier.
garde-animaux|Garde et promenade d'animaux|local|local|0|0 à 50 €|1|6|1|relationnel|0|1|0||Garder ou promener les animaux de vos voisins.|Facile à lancer ; peut plaire aux amoureux des animaux.|Saisonnier ; responsabilité importante ; assurance à vérifier.
jardinage-services|Jardinage et petits travaux extérieurs|local|local|0|0 à 200 € (outils)|1|8|2|jardinage,bricolage|0|1|0||Entretenir jardins, tailler des haies, tondre des pelouses.|Besoin récurrent au printemps et en été.|Saisonnier et physique ; matériel parfois nécessaire.
bricolage-services|Bricolage et petits dépannages|local|local|50|50 à 300 € (outils)|2|8|2|bricolage|1|1|0||Monter des meubles, poser des étagères, réaliser de petites réparations.|Les clients valorisent la rapidité et la fiabilité.|Responsabilité en cas de dommage ; assurance et réglementation à vérifier.
aide-numerique-seniors|Aide numérique aux particuliers et seniors|local|local|0|0 €|1|5|2|informatique,enseignement,relationnel|0|1|0||Aider à configurer un téléphone, utiliser des services en ligne ou sécuriser un ordinateur.|Besoin concret et peu couvert ; relationnel valorisant.|Patience nécessaire ; la clientèle se construit par le bouche-à-oreille.
cours-domicile|Cours particuliers à domicile|local|local|0|0 €|2|6|2|enseignement,relationnel|0|1|0||Donner des cours dans une matière que vous maîtrisez, chez l'élève ou chez vous.|Demande régulière ; revenus relativement prévisibles.|Horaires contraints ; déplacements possibles.
cuisine-traiteur|Cuisine et pâtisserie à la commande|local|local|100|100 à 1 000 € (matériel, déclarations)|3|10|3|cuisine,organisation|1|1|1||Préparer des plats ou pâtisseries sur commande pour des particuliers ou événements.|Savoir-faire valorisé ; fidélisation possible.|Règles d'hygiène et de déclaration à vérifier précisément avant de vendre.
artisanat|Création artisanale (bijoux, bougies, objets)|objets|mixte|50|50 à 500 € (matières premières)|2|8|2|graphisme,bricolage|1|1|1||Fabriquer des objets uniques vendus en ligne ou sur les marchés.|Valeur personnelle et créative ; produit distinctif.|Temps de fabrication élevé ; réglementation produit à vérifier.
location-materiel|Location de matériel (outillage, photo, événementiel)|objets|local|500|500 à 3 000 € (achat du matériel)|2|4|2|organisation,relationnel|0|1|1||Louer à des particuliers du matériel que vous possédez ou achetez.|Revenus répétables sur le même investissement.|Usure, assurance, dépôts de garantie et gestion des retours à organiser.
vente-objets|Vente d'objets inutilisés|objets|mixte|0|0 €|1|3|1|aucune|0|1|1||Vendre ce qui dort dans vos placards sur des plateformes ou en vide-grenier.|Argent rapide ; désencombrement.|Ponctuel : ce n'est pas une source durable.
location-espace|Location d'un espace (garage, parking, pièce)|objets|local|0|0 à 500 €|2|2|2|organisation|0|1|1||Mettre à disposition un espace inutilisé selon des règles à vérifier.|Revenus réguliers une fois l'accord mis en place.|Règles de copropriété, bail, fiscalité et assurance à vérifier précisément.
photographie|Photographie (événements, portraits, immobilier)|local|mixte|500|500 à 2 000 € (appareil, objectifs)|3|10|3|photo,relationnel,marketing|1|1|0||Réaliser des séances pour particuliers, commerces ou agences.|Compétence visible ; clientèle récurrente possible.|Investissement matériel ; concurrence ; retouches chronophages.
missions-ponctuelles|Missions ponctuelles (manutention, livraison, jobs courts)|local|local|0|0 €|1|8|1|aucune|0|1|0||Prendre des missions courtes via des plateformes ou des agences.|Revenu rapide, peu de démarches de recherche de clients.|Peu de marge de progression ; physiquement fatigant ; conditions variables.
rangement-organisation|Organisation et rangement d'intérieur|local|local|0|0 à 50 €|1|5|2|organisation,relationnel|0|1|0||Aider des particuliers à trier, ranger et optimiser leur logement.|Service peu proposé ; résultats visibles.|Il faut se faire connaître ; besoin de tact et de confiance.
consulting-metier|Conseil dans son propre métier|services|mixte|0|0 à 100 €|3|6|3|relationnel,marketing,organisation|0|1|1||Vendre une expertise acquise en entreprise sous forme de missions ou d'ateliers.|Tarif horaire potentiellement élevé ; crédibilité immédiate.|Il faut vérifier les clauses de votre contrat de travail et prospecter.
"""

SKILLS = {
    "ecriture": "Écriture / rédaction",
    "graphisme": "Création graphique",
    "informatique": "Informatique / outils numériques",
    "langues": "Langues",
    "enseignement": "Enseignement / pédagogie",
    "cuisine": "Cuisine",
    "bricolage": "Bricolage",
    "jardinage": "Jardinage",
    "organisation": "Organisation / administratif",
    "marketing": "Marketing / réseaux sociaux",
    "photo": "Photo / vidéo",
    "relationnel": "Contact humain / relationnel",
}

DIFF = {1: "Facile", 2: "Moyenne", 3: "Exigeante"}
TIER = {
    1: "Quelques dizaines d'euros possibles",
    2: "Complément de revenus régulier possible",
    3: "Activité professionnelle possible",
}


def load():
    out = []
    for line in RAW.strip().splitlines():
        p = line.split("|")
        assert len(p) == 17, (len(p), p[0])
        out.append(dict(
            id=p[0], name=p[1], fam=p[2], mode=p[3], costMin=int(p[4]), costTxt=p[5],
            diff=int(p[6]), hrs=int(p[7]), tier=int(p[8]),
            skills=[s for s in p[9].split(",") if s], learn=int(p[10]),
            solo=int(p[11]), home=int(p[12]), art=p[13], desc=p[14], pros=p[15], cons=p[16],
        ))
    assert len(out) == 50, len(out)
    return out
