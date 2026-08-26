/** @OnlyCurrentDoc */

/**
 * Web Metadata & Contact Extractor — Google Sheets Add-on
 * https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor
 *
 * Setup:
 *   1. In your Sheet: Extensions > Apps Script, paste this file over Code.gs, Save.
 *   2. Reload the Sheet. A new menu "Metadata Extractor" appears.
 *   3. Menu > Set RapidAPI Key... (get a free key, 1000 req/month, no card:
 *      https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
 *   4. Use the functions below in any cell, or select a range of URLs and use
 *      Menu > Fill selected rows (Title, Description, Emails, Tech Stack, SEO Score).
 */

const WME_HOST = 'web-metadata-and-contact-extractor.p.rapidapi.com';
const WME_BASE = 'https://' + WME_HOST;
const WME_SIGNUP_URL = 'https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor';
const WME_CACHE_SECONDS = 21600; // 6h — avoid re-billing identical formula recalculations

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Metadata Extractor')
    .addItem('Set RapidAPI Key...', 'wmeSetApiKey_')
    .addItem('Fill selected rows (Title, Emails, Tech Stack, SEO Score)', 'wmeFillSelection_')
    .addSeparator()
    .addItem('Get a free API key (opens browser)', 'wmeOpenSignup_')
    .addToUi();
}

function wmeSetApiKey_() {
  const ui = SpreadsheetApp.getUi();
  const res = ui.prompt('RapidAPI Key', 'Pega tu X-RapidAPI-Key (gratis, 1000 llamadas/mes):', ui.ButtonSet.OK_CANCEL);
  if (res.getSelectedButton() !== ui.Button.OK) return;
  const key = res.getResponseText().trim();
  if (!key) return;
  PropertiesService.getDocumentProperties().setProperty('WME_API_KEY', key);
  ui.alert('Guardada. Ya puedes usar las funciones =WME_TITLE(), =WME_EMAILS(), etc.');
}

function wmeOpenSignup_() {
  const html = HtmlService.createHtmlOutput(
    '<script>window.open("' + WME_SIGNUP_URL + '","_blank");google.script.host.close();</script>'
  );
  SpreadsheetApp.getUi().showModalDialog(html, 'Abriendo RapidAPI...');
}

function wmeApiKey_() {
  return PropertiesService.getDocumentProperties().getProperty('WME_API_KEY');
}

function wmeFetch_(endpoint, url) {
  const key = wmeApiKey_();
  if (!key) {
    throw new Error('Sin API key. Menu Metadata Extractor > Set RapidAPI Key... (gratis: ' + WME_SIGNUP_URL + ')');
  }
  const cache = CacheService.getDocumentCache();
  const cacheKey = 'wme_' + endpoint + '_' + url;
  const cached = cache && cache.get(cacheKey);
  if (cached) return JSON.parse(cached);

  const resp = UrlFetchApp.fetch(WME_BASE + endpoint + '?url=' + encodeURIComponent(url), {
    method: 'get',
    headers: {
      'X-RapidAPI-Key': key,
      'X-RapidAPI-Host': WME_HOST,
    },
    muteHttpExceptions: true,
  });
  const code = resp.getResponseCode();
  if (code === 401 || code === 403) throw new Error('API key invalida o sin suscripcion activa.');
  if (code === 429) throw new Error('Cuota mensual agotada.');
  if (code >= 400) throw new Error('Error API (' + code + ')');

  const data = JSON.parse(resp.getContentText());
  if (cache) cache.put(cacheKey, JSON.stringify(data), WME_CACHE_SECONDS);
  return data;
}

/** Wraps a formula body so failures show as readable text in the cell, not a raw #ERROR!. */
function wmeSafe_(fn) {
  try {
    return fn();
  } catch (e) {
    return String(e.message || e);
  }
}

/** Page <title>. Usage: =WME_TITLE("https://example.com") */
function WME_TITLE(url) {
  return wmeSafe_(() => wmeFetch_('/api/v1/link-preview', url).title || '(sin titulo)');
}

