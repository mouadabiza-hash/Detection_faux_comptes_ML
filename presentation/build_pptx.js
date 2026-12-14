// Présentation PowerPoint du projet -- suit le rapport (report/rapport.pdf).
// Usage : node presentation/build_pptx.js   (depuis la racine du projet ; pptxgenjs requis)
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const FIG = (f) => path.join(ROOT, "report", "figures", f);
const FULL = (f) => path.join(ROOT, "report", "figures", "full", f);
const OUT = path.join(ROOT, "presentation", "presentation.pptx");

const THEME = {
  name: "Rapport SDSI",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1D2433", lt1: "FFFFFF", dk2: "4A5263", lt2: "F3F4F6",
    accent1: "B3263A", accent2: "2B5C8A", accent3: "D08A1E", accent4: "5B4B8A",
    accent5: "2B8A5C", accent6: "8A91A0", hlink: "2B5C8A", folHlink: "5B4B8A",
  },
};
const INK = "1D2433", MUTED = "6B7280", ACCENT = "B3263A", HUMAN = "2B5C8A", TINT = "F3F4F6";

// --- PNG size, to keep image proportions
function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function fit(file, x, y, w, h, align = "center") {
  const s = pngSize(file);
  const r = Math.min(w / s.w, h / s.h);
  const iw = s.w * r, ih = s.h * r;
  const ix = align === "left" ? x : x + (w - iw) / 2;
  return { path: file, x: ix, y: y + (h - ih) / 2, w: iw, h: ih };
}

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "Détection des faux comptes sur les réseaux sociaux";
pres.author = "Master SDSI, FST Fès";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };

