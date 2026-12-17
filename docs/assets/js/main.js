const translations = {
  fr: {
    navFeatures:"Fonctionnalités",navAbout:"À propos",navSupport:"Soutenir",navFaq:"FAQ",github:"GitHub",
    eyebrow:"Logiciel Windows indépendant",heroTitle:'Vos téléchargements,<br><span>en toute simplicité.</span>',
    heroText:"Johnson Download est une application Windows gratuite développée pour faciliter le téléchargement et la gestion de vos médias.",
    download:"Télécharger gratuitement",viewSource:"Voir le code source",freeLabel:"Gratuit",windowsLabel:"Pour Windows",openLabel:"Code source public",
    mockWelcome:"Bienvenue",mockTitle:"Télécharger un média",mockPaste:"Collez votre lien ici…",mockRecent:"Activité récente",mockCompleted:"Téléchargement terminé",mockReady:"Prêt à gérer",mockFree:"100 % gratuit",mockIndependent:"Projet indépendant",
    trustOne:"Application Windows",trustTwo:"Développée en Python",trustThree:"Projet open source",
    featuresEyebrow:"Conçue pour être pratique",featuresTitle:"L'essentiel, dans une seule application.",featuresText:"Une interface de bureau pour lancer et suivre vos téléchargements pris en charge.",
    feature1Title:"Téléchargement simplifié",feature1Text:"Collez un lien pris en charge et suivez le traitement depuis l'application.",
    feature2Title:"Gestion centralisée",feature2Text:"Retrouvez les éléments et les actions disponibles dans une interface de bureau.",
    feature3Title:"Suivi de l'activité",feature3Text:"Consultez la progression et l'historique selon les fonctionnalités de la version installée.",
    feature4Title:"Projet en évolution",feature4Text:"Le projet est maintenu et évolue grâce aux retours de ses utilisateurs.",
    compatibilityNote:"La disponibilité des formats et des plateformes dépend des services sources et de la version de l'application.",
    aboutEyebrow:"À propos du projet",aboutTitle:"Un projet indépendant, ouvert à tous.",aboutText:"Johnson Download est développé indépendamment. L'application est proposée gratuitement et son code source est publié sur GitHub sous réserve des conditions de sa licence.",aboutText2:"Les retours, suggestions et contributions aident à améliorer les prochaines versions.",discoverGithub:"Découvrir le projet sur GitHub",
    supportEyebrow:"Soutenir le développement",supportTitle:"Vous aimez Johnson Download ?",supportText:"Votre soutien aide à consacrer du temps à la maintenance, aux corrections et aux nouvelles fonctionnalités. Les dons sont facultatifs : l'application reste gratuite.",supportGithub:"Soutenir sur GitHub",reportIssue:"Signaler un problème",mvolaPlaceholder:"Ajoutez ici votre numéro ou lien MVola vérifié si vous souhaitez recevoir des dons locaux.",
    faqEyebrow:"Questions fréquentes",faqTitle:"Vous voulez en savoir plus ?",faq1Q:"Johnson Download est-il gratuit ?",faq1A:"Oui. Le logiciel est présenté comme gratuit. Les dons éventuels sont facultatifs.",faq2Q:"Où télécharger la dernière version ?",faq2A:"Utilisez le bouton de téléchargement : il ouvre la page officielle des dernières releases GitHub.",faq3Q:"Pourquoi Windows peut-il afficher un avertissement ?",faq3A:"Windows peut afficher un avertissement pour les applications qui ne sont pas signées ou encore largement reconnues. Téléchargez uniquement depuis le dépôt officiel et vérifiez les informations de la release.",faq4Q:"Puis-je télécharger n'importe quel contenu ?",faq4A:"Non. Vous devez respecter les droits d'auteur, les conditions des plateformes et les lois applicables. N'utilisez l'application qu'avec les contenus que vous êtes autorisé à télécharger.",faq5Q:"Comment demander de l'aide ?",faq5A:"Vous pouvez ouvrir une discussion ou signaler un problème dans le dépôt GitHub.",
    ctaTitle:"Prêt à essayer Johnson Download ?",ctaText:"Téléchargez la version disponible depuis la source officielle.",footerTagline:"Un projet indépendant. Gratuit pour tous.",footerIssues:"Assistance",footerDisclaimer:"Respectez les droits d'auteur et les conditions des plateformes sources."
  },
  en: {
    navFeatures:"Features",navAbout:"About",navSupport:"Support",navFaq:"FAQ",github:"GitHub",
    eyebrow:"Independent Windows software",heroTitle:'Your downloads,<br><span>made simple.</span>',
    heroText:"Johnson Download is a free Windows application designed to make downloading and managing your media easier.",
    download:"Download for free",viewSource:"View source code",freeLabel:"Free",windowsLabel:"For Windows",openLabel:"Public source code",
    mockWelcome:"Welcome",mockTitle:"Download media",mockPaste:"Paste your link here…",mockRecent:"Recent activity",mockCompleted:"Download completed",mockReady:"Ready to manage",mockFree:"100% free",mockIndependent:"Independent project",
    trustOne:"Windows application",trustTwo:"Built with Python",trustThree:"Open-source project",
    featuresEyebrow:"Made to be practical",featuresTitle:"What you need, in one application.",featuresText:"A desktop interface to start and track supported downloads.",
    feature1Title:"Simple downloads",feature1Text:"Paste a supported link and follow the process from the application.",
    feature2Title:"Centralized management",feature2Text:"Find available items and actions in one desktop interface.",
    feature3Title:"Activity tracking",feature3Text:"Check progress and history according to the features in your installed version.",
    feature4Title:"An evolving project",feature4Text:"The project is maintained and improved with feedback from its users.",
    compatibilityNote:"Available formats and platforms depend on source services and the application version.",
    aboutEyebrow:"About the project",aboutTitle:"An independent project, open to everyone.",aboutText:"Johnson Download is independently developed. The application is offered for free and its source code is published on GitHub, subject to the terms of its license.",aboutText2:"Feedback, suggestions and contributions help improve future releases.",discoverGithub:"Explore the project on GitHub",
    supportEyebrow:"Support development",supportTitle:"Enjoying Johnson Download?",supportText:"Your support helps dedicate time to maintenance, bug fixes and new features. Donations are optional: the application remains free.",supportGithub:"Support on GitHub",reportIssue:"Report an issue",mvolaPlaceholder:"Add your verified MVola number or payment link here if you want to receive local donations.",
    faqEyebrow:"Frequently asked questions",faqTitle:"Want to know more?",faq1Q:"Is Johnson Download free?",faq1A:"Yes. The software is offered for free. Any donations are optional.",faq2Q:"Where can I download the latest version?",faq2A:"Use the download button to open the official GitHub latest releases page.",faq3Q:"Why might Windows show a warning?",faq3A:"Windows may show a warning for applications that are unsigned or not widely recognized yet. Download only from the official repository and check the release information.",faq4Q:"Can I download any content?",faq4A:"No. You must respect copyright, platform terms and applicable laws. Use the application only with content you are authorized to download.",faq5Q:"How can I get help?",faq5A:"You can start a discussion or report an issue in the GitHub repository.",
    ctaTitle:"Ready to try Johnson Download?",ctaText:"Get the available version from the official source.",footerTagline:"An independent project. Free for everyone.",footerIssues:"Support",footerDisclaimer:"Respect copyright and the terms of source platforms."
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

document.getElementById("year").textContent = new Date().getFullYear();