/** Meta description / OG description. */
function WME_DESCRIPTION(url) {
  return wmeSafe_(() => wmeFetch_('/api/v1/link-preview', url).description || '(sin descripcion)');
}

/** OpenGraph image URL. */
function WME_OGIMAGE(url) {
  return wmeSafe_(() => wmeFetch_('/api/v1/link-preview', url).og_image || '');
}

/** Comma-separated public emails found on the page/domain. */
function WME_EMAILS(url) {
  return wmeSafe_(() => {
    const emails = wmeFetch_('/api/v1/contacts', url).emails || [];
    return emails.length ? emails.join(', ') : '(sin emails publicos)';
  });
}

/** Comma-separated social profile links found on the page. */
function WME_SOCIALS(url) {
  return wmeSafe_(() => {
    const links = wmeFetch_('/api/v1/contacts', url).social_links || {};
    const vals = Object.values(links).filter(Boolean);
    return vals.length ? vals.join(', ') : '(sin redes sociales)';
  });
}

/** Comma-separated detected technologies (CMS, analytics, frameworks...). */
function WME_TECHSTACK(url) {
  return wmeSafe_(() => {
    const techs = wmeFetch_('/api/v1/tech-stack', url).detected_technologies || [];
    return techs.length ? techs.join(', ') : '(nada detectado)';
  });
}

/** SEO audit score, 0-100. */
function WME_SEOSCORE(url) {
  return wmeSafe_(() => wmeFetch_('/api/v1/seo-audit', url).seo_score_percentage || 0);
}

/**
 * Bulk-fill the selected range: column A must be URLs.
 * Writes Title/Description/Emails/Tech Stack/SEO Score into the next 5 columns.
 * Uses one /api/v1/extract call per row (cheaper than 4 separate endpoint calls).
 */
function wmeFillSelection_() {
  const ui = SpreadsheetApp.getUi();
  const key = wmeApiKey_();
  if (!key) {
    ui.alert('Primero configura tu API key: Menu Metadata Extractor > Set RapidAPI Key...');
    return;
  }
  const sheet = SpreadsheetApp.getActiveSheet();
  const range = sheet.getActiveRange();
  const startRow = range.getRow();
  const numRows = range.getNumRows();
  const col = range.getColumn();

  let processed = 0;
  let failed = 0;
  for (let i = 0; i < numRows; i++) {
    const row = startRow + i;
    const url = sheet.getRange(row, col).getValue();
    if (!url || typeof url !== 'string' || !url.startsWith('http')) continue;

    try {
      const resp = UrlFetchApp.fetch(WME_BASE + '/api/v1/extract?url=' + encodeURIComponent(url), {
        method: 'get',
        headers: { 'X-RapidAPI-Key': key, 'X-RapidAPI-Host': WME_HOST },
        muteHttpExceptions: true,
      });
      if (resp.getResponseCode() >= 400) throw new Error('HTTP ' + resp.getResponseCode());
      const data = JSON.parse(resp.getContentText());
      const meta = data.metadata || {};
      const emails = (data.contacts && data.contacts.emails) || [];
      const techs = data.detected_technologies || [];

      sheet.getRange(row, col + 1).setValue(meta.title || '');
      sheet.getRange(row, col + 2).setValue(meta.description || '');
      sheet.getRange(row, col + 3).setValue(emails.join(', '));
      sheet.getRange(row, col + 4).setValue(techs.join(', '));
      sheet.getRange(row, col + 5).setValue(data.seo_score_percentage || '');
      processed++;
    } catch (e) {
      sheet.getRange(row, col + 1).setValue('ERROR: ' + e.message);
      failed++;
    }
    Utilities.sleep(150); // stay well under rate limits
  }
  ui.alert('Listo. ' + processed + ' filas procesadas, ' + failed + ' con error.');
}