// --- Layouts
pres.defineSlideMaster({
  title: "CONTENU",
  background: { color: "FFFFFF" },
  objects: [
    { text: { text: "Master SDSI – Machine Learning", options: { x: 0.6, y: 0.18, w: 6, h: 0.3, fontSize: 10, color: MUTED, margin: 0 } } },
    { text: { text: "Détection des faux comptes", options: { x: 6.73, y: 0.18, w: 6, h: 0.3, fontSize: 10, color: MUTED, align: "right", margin: 0 } } },
    { placeholder: { options: { name: "kicker", type: "body", x: 0.6, y: 0.62, w: 12.1, h: 0.32, fontSize: 12, bold: true, color: ACCENT, margin: 0, charSpacing: 1, align: "left" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.92, w: 12.1, h: 0.75, fontFace: "Cambria", fontSize: 30, bold: true, color: INK, margin: 0, valign: "top", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 12.23, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: MUTED, align: "right" },
});
pres.defineSlideMaster({
  title: "TITRE",
  background: { color: "FFFFFF" },
  objects: [],
});

const S = {};
function sec(title) { pres.addSection({ title }); S.cur = title; }
function slide(kicker, title, notes) {
  const s = pres.addSlide({ masterName: "CONTENU", sectionTitle: S.cur });
  s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
// "Analyse." block: tinted box with bold lead + bullets (mirrors the report)
function analyse(s, x, y, w, h, items, head = "Analyse.") {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: TINT }, line: { color: TINT }, objectName: "analyse-bg" });
  const runs = [{ text: head, options: { bold: true, color: INK, fontSize: 15, breakLine: true, paraSpaceAfter: 6 } }];
  items.forEach((it, i) => {
    const text = (Array.isArray(it) ? it : [{ text: it }]).map((p) => p.text).join("");
    runs.push({ text, options: { color: INK, fontSize: 15, bullet: { code: "2014" }, breakLine: i < items.length - 1, paraSpaceAfter: 8 } });
  });
  s.addText(runs, { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.4, valign: "top", margin: 0, isTextBox: true, objectName: "analyse" });
}
function caption(s, text, x, y, w) {
  s.addText(text, { x, y, w, h: 0.3, fontSize: 11, italic: true, color: MUTED, margin: 0, isTextBox: true });
}
function stat(s, x, y, w, value, label, color = INK) {
  s.addText(value, { x, y, w, h: 0.75, fontFace: "Cambria", fontSize: 38, bold: true, color, margin: 0, isTextBox: true });
  s.addText(label, { x, y: y + 0.75, w, h: 0.55, fontSize: 13, color: MUTED, margin: 0, valign: "top", isTextBox: true });
}
function decision(s, x, y, w, text) {
  s.addText([{ text: "Décision.  ", options: { bold: true, color: ACCENT } }, { text, options: { color: INK } }],
    { x, y, w, h: 0.55, fontSize: 15, margin: 0, valign: "middle", isTextBox: true, objectName: "decision" });
}
const B = (text) => ({ text, b: true });
const T = (text) => ({ text });

// =====================================================================================
// 1. Titre
sec("Introduction");
{
  const s = pres.addSlide({ masterName: "TITRE", sectionTitle: S.cur });
  s.addImage({ ...fit(FIG("logos.png"), 1.4, 0.35, 10.5, 1.1), objectName: "logos" });
  s.addText("Détection des faux comptes\nsur les réseaux sociaux", { x: 1, y: 2.0, w: 11.33, h: 1.6, fontFace: "Cambria", fontSize: 40, bold: true, color: INK, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText("Apprentissage automatique sur huit groupes du jeu de données Cresci-2017", { x: 1, y: 3.65, w: 11.33, h: 0.5, fontSize: 20, color: "4A5263", align: "center", margin: 0, isTextBox: true });
  s.addText("Master SDSI, FST Fès  ·  Module : Machine Learning", { x: 1, y: 4.5, w: 11.33, h: 0.4, fontSize: 15, color: INK, align: "center", margin: 0, isTextBox: true });
  s.addText("Mouad Abiza     Larbi Squalli     Mouad Rahmani     Oussama Yinssi", { x: 1, y: 5.2, w: 11.33, h: 0.45, fontSize: 17, bold: true, color: INK, align: "center", margin: 0, isTextBox: true });
  s.addText("Encadré par : Pr. Jamal Kharroubi", { x: 1, y: 5.7, w: 11.33, h: 0.4, fontSize: 15, color: "4A5263", align: "center", margin: 0, isTextBox: true });
  s.addText("Année Universitaire 2026-2027", { x: 1, y: 6.7, w: 11.33, h: 0.4, fontSize: 13, color: MUTED, align: "center", margin: 0, isTextBox: true });
  s.addNotes(
`[Mouad Abiza — 0:30]
Bonjour. Nous présentons notre mini-projet de Machine Learning : la détection des faux comptes sur les réseaux sociaux, encadré par le Professeur Kharroubi.
Nous sommes quatre : je présente le contexte et les données, Larbi l'analyse des données, Mouad Rahmani les modèles, et Oussama la généralisation, l'interprétation et la démonstration.`);
}

// 2. Contexte et questions
{
  const s = slide("1 · Introduction et objectifs", "Un faux compte peut-il être reconnu à son profil ?",
`[Mouad Abiza — 0:40]
Les faux comptes servent à manipuler l'opinion ou à gonfler une popularité. En 2017, Cresci et ses collègues ont montré un changement de paradigme : les anciens spambots sont faciles à repérer, mais les social spambots imitent les humains.
Notre cahier des charges pose trois questions : quelles variables séparent humains et bots ; un modèle entraîné sur des bots simples reconnaît-il les bots sophistiqués ; et les tweets apportent-ils quelque chose de plus que le profil.
Le critère de réussite : F1 au moins 0,90 et ROC-AUC au moins 0,95.`);
  const qs = [
    ["Q1", "Quelles caractéristiques séparent le mieux humains et faux comptes ?"],
    ["Q2", "Un modèle entraîné sur des bots « simples » reconnaît-il les bots « sophistiqués » ?"],
    ["Q3", "Le profil suffit-il, ou les tweets apportent-ils un gain réel ?"],
  ];
  qs.forEach(([k, q], i) => {
    const y = 2.05 + i * 1.15;
    s.addText(k, { x: 0.6, y, w: 0.9, h: 0.8, fontFace: "Cambria", fontSize: 30, bold: true, color: ACCENT, margin: 0, valign: "middle", isTextBox: true });
    s.addText(q, { x: 1.5, y, w: 5.9, h: 0.8, fontSize: 18, color: INK, margin: 0, valign: "middle", isTextBox: true });
  });
  s.addText("Exigences clés du cahier des charges", { x: 8.0, y: 2.05, w: 4.7, h: 0.4, fontSize: 15, bold: true, color: INK, margin: 0, isTextBox: true });
  const rows = [
    ["Données", "fusion des 8 groupes, nettoyage"],
    ["Modèles", "≥ 4 algorithmes, recherche de grille"],
    ["Mesures", "F1, ROC-AUC, par groupe"],
    ["Généralisation", "tester sur des bots jamais vus"],
    ["BNF1", "F1 ≥ 0,90 et ROC-AUC ≥ 0,95"],
    ["Démo", "application Streamlit"],
  ];
  s.addTable(rows.map((r) => [{ text: r[0], options: { bold: true, color: INK } }, { text: r[1], options: { color: "4A5263" } }]),
    { x: 8.0, y: 2.55, w: 4.7, colW: [1.6, 3.1], fontSize: 13, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: "D7DAE0" }, rowH: 0.42, margin: [3, 6, 3, 6] });
  caption(s, "Cresci et al., « The paradigm-shift of social spambots », WWW 2017", 0.6, 6.0, 7);
}

// 3. Démarche
{
  const s = slide("1 · Démarche", "Une chaîne CRISP-DM en sept étapes",
`[Mouad Abiza — 0:30]
Notre démarche suit CRISP-DM : collecte des huit groupes, nettoyage, recherche des fuites de données, construction des variables, modèles en validation croisée, puis tests de généralisation, explication et démonstration.
Les deux étapes en rose sont celles qui ont le plus changé nos conclusions : la recherche de fuites et les tests sur des bots jamais vus.`);
  const steps = ["8 groupes\nusers.csv", "Nettoyage\n3 formats de date", "Suppression\ndes fuites\n(26 colonnes)", "21 variables\nde profil", "Validation\ncroisée 5 plis\n4 modèles", "Test unique\n+ généralisation", "SHAP\n+ démo"];
  const bw = 1.45, gap = 0.33;
  steps.forEach((t, i) => {
    const x = 0.6 + i * (bw + gap), hot = i === 2 || i === 5;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 2.45, w: bw, h: 1.55, fill: { color: hot ? "F8E9EC" : "FFFFFF" }, line: { color: hot ? ACCENT : INK, width: 1 }, objectName: "step" + (i + 1) });
    s.addText(t, { x, y: 2.45, w: bw, h: 1.55, fontSize: 14, color: INK, bold: hot, align: "center", valign: "middle", margin: 2, isTextBox: true });
    s.addText(String(i + 1), { x, y: 4.1, w: bw, h: 0.35, fontSize: 12, color: MUTED, align: "center", margin: 0, isTextBox: true });
    if (i < steps.length - 1) s.addShape(pres.shapes.LINE, { x: x + bw + 0.04, y: 3.225, w: gap - 0.08, h: 0, line: { color: INK, width: 1.25, endArrowType: "triangle" } });
  });
  analyse(s, 0.6, 5.25, 12.1, 1.55, [
    [B("Deux étapes ont changé les conclusions : "), T("la recherche de fuites de données et les tests sur des bots jamais vus.")],
    [T("Le test n'est utilisé "), B("qu'une seule fois"), T(", à la fin ; tous les choix se font en validation croisée.")],
  ], "À retenir.");
}

