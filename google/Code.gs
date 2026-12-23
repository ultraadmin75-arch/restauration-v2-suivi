// Mémoire commune du suivi. À coller dans le Google Sheet : Extensions, puis Apps Script.
// 1. Lancer « installer » une fois : il crée les onglets et le code d'équipe (onglet « Accès »).
// 2. Déployer, Nouveau déploiement, Application Web. Exécuter en tant que : moi. Accès : tout le monde.
const DONNEES = 'Données', ACCES = 'Accès';

function installer() {
  const f = SpreadsheetApp.getActiveSpreadsheet();
  if (!f.getSheetByName(DONNEES)) {
    const d = f.insertSheet(DONNEES);
    d.getRange('A:C').setNumberFormat('@');
    d.getRange(1, 1, 1, 3).setValues([['Identifiant', 'Écran', 'JSON']]);
    d.setFrozenRows(1);
  }
  if (!f.getSheetByName(ACCES)) {
    const a = f.insertSheet(ACCES);
    a.getRange('A:B').setNumberFormat('@');
    a.getRange(1, 1, 1, 2).setValues([['Code d’équipe', Utilities.getUuid().replace(/-/g, '').slice(0, 10)]]);
  }
  monter();
}
function rev() { return PropertiesService.getScriptProperties().getProperty('rev') || '0'; }
function monter() { PropertiesService.getScriptProperties().setProperty('rev', String(Date.now()) + Math.floor(Math.random() * 1000)); }
function onEdit() { monter(); } // une correction faite à la main dans le Sheet arrive aussi sur la page
function lire(o) { const n = o.getLastRow(); return n < 2 ? [] : o.getRange(2, 1, n - 1, 3).getValues().map(l => l.map(String)); }
function sortie(x) { return ContentService.createTextOutput(JSON.stringify(x)).setMimeType(ContentService.MimeType.JSON); }
function doGet() { return sortie({ ok: true, message: 'Le script du suivi fonctionne.' }); }

function doPost(e) {
  let r;
  try { r = JSON.parse(e.postData.contents); } catch (_) { return sortie({ erreur: 'demande' }); }
  const f = SpreadsheetApp.getActiveSpreadsheet();
  const code = String(f.getSheetByName(ACCES).getRange('B1').getValue()).trim();
  if (!code || String(r.code || '').trim() !== code) return sortie({ erreur: 'code' });
  const o = f.getSheetByName(DONNEES), ops = Array.isArray(r.ops) ? r.ops.slice(0, 200) : [];
  if (!ops.length) {
    const v = rev();
    return sortie(v === r.rev ? { ok: true, rev: v } : { ok: true, rev: v, lignes: lire(o) });
  }
  for (const x of ops) {
    if (!/^[\w|-]{1,200}$/.test(x.id || '')) return sortie({ erreur: 'demande' });
    if (!x.sup && (!/^[\w-]{1,160}$/.test(x.e || '') || typeof x.v !== 'object' || JSON.stringify(x.v).length > 49000)) return sortie({ erreur: 'demande' });
  }
  // Une personne à la fois : deux enregistrements simultanés ne s'écrasent pas.
  const verrou = LockService.getScriptLock();
  if (!verrou.tryLock(20000)) return sortie({ erreur: 'occupe' });
  try {
    const ids = lire(o).map(l => l[0]);
    for (const x of ops) {
      const i = ids.indexOf(x.id);
      if (x.sup) { if (i >= 0) { o.deleteRow(i + 2); ids.splice(i, 1); } continue; }
      const l = [[x.id, x.e, JSON.stringify(x.v)]];
      if (i >= 0) o.getRange(i + 2, 1, 1, 3).setValues(l);
      else { o.appendRow(l[0]); ids.push(x.id); }
    }
    SpreadsheetApp.flush();
    monter();
    return sortie({ ok: true, rev: rev(), lignes: lire(o) });
  } finally { verrou.releaseLock(); }
}
