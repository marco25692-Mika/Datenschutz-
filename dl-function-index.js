// Ja-Wort – Dienstleister-Pakete („Mit Bildern“ / „Top“) und Bilder-Upload.
// Läuft als Cloud Function (2. Gen., Node 22). Keine Abhängigkeiten außer dem Functions Framework.
// Die PayPal-Zahlung wird HIER auf dem Server abgeschlossen (capture) und geprüft – nur dann wird freigeschaltet.
const functions = require("@google-cloud/functions-framework");
const crypto = require("crypto");

const PROJECT = "ja-wort-hochzeitsplaner";
const DB = `https://firestore.googleapis.com/v1/projects/${PROJECT}/databases/(default)/documents`;
const PAYPAL = "https://api-m.paypal.com";
const PAYPAL_CLIENT_ID = "BAA_pJcEX8Kr-THvUSsFwl_HXaCWkhAy7aW0wFhS1tusTXqZvMX6r5vCr6b74xvqJxhXWkpR596rGxuz1I";
const ORIGINS = ["https://ja-wort-hochzeitsplaner.web.app", "https://ja-wort-hochzeitsplaner.firebaseapp.com"];

// Pakete: Preis in Euro, Laufzeit in Monaten, ob „Top“ (ganz oben) enthalten ist
const PAKETE = {
  bilder1: { preis: "5.00", monate: 1, top: false, name: "Mit Bildern – 1 Monat" },
  bilder3: { preis: "12.00", monate: 3, top: false, name: "Mit Bildern – 3 Monate" },
  bilder12: { preis: "50.00", monate: 12, top: false, name: "Mit Bildern – 1 Jahr" },
  top1: { preis: "19.00", monate: 1, top: true, name: "Top – 1 Monat" },
  top3: { preis: "49.00", monate: 3, top: true, name: "Top – 3 Monate" },
  top12: { preis: "159.00", monate: 12, top: true, name: "Top – 1 Jahr" },
};
const MAX_BILDER = 3, MAX_BILD_BYTES = 350 * 1024; // je Bild als data-URL