// 4. Données
sec("Données");
{
  const s = slide("2 · Jeu de données", "11 017 comptes, huit groupes, 68,5 % de bots",
`[Mouad Abiza — 0:40]
La copie Kaggle citée dans le cahier des charges ne contient que deux groupes. Nous avons pris la version complète du Bot Repository de l'Indiana University, et nous travaillons sur huit groupes : 11 017 comptes, humains, social spambots et traditional spambots.
Un tiers sont des humains, deux tiers des bots. Attention : un modèle qui dit toujours « bot » a déjà 68,5 % d'accuracy. Les groupes vont de 100 à 3 474 comptes, donc tous nos découpages sont stratifiés par groupe.
Je passe la parole à Larbi pour l'analyse des données.`);
  s.addImage({ ...fit(FULL("f02_dataset.png"), 0.6, 1.95, 8.4, 4.6), objectName: "f02" });
  stat(s, 9.5, 2.0, 3.2, "11 017", "comptes dans 8 groupes");
  stat(s, 9.5, 3.45, 3.2, "68,5 %", "de bots : « toujours bot » = 68,5 % d'accuracy", ACCENT);
  stat(s, 9.5, 4.9, 3.2, "2", "groupes seulement dans la copie Kaggle", HUMAN);
  caption(s, "Source : Bot Repository (Indiana University), licence recherche uniquement", 0.6, 6.75, 8.4);
}

