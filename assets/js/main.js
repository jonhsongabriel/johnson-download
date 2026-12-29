// --- À configurer ---------------------------------------------------------
// Lien de votre page de vente (Gumroad, Lemon Squeezy...). Si vide, le bouton
// « Obtenir Pro » ouvre un e-mail vers vous.
const PRO_BUY_URL = "";
// Prix affiché (ex. "9 $" ou "25 000 Ar"). Si vide, seul « Paiement unique » s'affiche.
const PRO_PRICE = "";
const CONTACT_MAILTO = "mailto:jonhsonratsimbaherison@gmail.com?subject=Johnson%20Download%20Pro";
// --------------------------------------------------------------------------

const translations = {
  fr: {
    navFeatures:"Fonctionnalités",navPricing:"Tarifs",navAbout:"À propos",navSupport:"Soutenir",navFaq:"FAQ",navDownload:"Télécharger",github:"GitHub",
    eyebrow:"Nouveau · v2.9.0 · Gratuit & Pro",heroTitle:'Vos téléchargements,<br><span>en toute simplicité.</span>',
    heroText:"Collez un lien ou recherchez sur YouTube et SoundCloud, puis téléchargez vidéos, MP3, images et documents. File d'attente, historique et règles automatiques inclus.",
    download:"Télécharger gratuitement",viewSource:"Voir le code source",freeLabel:"Gratuit",windowsLabel:"Pour Windows",openLabel:"Code source public",
    mockFree:"Version gratuite",mockIndependent:"+ Pro disponible",
    trustOne:"Application Windows",trustTwo:"Développée en Python",trustThree:"Projet open source",
    featuresEyebrow:"Conçue pour être pratique",featuresTitle:"L'essentiel, dans une seule application.",featuresText:"Une interface de bureau pour lancer et suivre vos téléchargements pris en charge.",
    feature1Title:"Collez un lien, c'est téléchargé",feature1Text:"Vidéos en MP4, audio en MP3 (FFmpeg inclus), images, documents et archives en lien direct.",
    feature2Title:"Recherche intégrée",feature2Text:"Cherchez sur YouTube et SoundCloud : résultats en grandes cartes avec miniatures et pagination.",
    feature3Title:"Reprise et file d'attente",feature3Text:"Un téléchargement interrompu reprend où il s'était arrêté. Ajoutez plusieurs liens à la file.",
    feature4Title:"Historique et export",feature4Text:"Retrouvez tous vos téléchargements, filtrez-les et exportez-les en CSV.",
    feature5Title:"Automation Studio",feature5Text:"Des règles « Quand… alors… » sans programmer : classement par dossier, empreinte SHA-256, notification.",
    feature6Title:"Sécurité",feature6Text:"Inspection du lien avant téléchargement, réseaux privés refusés, vérification de l'espace disque.",feature7Title:"Mises à jour automatiques",feature7Text:"L'application détecte les nouvelles versions et s'installe en un clic, sans réinstallation.",
    compatibilityNote:"La disponibilité des formats et des plateformes dépend des services sources et de la version de l'application. Respectez les droits d'auteur.",
    pricingEyebrow:"Tarifs",pricingTitle:"Gratuit pour commencer, Pro pour aller plus loin.",pricingText:"Pas d'abonnement : la version Pro s'achète une seule fois.",
    freePlan:"Gratuit",freePrice:"0",freeF1:"Téléchargement de liens et recherche",freeF2:"File d'attente de 3 éléments",freeF3:"1er élément d'une playlist",freeF4:"Historique, thème clair/sombre, automation",freeCta:"Télécharger gratuitement",
    proPlan:"Pro",proBadge:"Recommandé",proOnce:"Paiement unique",proF1:"Tout ce qui est gratuit",proF2:"File d'attente illimitée",proF2b:"Vitesse illimitée + 3 téléchargements en parallèle",proF2c:"Qualité jusqu'à la 4K et MP3 320 kbps",proF3:"Playlists et albums complets, rangés dans leur dossier",proF4:"Clé de licence personnelle, activation hors ligne",proF5:"Vous soutenez le développement",proCta:"Obtenir Pro",
    proNote:"Après l'achat, vous recevez une clé à coller dans l'application (bouton « Activer Pro »).",
    aboutEyebrow:"À propos du projet",aboutTitle:"Un projet indépendant, ouvert à tous.",aboutText:"Johnson Download est développé indépendamment. L'application est proposée gratuitement et son code source est publié sur GitHub sous réserve des conditions de sa licence.",aboutText2:"Les retours, suggestions et contributions aident à améliorer les prochaines versions.",
    supportEyebrow:"Soutenir le développement",supportTitle:"Vous aimez Johnson Download ?",supportText:"Votre soutien aide à consacrer du temps à la maintenance, aux corrections et aux nouvelles fonctionnalités. Les dons sont facultatifs : l'application reste gratuite.",reportIssue:"Signaler un problème",
    faqEyebrow:"Questions fréquentes",faqTitle:"Vous voulez en savoir plus ?",
    faq1Q:"Johnson Download est-il gratuit ?",faq1A:"Oui, la version gratuite est complète pour un usage simple, sans publicité et sans compte. La version Pro ajoute la file illimitée et les playlists complètes.",
    faq2Q:"Comment fonctionne la version Pro ?",faq2A:"C'est un paiement unique, sans abonnement. Vous recevez une clé de licence, vous la collez dans l'application (bouton « Activer Pro ») et elle est vérifiée sans connexion internet.",
    faq3Q:"Pourquoi Windows affiche-t-il un avertissement ?",faq3A:"Windows signale les applications non signées numériquement. Cliquez sur « Informations complémentaires » puis « Exécuter quand même ». Téléchargez uniquement depuis le dépôt officiel.",
    faq4Q:"Puis-je télécharger n'importe quel contenu ?",faq4A:"Non. Vous devez respecter les droits d'auteur, les conditions des plateformes et les lois applicables. N'utilisez l'application qu'avec les contenus que vous êtes autorisé à télécharger.",
    faq5Q:"Comment installer l'application ?",faq5A:"Ouvrez la page Releases, téléchargez « Johnson-Download-Setup.exe » et lancez-le. Un assistant vous propose les raccourcis Bureau et menu Démarrer. Python et FFmpeg sont inclus.",
    faq6Q:"Comment demander de l'aide ?",faq6A:"Ouvrez une discussion ou signalez un problème dans le dépôt GitHub.",
    ctaTitle:"Prêt à essayer Johnson Download ?",ctaText:"Téléchargez la version disponible depuis la source officielle.",footerTagline:"Un projet indépendant. Gratuit pour commencer.",footerIssues:"Assistance",footerDisclaimer:"Respectez les droits d'auteur et les conditions des plateformes sources."
  },
  en: {
    navFeatures:"Features",navPricing:"Pricing",navAbout:"About",navSupport:"Support",navFaq:"FAQ",navDownload:"Download",github:"GitHub",
    eyebrow:"New · v2.9.0 · Free & Pro",heroTitle:'Your downloads,<br><span>made simple.</span>',
    heroText:"Paste a link or search YouTube and SoundCloud, then download videos, MP3s, images and documents. Queue, history and automation rules included.",
    download:"Download for free",viewSource:"View source code",freeLabel:"Free",windowsLabel:"For Windows",openLabel:"Public source code",
    mockFree:"Free version",mockIndependent:"+ Pro available",
    trustOne:"Windows application",trustTwo:"Built with Python",trustThree:"Open-source project",
    featuresEyebrow:"Made to be practical",featuresTitle:"What you need, in one application.",featuresText:"A desktop interface to start and track supported downloads.",
    feature1Title:"Paste a link, it's downloaded",feature1Text:"Videos as MP4, audio as MP3 (FFmpeg included), plus images, documents and archives from direct links.",
    feature2Title:"Built-in search",feature2Text:"Search YouTube and SoundCloud: results in large cards with thumbnails and pagination.",
    feature3Title:"Resume and queue",feature3Text:"An interrupted download picks up where it stopped. Add several links to the queue.",
    feature4Title:"History and export",feature4Text:"Find all your downloads, filter them and export to CSV.",
    feature5Title:"Automation Studio",feature5Text:"\"When… then…\" rules with no coding: sort into folders, SHA-256 checksum, notifications.",
    feature6Title:"Safety",feature6Text:"Link inspection before downloading, private networks refused, disk space check.",feature7Title:"Automatic updates",feature7Text:"The app detects new versions and updates itself in one click, no reinstalling.",
    compatibilityNote:"Available formats and platforms depend on source services and the application version. Respect copyright.",
    pricingEyebrow:"Pricing",pricingTitle:"Free to start, Pro to go further.",pricingText:"No subscription: Pro is a one-time purchase.",
    freePlan:"Free",freePrice:"0",freeF1:"Link downloads and search",freeF2:"Queue of 3 items",freeF3:"1st item of a playlist",freeF4:"History, light/dark theme, automation",freeCta:"Download for free",
    proPlan:"Pro",proBadge:"Recommended",proOnce:"One-time payment",proF1:"Everything in Free",proF2:"Unlimited queue",proF2b:"Unlimited speed + 3 parallel downloads",proF2c:"Up to 4K and 320 kbps MP3",proF3:"Full playlists and albums, saved in their own folder",proF4:"Personal license key, offline activation",proF5:"You support development",proCta:"Get Pro",
    proNote:"After purchase you receive a key to paste in the app (\"Activate Pro\" button).",
    aboutEyebrow:"About the project",aboutTitle:"An independent project, open to everyone.",aboutText:"Johnson Download is independently developed. The application is offered for free and its source code is published on GitHub, subject to the terms of its license.",aboutText2:"Feedback, suggestions and contributions help improve future releases.",
    supportEyebrow:"Support development",supportTitle:"Enjoying Johnson Download?",supportText:"Your support helps dedicate time to maintenance, bug fixes and new features. Donations are optional: the application remains free.",reportIssue:"Report an issue",
    faqEyebrow:"Frequently asked questions",faqTitle:"Want to know more?",
    faq1Q:"Is Johnson Download free?",faq1A:"Yes. The free version covers simple use, with no ads and no account. Pro adds an unlimited queue and full playlists.",
    faq2Q:"How does Pro work?",faq2A:"It is a one-time payment, no subscription. You receive a license key, paste it in the app (\"Activate Pro\" button) and it is verified without an internet connection.",
    faq3Q:"Why does Windows show a warning?",faq3A:"Windows warns about applications that are not digitally signed. Click \"More info\" then \"Run anyway\". Download only from the official repository.",
    faq4Q:"Can I download any content?",faq4A:"No. You must respect copyright, platform terms and applicable laws. Use the application only with content you are authorized to download.",
    faq5Q:"How do I install it?",faq5A:"Open the Releases page, download \"Johnson-Download-Setup.exe\" and run it. A wizard offers Desktop and Start menu shortcuts. Python and FFmpeg are included.",
    faq6Q:"How can I get help?",faq6A:"Start a discussion or report an issue in the GitHub repository.",
    ctaTitle:"Ready to try Johnson Download?",ctaText:"Get the available version from the official source.",footerTagline:"An independent project. Free to start.",footerIssues:"Support",footerDisclaimer:"Respect copyright and the terms of source platforms."
  }
};