// ---------- Hilfsfunktionen ----------
async function gToken() {
  const r = await fetch("http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token", { headers: { "Metadata-Flavor": "Google" } });
  return (await r.json()).access_token;
}
async function fs(method, path, body) {
  const r = await fetch(`${DB}/${path}`, {
    method, headers: { Authorization: "Bearer " + (await gToken()), "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (r.status === 404) return null;
  const j = await r.json();
  if (!r.ok) throw new Error("Firestore " + r.status + " " + JSON.stringify(j).slice(0, 300));
  return j;
}
const S = (v) => ({ stringValue: String(v) });
const T = (d) => ({ timestampValue: d.toISOString() });
const val = (f, k) => { const v = f && f[k]; if (!v) return null; return v.stringValue ?? v.timestampValue ?? v.booleanValue ?? v.integerValue ?? v.doubleValue ?? null; };
const dateOf = (f, k) => { const v = val(f, k); const d = v ? new Date(v) : null; return d && !isNaN(d) ? d : null; };
function plusMonate(start, m) { const d = new Date(start); d.setMonth(d.getMonth() + m); return d; }

async function paypalToken() {
  const secret = (process.env.PAYPAL_SECRET || "").trim();
  if (!secret) throw new Error("PayPal-Schlüssel fehlt");
  const r = await fetch(`${PAYPAL}/v1/oauth2/token`, {
    method: "POST",
    headers: { Authorization: "Basic " + Buffer.from(PAYPAL_CLIENT_ID + ":" + secret).toString("base64"), "Content-Type": "application/x-www-form-urlencoded" },
    body: "grant_type=client_credentials",
  });
  const j = await r.json();
  if (!r.ok) throw new Error("PayPal-Anmeldung fehlgeschlagen");
  return j.access_token;
}

async function zaehlen(felder) {
  // Tageszähler fürs Dashboard (visits/JJJJ-MM-TT), z. B. dl_kauf_top, dl_umsatz_cent
  const tag = new Date(Date.now() + 3600e3).toISOString().slice(0, 10);
  const transforms = Object.entries(felder).map(([k, n]) => ({ fieldPath: k, increment: { integerValue: String(n) } }));
  await fetch(`https://firestore.googleapis.com/v1/projects/${PROJECT}/databases/(default)/documents:commit`, {
    method: "POST", headers: { Authorization: "Bearer " + (await gToken()), "Content-Type": "application/json" },
    body: JSON.stringify({ writes: [{ transform: { document: `projects/${PROJECT}/databases/(default)/documents/visits/${tag}`, fieldTransforms: transforms } }] }),
  }).catch(() => {});
}

async function tokenFuer(id) {
  const p = await fs("GET", `dl_private/${id}`);
  let token = val(p && p.fields, "token");
  if (!token) {
    token = crypto.randomBytes(18).toString("hex");
    await fs("PATCH", `dl_private/${id}?updateMask.fieldPaths=token&updateMask.fieldPaths=createdAt`, { fields: { token: S(token), createdAt: T(new Date()) } });
  }
  return token;
}
async function pruefeToken(id, token) {
  if (!/^[a-z0-9-]{3,80}$/.test(id || "") || !/^[a-f0-9]{36}$/.test(token || "")) return false;
  const p = await fs("GET", `dl_private/${id}`);
  const t = val(p && p.fields, "token");
  return !!t && crypto.timingSafeEqual(Buffer.from(t), Buffer.from(token));
}
function status(f) {
  const jetzt = new Date(), b = dateOf(f, "bilderBis"), a = dateOf(f, "anzeigeBis");
  return { name: val(f, "name"), bilderBis: b && b > jetzt ? b.toISOString() : null, topBis: a && a > jetzt ? a.toISOString() : null };
}

// ---------- Aktionen ----------
async function zahlung({ orderID, id, paket }) {
  const P = PAKETE[paket];
  if (!P || !/^[A-Z0-9]{10,30}$/.test(orderID || "") || !/^[a-z0-9-]{3,80}$/.test(id || "")) return [400, { fehler: "Ungültige Angaben." }];

  // Schon verbucht? Dann gleiches Ergebnis zurückgeben (z. B. bei doppeltem Klick)
  const alt = await fs("GET", `dl_bestellungen/${orderID}`);
  if (alt) {
    const dl = await fs("GET", `dienstleister/${val(alt.fields, "dienstleister")}`);
    return [200, { ok: true, ...status(dl.fields), token: await tokenFuer(val(alt.fields, "dienstleister")), id: val(alt.fields, "dienstleister") }];
  }
  const dl = await fs("GET", `dienstleister/${id}`);
  if (!dl) return [404, { fehler: "Eintrag nicht gefunden." }];

  // Zahlung bei PayPal abschließen und prüfen
  const pt = await paypalToken();
  let r = await fetch(`${PAYPAL}/v2/checkout/orders/${orderID}/capture`, { method: "POST", headers: { Authorization: "Bearer " + pt, "Content-Type": "application/json", Prefer: "return=representation" } });
  let o = await r.json();
  if (!r.ok && o && o.details && o.details[0] && o.details[0].issue === "ORDER_ALREADY_CAPTURED") {
    r = await fetch(`${PAYPAL}/v2/checkout/orders/${orderID}`, { headers: { Authorization: "Bearer " + pt } });
    o = await r.json();
  }
  const pu = o && o.purchase_units && o.purchase_units[0];
  const cap = pu && pu.payments && pu.payments.captures && pu.payments.captures[0];
  const betragOk = cap && cap.status === "COMPLETED" && cap.amount && cap.amount.currency_code === "EUR" && cap.amount.value === P.preis;
  if (!betragOk || pu.custom_id !== `${id}|${paket}`) {
    console.error("Zahlung nicht ok", orderID, JSON.stringify(o).slice(0, 500));
    return [402, { fehler: "Die Zahlung konnte nicht bestätigt werden. Falls Geld abgebucht wurde, melde dich bitte bei uns – wir klären das sofort." }];
  }

  // Laufzeit verlängern: ab jetzt oder ab bestehendem Ende, je nachdem was später ist
  const f = dl.fields, jetzt = new Date();
  const bilderAlt = dateOf(f, "bilderBis"), topAlt = dateOf(f, "anzeigeBis");
  const felder = {}, mask = [];
  let topNeu = null;
  if (P.top) {
    topNeu = plusMonate(topAlt && topAlt > jetzt ? topAlt : jetzt, P.monate);
    felder.anzeigeBis = T(topNeu); mask.push("anzeigeBis");
  }
  let bilderNeu = P.top ? topNeu : plusMonate(bilderAlt && bilderAlt > jetzt ? bilderAlt : jetzt, P.monate);
  if (bilderAlt && bilderAlt > bilderNeu) bilderNeu = bilderAlt;
  felder.bilderBis = T(bilderNeu); mask.push("bilderBis");
  await fs("PATCH", `dienstleister/${id}?` + mask.map((k) => "updateMask.fieldPaths=" + k).join("&"), { fields: felder });

  const payer = o.payer || {};
  await fs("PATCH", `dl_bestellungen/${orderID}`, { fields: {
    dienstleister: S(id), paket: S(paket), betrag: S(P.preis), captureId: S(cap.id), zeit: T(jetzt),
    zahlerEmail: S(payer.email_address || ""), zahlerName: S(((payer.name || {}).given_name || "") + " " + ((payer.name || {}).surname || "")),
  } });
  await zaehlen({ [P.top ? "dl_kauf_top" : "dl_kauf_bilder"]: 1, dl_umsatz_cent: Math.round(parseFloat(P.preis) * 100) });

  const dl2 = await fs("GET", `dienstleister/${id}`);
  return [200, { ok: true, ...status(dl2.fields), token: await tokenFuer(id), id }];
}

async function info({ id, token }) {
  if (!(await pruefeToken(id, token))) return [403, { fehler: "Der Link ist ungültig." }];
  const dl = await fs("GET", `dienstleister/${id}`);
  const b = await fs("GET", `dl_bilder/${id}`);
  const bilder = ((b && b.fields && b.fields.bilder && b.fields.bilder.arrayValue.values) || []).map((v) => v.stringValue);
  return [200, { ok: true, ...status(dl.fields), bilder }];
}

async function bilderSpeichern({ id, token, bilder, rechte }) {
  if (!(await pruefeToken(id, token))) return [403, { fehler: "Der Link ist ungültig." }];
  if (rechte !== true) return [400, { fehler: "Bitte bestätige, dass du die Rechte an den Bildern hast." }];
  const dl = await fs("GET", `dienstleister/${id}`);
  const b = dateOf(dl.fields, "bilderBis");
  if (!b || b < new Date()) return [402, { fehler: "Für Bilder wird das Paket „Mit Bildern“ oder „Top“ benötigt." }];
  if (!Array.isArray(bilder) || bilder.length > MAX_BILDER) return [400, { fehler: "Höchstens 3 Bilder." }];
  for (const x of bilder) {
    if (typeof x !== "string" || !/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(x) || x.length > MAX_BILD_BYTES) return [400, { fehler: "Ein Bild ist zu groß oder kein JPEG." }];
  }
  await fs("PATCH", `dl_bilder/${id}`, { fields: { bilder: { arrayValue: { values: bilder.map(S) } }, geaendert: T(new Date()) } });
  return [200, { ok: true }];
}

async function aufraeumen() {
  // Täglich (Cloud Scheduler): Bilder löschen, deren Paket seit mehr als 30 Tagen abgelaufen ist
  const liste = await fs("GET", "dl_bilder?pageSize=300");
  let geloescht = 0;
  for (const d of (liste && liste.documents) || []) {
    const id = d.name.split("/").pop();
    const dl = await fs("GET", `dienstleister/${id}`);
    const b = dl ? dateOf(dl.fields, "bilderBis") : null;
    if (!dl || !b || b.getTime() + 30 * 864e5 < Date.now()) { await fs("DELETE", `dl_bilder/${id}`); geloescht++; }
  }
  return [200, { ok: true, geloescht }];
}

// ---------- HTTP ----------
functions.http("dl", async (req, res) => {
  const origin = req.get("origin") || "";
  if (ORIGINS.includes(origin)) res.set("Access-Control-Allow-Origin", origin);
  res.set("Vary", "Origin");
  if (req.method === "OPTIONS") {
    res.set("Access-Control-Allow-Methods", "POST");
    res.set("Access-Control-Allow-Headers", "Content-Type");
    res.set("Access-Control-Max-Age", "3600");
    return res.status(204).send("");
  }
  if (req.method !== "POST") return res.status(405).json({ fehler: "Nur POST." });
  try {
    const b = req.body || {};
    const aktion = { zahlung, info, bilder: bilderSpeichern, aufraeumen }[b.aktion];
    if (!aktion) return res.status(400).json({ fehler: "Unbekannte Aktion." });
    const [code, out] = await aktion(b);
    res.status(code).json(out);
  } catch (e) {
    console.error(e);
    res.status(500).json({ fehler: "Da ist etwas schiefgelaufen. Bitte versuche es gleich noch einmal oder melde dich bei uns." });
  }
});