// 5. Qualité
{
  const s = slide("2 · Qualité et hétérogénéité", "Chaque groupe a sa propre façon d'être vide",
`[Larbi Squalli — 0:40]
Chaque groupe a été collecté à une époque différente, avec un outil différent. Cette carte montre la part de valeurs vides par groupe et par colonne.
Des colonnes entières sont vides pour un groupe et pleines pour les autres : par exemple lang, default_profile et la bannière pour traditional spambots 1. Les dates de création ont même trois formats différents.
Si on laisse pandas deviner les types, le format seul révèle le groupe. Nous avons donc écrit une règle explicite par champ, dans un seul fichier partagé par le notebook et l'application.`);
  s.addImage({ ...fit(FULL("f03_quality.png"), 0.6, 1.9, 7.9, 4.9), objectName: "f03" });
  analyse(s, 8.85, 1.95, 3.85, 4.85, [
    [B("Colonnes pleines ici, vides là : "), T("lang, default_profile, bannière…")],
    [B("3 formats de date "), T("(texte, epoch « …L », mixte)")],
    [B("42 colonnes : "), T("9 gardées, 7 transformées, 26 supprimées")],
  ]);
}

// 6. Fuites
{
  const s = slide("3 · Fuites de données", "Une seule colonne suffisait à tout classer",
`[Larbi Squalli — 0:40]
Une colonne qui identifie le groupe donne la réponse sans rien dire du comportement. Nous avons classé chaque compte avec une seule colonne.
L'année de collecte donne 100 % : chaque groupe a été collecté une année différente. Le simple fait que test_set_2 soit renseigné donne presque 96 %.
Un modèle qui utilise ces colonnes serait parfait ici et inutile en pratique. Nous les avons toutes supprimées. Notre règle : un score proche de 100 % déclenche d'abord une recherche de fuite.`);
  s.addImage({ ...fit(FULL("f05_leakage.png"), 0.6, 1.9, 8.2, 4.3), objectName: "f05" });
  analyse(s, 9.1, 1.95, 3.6, 4.25, [
    [B("Année de collecte : 100 %"), T(" d'accuracy à elle seule")],
    [T("test_set_2 renseigné : 95,8 %")],
    [T("Une colonne qui désigne le "), B("groupe"), T(" ne dit rien du "), B("comportement")],
  ]);
  decision(s, 0.6, 6.35, 12.1, "Toutes ces colonnes sont supprimées ; l'âge du compte et la bannière deviennent suspects.");
}

// 7. EDA
sec("Analyse exploratoire");
{
  const s = slide("4 · Analyse exploratoire", "Les bots ne « likent » pas",
`[Larbi Squalli — 0:40]
Voici la médiane de chaque variable par groupe. La colonne la plus frappante est celle des likes donnés : 1 286 en médiane chez les humains, et 0 ou 1 dans chacun des sept groupes de bots.
Côté activité, la plupart des bots sont presque silencieux, sauf traditional spambots 3, qui publient environ 18 tweets par jour.
Les social spambots, eux, ont des nombres d'abonnés et d'abonnements proches des humains : ils sont conçus pour paraître normaux sur les chiffres les plus visibles.`);
  s.addImage({ ...fit(FULL("f08_medians.png"), 0.6, 1.9, 8.3, 4.9), objectName: "f08" });
  stat(s, 9.3, 1.95, 3.4, "1 286", "likes donnés : médiane des humains", HUMAN);
  stat(s, 9.3, 3.35, 3.4, "0 – 1", "médiane dans chacun des 7 groupes de bots", ACCENT);
  stat(s, 9.3, 4.75, 3.4, "18 / jour", "tweets publiés par traditional spambots 3");
}

// 8. Tweets
{
  const s = slide("4 · Les tweets", "69 % des humains n'ont aucun tweet dans les données",
`[Larbi Squalli — 0:30]
Pour les tweets, une surprise : seuls 31 % des humains en ont dans la version diffusée, et trois groupes de bots n'en ont aucun.
Si on mettait les tweets dans le modèle principal, « pas de tweets » deviendrait une nouvelle fuite.
Décision : le modèle principal utilise le profil seul, et les tweets font l'objet d'une expérience séparée, qu'Oussama présentera. Je passe la parole à Mouad Rahmani pour les modèles.`);
  s.addImage({ ...fit(FULL("f11_tweet_coverage.png"), 0.6, 1.9, 6.6, 4.3), objectName: "f11" });
  s.addImage({ ...fit(FULL("f12_tweet_behaviour.png"), 7.4, 1.9, 5.3, 4.3), objectName: "f12" });
  caption(s, "Comptes avec tweets, par groupe", 0.6, 6.15, 6.6);
  caption(s, "Comportement de publication (50 tweets par compte)", 7.4, 6.15, 5.3);
  decision(s, 0.6, 6.5, 12.1, "Modèle principal sur le profil seul ; les tweets sont testés à part (6 995 comptes).");
}