const langButton = document.querySelector(".language-toggle");
const menuButton = document.querySelector(".menu-toggle");
const nav = document.querySelector(".nav-links");

function setLanguage(lang) {
  const dictionary = translations[lang] || translations.fr;
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const key = element.dataset.i18n;
    if (dictionary[key]) element.innerHTML = dictionary[key];
  });
  langButton.textContent = lang === "fr" ? "EN" : "FR";
  langButton.setAttribute("aria-label", lang === "fr" ? "Switch to English" : "Passer en français");
  try { localStorage.setItem("jd-language", lang); } catch (_) {}
}

let currentLanguage = "fr";
try {
  const savedLanguage = localStorage.getItem("jd-language");
  if (savedLanguage === "en") currentLanguage = "en";
} catch (_) {}
setLanguage(currentLanguage);

langButton.addEventListener("click", () => {
  currentLanguage = currentLanguage === "fr" ? "en" : "fr";
  setLanguage(currentLanguage);
});

menuButton.addEventListener("click", () => {
  const isOpen = nav.classList.toggle("open");
  menuButton.setAttribute("aria-expanded", String(isOpen));
  menuButton.setAttribute("aria-label", isOpen ? "Fermer le menu" : "Ouvrir le menu");
});
nav.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => {
    nav.classList.remove("open");
    menuButton.setAttribute("aria-expanded", "false");
  });
});

// Bouton « Obtenir Pro » et prix
const buyButton = document.getElementById("buy-pro");
if (buyButton) {
  buyButton.href = PRO_BUY_URL || CONTACT_MAILTO;
  if (PRO_BUY_URL) { buyButton.target = "_blank"; buyButton.rel = "noopener noreferrer"; }
}
const priceEl = document.getElementById("pro-price");
if (priceEl) { priceEl.textContent = PRO_PRICE; priceEl.hidden = !PRO_PRICE; }

document.getElementById("year").textContent = new Date().getFullYear();
