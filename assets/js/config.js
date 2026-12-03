/* Configuration du site — à modifier au fil des phases de monétisation.
   Rien n'est activé tant que les valeurs ci-dessous sont vides. */
window.GP_CONFIG = {
  // Année affichée dans le pied de page : un nombre (ex. 2027) ou "auto" (année en cours)
  FOOTER_YEAR: 2027,

  // Google AdSense — identifiant éditeur, ex. "ca-pub-0000000000000000". Vide = aucune publicité.
  // Les annonces ne se chargent qu'après consentement « Publicité ».
  ADSENSE_CLIENT: "",
  // Un identifiant de bloc d'annonces par emplacement (laisser vide = emplacement masqué)
  ADSENSE_SLOTS: { "article-top": "", "article-mid": "", "sidebar": "", "list-mid": "" },

  // Statistiques : URL d'un script de mesure (ex. Plausible, Matomo, GA4). Vide = aucune statistique.
  // Le script ne se charge qu'après consentement « Statistiques ».
  ANALYTICS_SRC: "",
  ANALYTICS_ATTRS: {},   // ex. { "data-domain": "exemple.fr", "defer": "" }

  // Formulaires : URL d'un service de traitement (Formspree, Web3Forms, Brevo, MailerLite, etc.)
  // Vide = formulaire non connecté : le visiteur est invité à écrire par e-mail.
  CONTACT_ENDPOINT: "",
  NEWSLETTER_ENDPOINT: "",

  CONTACT_EMAIL: "contact@athena-office.fr"
};