// 9. Protocole + choix des variables
sec("Méthode et résultats");
{
  const s = slide("5 · Méthodologie", "Sans l'âge : même F1, plus de bots nouveaux détectés",
`[Mouad Rahmani — 0:40]
Notre protocole : 80 % pour l'entraînement, 20 % pour le test, stratifié par groupe, graine 42. Tous les choix se font en validation croisée à cinq plis ; le test n'est ouvert qu'une seule fois.
Premier choix : l'âge du compte. Le retirer ne coûte que 0,0006 de F1, moins que la variation entre plis. Mais avec l'âge, le modèle ne détecte que 15 % des social spambots jamais vus, contre 23 % sans : il apprenait les années de création des campagnes.
Nous avons donc gardé 21 variables, sans l'âge.`);
  s.addImage({ ...fit(FULL("f14_featsets.png"), 0.6, 1.95, 8.5, 4.4), objectName: "f14" });
  analyse(s, 9.4, 1.95, 3.3, 4.4, [
    [B("80/20 "), T("stratifié par groupe, graine 42")],
    [B("5 plis "), T("identiques pour tous les modèles")],
    [T("Avec l'âge : "), B("15 %"), T(" des social spambots jamais vus détectés ; sans : "), B("23 %")],
  ], "Protocole.");
  decision(s, 0.6, 6.45, 12.1, "Les deux variables d'âge sont retirées : le modèle final utilise 21 variables de profil.");
}

// 10. Modèles
{
  const s = slide("6 · Comparaison des modèles", "LightGBM et Random Forest à égalité en tête",
`[Mouad Rahmani — 0:40]
Nous avons comparé quatre modèles avec une recherche de grille : régression logistique, Random Forest, LightGBM et un MLP. Le déséquilibre est géré par class_weight, sans SMOTE.
Première chose : un modèle qui dit toujours « bot » a déjà un F1 de 0,81. Le F1 seul ne suffit pas, nous regardons aussi la ROC-AUC.
LightGBM et Random Forest sont à égalité, à 0,990, l'écart est plus petit que la variation entre plis. Nous retenons LightGBM : rapide, et compatible avec l'explication exacte de SHAP.`);
  const hdr = ["Modèle", "F1 (CV)", "ROC-AUC", "Précision", "Rappel"].map((t) => ({ text: t, options: { bold: true, color: INK, fill: { color: TINT } } }));
  const data = [
    ["Toujours « bot »", "0,813", "0,500", "0,685", "1,000"],
    ["Logistic Regression", "0,9839", "0,9950", "0,9847", "0,9831"],
    ["MLP", "0,9860", "0,9971", "0,9842", "0,9879"],
    ["Random Forest", "0,9893", "0,9972", "0,9930", "0,9856"],
    ["LightGBM (retenu)", "0,9899", "0,9970", "0,9932", "0,9866"],
  ].map((r, i) => r.map((t, j) => ({ text: t, options: { color: i === 4 ? ACCENT : i === 0 ? MUTED : INK, bold: i === 4, align: j ? "center" : "left" } })));
  s.addTable([hdr, ...data], { x: 0.6, y: 2.0, w: 6.3, colW: [2.1, 1.05, 1.05, 1.05, 1.05], fontSize: 14, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: "D7DAE0" }, rowH: 0.48, margin: [3, 6, 3, 6] });
  caption(s, "Validation croisée à 5 plis sur 8 813 comptes", 0.6, 5.0, 6.3);
  analyse(s, 7.3, 2.0, 5.4, 2.9, [
    [B("Toujours « bot » : F1 0,813"), T(" — le F1 seul ne suffit pas")],
    [B("LightGBM – Random Forest : 0,0006, "), T("moins que la variation entre plis (± 0,002)")],
  ]);
  decision(s, 0.6, 5.6, 12.1, "LightGBM : meilleur F1 moyen, rapide, et explication exacte avec SHAP (TreeExplainer).");
}

// 11. Test final
{
  const s = slide("6 · Test final", "Sur le test : F1 0,991 et ROC-AUC 0,9965",
`[Mouad Rahmani — 0:35]
Sur le jeu de test, utilisé une seule fois : F1 de 0,991 et ROC-AUC de 0,9965, presque identiques à la validation croisée. Le critère du cahier des charges est largement atteint.
Par groupe, tous les groupes dépassent 94 %. Les plus difficiles sont social spambots 3, social spambots 1 et traditional spambots 3.
Conclusion : un type de bot que le modèle a déjà vu est très bien reconnu.`);
  stat(s, 0.6, 2.0, 2.9, "0,991", "F1 sur le test (objectif ≥ 0,90)", ACCENT);
  stat(s, 0.6, 3.45, 2.9, "0,9965", "ROC-AUC sur le test (objectif ≥ 0,95)", ACCENT);
  stat(s, 0.6, 4.9, 2.9, "> 94 %", "de bonnes réponses dans chacun des 8 groupes");
  s.addImage({ ...fit(FULL("f21_pergroup.png"), 3.8, 1.95, 8.9, 4.75), objectName: "f21" });
}

