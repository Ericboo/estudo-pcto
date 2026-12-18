#!/usr/bin/env node
/**
 * Lightweight zero-dependency Firestore REST CLI for remote headless agents.
 *
 * Authentication (picks first available):
 *   1. FIREBASE_SERVICE_ACCOUNT_JSON   (raw JSON string of a Firebase Service Account key)
 *   2. GOOGLE_APPLICATION_CREDENTIALS  (path to a Firebase Service Account JSON file)
 *
 * Usage:
 *   node scripts/firestore-cli.mjs list <collectionPath> [pageSize]
 *   node scripts/firestore-cli.mjs get <docPath>
 *   node scripts/firestore-cli.mjs set <docPath> <jsonFileOrInlineJson>
 *   node scripts/firestore-cli.mjs patch <docPath> <jsonFileOrInlineJson>
 *   node scripts/firestore-cli.mjs delete <docPath>
 *
 * Example:
 *   node scripts/firestore-cli.mjs list subjects
 *   node scripts/firestore-cli.mjs get subjects/direito-administrativo
 *   node scripts/firestore-cli.mjs patch subjects/direito-administrativo/drills/da-drill-dia-06 '{"isCurrent":false}'
 */

import crypto from 'node:crypto';
import fs from 'node:fs';

const PROJECT_ID = process.env.FIREBASE_PROJECT_ID || 'estudo-pcto';
const BASE_URL = `https://firestore.googleapis.com/v1/projects/${PROJECT_ID}/databases/(default)/documents`;

function loadServiceAccount() {
  if (process.env.FIREBASE_SERVICE_ACCOUNT_JSON) {
    return JSON.parse(process.env.FIREBASE_SERVICE_ACCOUNT_JSON);
  }
  if (process.env.GOOGLE_APPLICATION_CREDENTIALS) {
    const raw = fs.readFileSync(process.env.GOOGLE_APPLICATION_CREDENTIALS, 'utf8');
    return JSON.parse(raw);
  }
  throw new Error(
    'Missing credentials. Set FIREBASE_SERVICE_ACCOUNT_JSON or GOOGLE_APPLICATION_CREDENTIALS.'
  );
}

function base64url(input) {
  return Buffer.from(input)
    .toString('base64')
    .replace(/=/g, '')
    .replace(/\+/g, '-')
    .replace(/\//g, '_');
}

async function getAccessToken(sa) {
  const now = Math.floor(Date.now() / 1000);
  const header = base64url(JSON.stringify({ alg: 'RS256', typ: 'JWT' }));
  const claim = base64url(
    JSON.stringify({
      iss: sa.client_email,
      scope: 'https://www.googleapis.com/auth/datastore',
      aud: sa.token_uri || 'https://oauth2.googleapis.com/token',
      iat: now,
      exp: now + 3600,
    })
  );
  const unsigned = `${header}.${claim}`;
  const sign = crypto.createSign('RSA-SHA256');
  sign.update(unsigned);
  const signature = base64url(sign.sign(sa.private_key));
  const assertion = `${unsigned}.${signature}`;

  const res = await fetch(sa.token_uri || 'https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
      assertion,
    }),
  });
  if (!res.ok) {
    throw new Error(`OAuth token error (${res.status}): ${await res.text()}`);
  }
  const data = await res.json();
  return data.access_token;
}

function toFirestoreValue(val) {
  if (val === null || val === undefined) return { nullValue: null };
  if (typeof val === 'boolean') return { booleanValue: val };
  if (typeof val === 'number') {
    return Number.isInteger(val)
      ? { integerValue: String(val) }
      : { doubleValue: val };
  }
  if (typeof val === 'string') return { stringValue: val };
  if (Array.isArray(val)) {
    return { arrayValue: { values: val.map(toFirestoreValue) } };
  }
  if (typeof val === 'object') {
    const fields = {};
    for (const [k, v] of Object.entries(val)) {
      if (v !== undefined) fields[k] = toFirestoreValue(v);
    }
    return { mapValue: { fields } };
  }
  throw new Error(`Unsupported value type: ${typeof val}`);
}