// 12. Erreurs
{
  const s = slide("7 · Analyse des erreurs", "6 humains signalés à tort sur 695",
`[Mouad Rahmani — 0:35]
Regardons les erreurs. Sur 695 humains du test, 6 sont signalés à tort, soit 0,9 %. Ce sont surtout des comptes qui ne likent presque jamais : ils ressemblent à des bots sur la variable la plus forte du modèle.
Du côté des bots, 21 sont manqués sur 1 509, surtout parmi les social spambots 1 et 3, les plus proches des humains.
Pour nous, cela veut dire qu'un score élevé doit déclencher une revue humaine, jamais une suspension automatique. Je laisse la parole à Oussama.`);
  s.addImage({ ...fit(FULL("f29_errors.png"), 0.6, 1.95, 8.4, 4.6), objectName: "f29" });
  analyse(s, 9.3, 1.95, 3.4, 4.6, [
    [B("6 faux positifs "), T("(0,9 % des humains) : comptes qui ne likent presque jamais")],
    [B("21 bots manqués "), T("sur 1 509 : surtout social_1 et social_3")],
    [T("Un score élevé → "), B("revue humaine"), T(", pas de suspension automatique")],
  ]);
}

// 13. Généralisation
sec("Généralisation et interprétation");
{
  const s = slide("8 · Généralisation (Q2)", "Sans social spambots à l'entraînement : 23 % détectés",
`[Oussama Yinssi — 0:40]
Voici le résultat le plus important. Comme le demande le cahier des charges, nous avons réentraîné le modèle sans aucun social spambot, puis nous l'avons testé sur eux.
Il n'en détecte que 23 %, contre 95 à 99 % quand il les a vus. Et selon la campagne : 65 % pour la campagne politique, 29 % pour Amazon, et seulement 11 % pour les applications.
Les humains restent bien classés, à 99,3 % : le modèle ne répond pas « humain » à tout, il ne reconnaît simplement pas ces bots. C'est exactement le changement de paradigme décrit par Cresci.`);
  s.addImage({ ...fit(FULL("f22_generalisation.png"), 0.6, 1.95, 8.6, 4.6), objectName: "f22" });
  stat(s, 9.5, 2.0, 3.2, "23,4 %", "des social spambots jamais vus détectés", ACCENT);
  stat(s, 9.5, 3.45, 3.2, "11 %", "pour la campagne d'applications (social_2)", ACCENT);
  stat(s, 9.5, 4.9, 3.2, "99,3 %", "des humains restent bien classés", HUMAN);
}

// 14. LOGO
{
  const s = slide("8 · Leave-one-group-out", "Un détecteur ne vaut que par la diversité des bots vus",
`[Oussama Yinssi — 0:30]
Nous avons étendu le test : chaque groupe de bots est retiré à tour de rôle de l'entraînement.
Certains groupes sont couverts par les autres, à 93-99 %. Mais trois groupes sont vraiment nouveaux : social spambots 3 à 56 %, traditional 3 à 38 %, et traditional 4 à seulement 19 %, car ses profils sont entièrement remplis.
La leçon : un détecteur ne vaut que par la diversité des bots qu'il a vus.`);
  s.addImage({ ...fit(FULL("f23_logo.png"), 0.6, 1.95, 8.6, 4.6), objectName: "f23" });
  analyse(s, 9.5, 1.95, 3.2, 4.6, [
    [B("Couverts : "), T("trad_2, social_2 (99 %), social_1, trad_1")],
    [B("Nouveaux : "), T("social_3 56 %, trad_3 38 %, trad_4 19 %")],
    [T("Humains : 99,0 – 99,4 % dans toutes les expériences")],
  ]);
}

// 15. Extensions
{
  const s = slide("9 · Extensions (Q3)", "Le profil suffit pour les bots connus",
`[Oussama Yinssi — 0:30]
Deux extensions. En multi-classe, le modèle reconnaît le type de faux compte avec un F1 macro de 0,985 : chaque type laisse une empreinte distincte.
Pour la question 3, sur les 6 995 comptes qui ont des tweets : sur les bots connus, le profil suffit, 0,991 contre 0,993 avec les tweets. Pour les bots nouveaux, nous ne pouvons pas conclure : les seuls bots non sociaux qui ont des tweets forment une seule campagne de 2010, ce qui est trop étroit pour entraîner un modèle.`);
  s.addImage({ ...fit(FULL("f24_multiclass.png"), 0.6, 1.95, 5.9, 3.7), objectName: "f24" });
  s.addImage({ ...fit(FULL("f25_rq3.png"), 6.8, 1.95, 5.9, 3.7), objectName: "f25" });
  caption(s, "Multi-classe (3 classes) : F1 macro 0,985", 0.6, 5.7, 5.9);
  caption(s, "Profil vs tweets sur 6 995 comptes", 6.8, 5.7, 5.9);
  analyse(s, 0.6, 6.05, 12.1, 0.85, [
    [B("Bots connus : "), T("le profil suffit (F1 0,991 ; 0,993 avec les tweets).   "), B("Bots nouveaux : "), T("sous-ensemble trop étroit pour conclure.")],
  ], "Q3.");
}

// 16. SHAP
{
  const s = slide("10 · Interprétabilité (Q1)", "Likes, nombre de tweets, abonnements, bannière",
`[Oussama Yinssi — 0:30]
Pour la question 1, SHAP mesure la contribution de chaque variable. Les likes dominent, puis le nombre de tweets, le nombre d'abonnements et la bannière.
À droite, l'effet est à seuil : en dessous d'une dizaine de likes, la variable pousse fortement vers « bot ». C'est ce qui explique l'avantage des arbres sur le modèle linéaire.
La bannière n'est que cinquième. Passons à la démonstration.`);
  s.addImage({ ...fit(FULL("f26a_shap_bar.png"), 0.6, 1.95, 5.8, 4.8), objectName: "f26a" });
  s.addImage({ ...fit(FULL("f27_dependence.png"), 6.7, 1.95, 6.0, 4.8), objectName: "f27" });
}

// 17. Démo
sec("Démonstration et conclusion");
{
  const s = slide("11 · Application de démonstration", "Démonstration en direct",
`[Oussama Yinssi — 5:00, démonstration]
Lancer : streamlit run app/streamlit_app.py
1. Exemple « humain typique » → 0,0 %. Montrer le graphique SHAP : les likes et les tweets poussent vers « humain ».
2. Exemple « social spambot » → 100 %. Montrer que l'explication désigne les likes et le nombre de tweets.
3. Exemple « traditional spambot » → 100 % : 950 abonnements, aucun like, un lien publicitaire.
4. Sur le social spambot, mettre les likes à 30 → 0,1 % : un bot qui like quelques tweets passe pour un humain.
5. Revenir à l'humain, mettre les likes à 0 → 85,7 % ; décocher la bannière → 98,7 %. C'est la limite du modèle, et la raison pour laquelle un score doit mener à une revue humaine.`);
  s.addImage({ ...fit(FIG("demo_bot_full.png"), 0.6, 1.9, 6.2, 5.0, "left"), objectName: "demo" });
  const hdr = ["Scénario", "« bot »"].map((t) => ({ text: t, options: { bold: true, color: INK, fill: { color: TINT } } }));
  const rows = [
    ["Humain typique", "0,0 %"], ["Type social spambot", "100 %"], ["Type traditional spambot", "100 %"],
    ["Spambot avec 30 likes", "0,1 %"], ["Humain sans likes", "85,7 %"], ["… et sans bannière", "98,7 %"],
  ].map((r, i) => [{ text: r[0], options: { color: INK } }, { text: r[1], options: { color: i >= 3 ? ACCENT : INK, bold: i >= 3, align: "right" } }]);
  s.addTable([hdr, ...rows], { x: 7.3, y: 1.95, w: 5.4, colW: [3.9, 1.5], fontSize: 15, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: "D7DAE0" }, rowH: 0.46, margin: [3, 6, 3, 6] });
  analyse(s, 7.3, 5.35, 5.4, 1.5, [
    [T("Même code de variables que le notebook")],
    [B("Limite visible : "), T("30 likes suffisent à tromper le modèle")],
  ], "À montrer.");
}