function fromFirestoreValue(v) {
  if (!v || typeof v !== 'object') return v;
  if ('nullValue' in v) return null;
  if ('booleanValue' in v) return v.booleanValue;
  if ('integerValue' in v) return Number(v.integerValue);
  if ('doubleValue' in v) return Number(v.doubleValue);
  if ('stringValue' in v) return v.stringValue;
  if ('timestampValue' in v) return v.timestampValue;
  if ('arrayValue' in v) {
    return (v.arrayValue.values || []).map(fromFirestoreValue);
  }
  if ('mapValue' in v) {
    const out = {};
    for (const [k, fv] of Object.entries(v.mapValue.fields || {})) {
      out[k] = fromFirestoreValue(fv);
    }
    return out;
  }
  return v;
}

function decodeDoc(doc) {
  const out = {};
  for (const [k, v] of Object.entries(doc.fields || {})) {
    out[k] = fromFirestoreValue(v);
  }
  return {
    _id: doc.name ? doc.name.split('/').pop() : undefined,
    _path: doc.name ? doc.name.split('/documents/')[1] : undefined,
    ...out,
  };
}

function parseJsonArg(arg) {
  if (!arg) throw new Error('Missing JSON argument (file path or inline JSON).');
  if (fs.existsSync(arg)) {
    return JSON.parse(fs.readFileSync(arg, 'utf8'));
  }
  return JSON.parse(arg);
}

async function main() {
  const [cmd, targetPath, extra] = process.argv.slice(2);
  if (!cmd || !targetPath) {
    console.error('Usage: node scripts/firestore-cli.mjs <list|get|set|patch|delete> <path> [jsonOrPageSize]');
    process.exit(1);
  }

  const sa = loadServiceAccount();
  const token = await getAccessToken(sa);
  const headers = {
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json',
  };
  const cleanPath = targetPath.replace(/^\/+/, '');

  if (cmd === 'list') {
    const pageSize = extra || '200';
    const res = await fetch(`${BASE_URL}/${cleanPath}?pageSize=${pageSize}`, { headers });
    if (!res.ok) throw new Error(`LIST failed (${res.status}): ${await res.text()}`);
    const data = await res.json();
    console.log(JSON.stringify((data.documents || []).map(decodeDoc), null, 2));
    return;
  }

  if (cmd === 'get') {
    const res = await fetch(`${BASE_URL}/${cleanPath}`, { headers });
    if (res.status === 404) {
      console.log('null');
      return;
    }
    if (!res.ok) throw new Error(`GET failed (${res.status}): ${await res.text()}`);
    console.log(JSON.stringify(decodeDoc(await res.json()), null, 2));
    return;
  }

  if (cmd === 'set' || cmd === 'patch') {
    const payload = parseJsonArg(extra);
    const fields = {};
    for (const [k, v] of Object.entries(payload)) {
      if (v !== undefined) fields[k] = toFirestoreValue(v);
    }
    let url = `${BASE_URL}/${cleanPath}`;
    if (cmd === 'patch') {
      const mask = Object.keys(fields)
        .map((f) => `updateMask.fieldPaths=${encodeURIComponent(f)}`)
        .join('&');
      url += `?${mask}`;
    }
    const res = await fetch(url, {
      method: 'PATCH',
      headers,
      body: JSON.stringify({ fields }),
    });
    if (!res.ok) throw new Error(`${cmd.toUpperCase()} failed (${res.status}): ${await res.text()}`);
    console.log(JSON.stringify(decodeDoc(await res.json()), null, 2));
    return;
  }

  if (cmd === 'delete') {
    const res = await fetch(`${BASE_URL}/${cleanPath}`, { method: 'DELETE', headers });
    if (!res.ok && res.status !== 404) {
      throw new Error(`DELETE failed (${res.status}): ${await res.text()}`);
    }
    console.log(JSON.stringify({ deleted: cleanPath }));
    return;
  }

  throw new Error(`Unknown command: ${cmd}`);
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