// 18. Conclusion
{
  const s = slide("12 · Conclusion", "Un score facile à 0,991, une généralisation limitée à 23 %",
`[Mouad Abiza — 0:30]
Pour conclure : sur les bots connus, notre modèle atteint F1 0,991 et ROC-AUC 0,9965, bien au-delà du cahier des charges. Mais ce score est facile : face à des bots jamais vus, il n'en détecte que 23 %.
Retirer les variables qui encodent l'époque améliore la généralisation ; le vrai levier est d'entraîner sur des campagnes plus variées. Nos limites : des données de 2009 à 2016, une proportion de bots artificielle, et une forte dépendance aux likes.
Merci de votre attention.`);
  const cols = [
    ["Q1 · Variables", "Likes donnés, nombre de tweets, abonnements, bannière."],
    ["Q2 · Généralisation", "Faible : 23 % des social spambots jamais vus (11 % pour les applications), contre 95–99 % s'ils sont vus."],
    ["Q3 · Profil ou tweets", "Le profil suffit pour les bots connus (0,991 ; 0,993 avec tweets). Bots nouveaux : données trop étroites."],
  ];
  cols.forEach(([h, t], i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 2.0, w: 3.8, h: 2.3, fill: { color: TINT }, line: { color: TINT } });
    s.addText(h, { x: x + 0.25, y: 2.15, w: 3.3, h: 0.45, fontSize: 17, bold: true, color: ACCENT, margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.25, y: 2.65, w: 3.3, h: 1.55, fontSize: 15, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addText("Limites", { x: 0.6, y: 4.65, w: 5.9, h: 0.4, fontSize: 17, bold: true, color: INK, margin: 0, isTextBox: true });
  s.addText([
    { text: "Données de 2009–2016 ; Twitter est devenu X", options: { bullet: { code: "2014" }, breakLine: true } },
    { text: "68,5 % de bots : proportion artificielle", options: { bullet: { code: "2014" }, breakLine: true } },
    { text: "Forte dépendance aux likes, faciles à manipuler", options: { bullet: { code: "2014" } } },
  ], { x: 0.6, y: 5.1, w: 5.9, h: 1.5, fontSize: 15, color: INK, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
  s.addText("Perspectives", { x: 6.8, y: 4.65, w: 5.9, h: 0.4, fontSize: 17, bold: true, color: INK, margin: 0, isTextBox: true });
  s.addText([
    { text: "Texte des tweets : TF-IDF, DistilBERT", options: { bullet: { code: "2014" }, breakLine: true } },
    { text: "Jeux plus récents (TwiBot-20/22)", options: { bullet: { code: "2014" }, breakLine: true } },
    { text: "Entraîner sur davantage de campagnes", options: { bullet: { code: "2014" } } },
  ], { x: 6.8, y: 5.1, w: 5.9, h: 1.5, fontSize: 15, color: INK, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
}

// 19. Annexe : décisions
{
  const s = slide("Annexe", "Les sept décisions du projet",
`[Annexe — non présentée, à garder en réserve]`);
  const hdr = ["", "Décision", "Justification"].map((t) => ({ text: t, options: { bold: true, color: INK, fill: { color: TINT } } }));
  const rows = [
    ["D1", "Bot Repository complet au lieu de Kaggle", "Kaggle n'a que 2 groupes : Q2 impossible"],
    ["D2", "26 colonnes supprimées, dont les dates de collecte", "Année de collecte = 100 % d'accuracy seule"],
    ["D3", "Âge du compte retiré", "−0,0006 de F1, mais 15 % → 23 % sur les bots jamais vus"],
    ["D4", "Profil seul pour le modèle principal", "69 % des humains n'ont pas de tweets"],
    ["D5", "class_weight, sans SMOTE", "Rappel déjà > 98 % ; minorité humaine"],
    ["D6", "LightGBM", "Meilleur F1 moyen, rapide, SHAP exact"],
    ["D7", "Même code de variables (notebook et application)", "Pas d'écart entre entraînement et utilisation"],
  ].map((r) => [{ text: r[0], options: { bold: true, color: ACCENT } }, { text: r[1], options: { color: INK } }, { text: r[2], options: { color: "4A5263" } }]);
  s.addTable([hdr, ...rows], { x: 0.6, y: 2.0, w: 12.1, colW: [0.7, 5.4, 6.0], fontSize: 15, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: "D7DAE0" }, rowH: 0.55, margin: [4, 8, 4, 8] });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  const skill = process.env.PPTX_SKILL;
  if (skill) {
    const { applyTheme } = require(path.join(skill, "scripts", "apply_theme.js"));
    await applyTheme(OUT, THEME);
  }
  console.log("written", OUT);
})();
