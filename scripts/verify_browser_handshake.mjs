#!/usr/bin/env node
/**
 * verify_browser_handshake.mjs
 * 
 * Verifies Milestone 0 Browser Launch and Handshake:
 * - Checks CDP port 9222 responsiveness and version details
 * - Inspects active browser pages and URLs via CDP /json/list
 * - Validates handshake status and storage state file presence
 */

import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PROJECT_ROOT = path.resolve(__dirname, '..');
const EVIDENCE_DIR = path.join(PROJECT_ROOT, 'evidence');
const STATUS_PATH = path.join(EVIDENCE_DIR, 'handshake_status.json');
const AUTH_STATE_PATH = path.join(EVIDENCE_DIR, 'auth_state.json');

function httpGetJson(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try {
          resolve(JSON.parse(data));
        } catch (e) {
          reject(new Error(`Failed to parse JSON from ${url}: ${e.message}`));
        }
      });
    }).on('error', reject);
  });
}

async function verify() {
  console.log('--- MILESTONE 0 BROWSER HANDSHAKE VERIFICATION ---');

  // 1. Check CDP /json/version
  let versionInfo;
  try {
    versionInfo = await httpGetJson('http://127.0.0.1:9222/json/version');
    console.log('[PASS] CDP endpoint active on port 9222');
    console.log(`       Browser: ${versionInfo.Browser}`);
    console.log(`       Protocol Version: ${versionInfo['Protocol-Version']}`);
    console.log(`       WebSocket Debugger URL: ${versionInfo.webSocketDebuggerUrl}`);
  } catch (err) {
    console.error(`[FAIL] CDP endpoint on port 9222 unreachable: ${err.message}`);
    process.exit(1);
  }

  // 2. Check CDP /json/list
  let targets;
  try {
    targets = await httpGetJson('http://127.0.0.1:9222/json/list');
    console.log(`[PASS] Discovered ${targets.length} target(s) via CDP`);
    const pageTargets = targets.filter(t => t.type === 'page');
    for (const pt of pageTargets) {
      console.log(`       Page Title: "${pt.title}"`);
      console.log(`       Page URL:   ${pt.url}`);
    }
    const clearhandoffTab = pageTargets.find(t => t.url.includes('clearhandoff.com'));
    if (clearhandoffTab) {
      console.log(`[PASS] Confirmed ClearHandoff tab is active at: ${clearhandoffTab.url}`);
    } else {
      console.log(`[WARN] No tab specifically matching clearhandoff.com found yet in target list.`);
    }
  } catch (err) {
    console.error(`[FAIL] Could not query targets from CDP: ${err.message}`);
  }

  // 3. Check handshake_status.json
  if (fs.existsSync(STATUS_PATH)) {
    const statusData = JSON.parse(fs.readFileSync(STATUS_PATH, 'utf8'));
    console.log(`[PASS] handshake_status.json exists:`);
    console.log(`       Status:        ${statusData.status}`);
    console.log(`       Authenticated: ${statusData.authenticated}`);
    console.log(`       Current URL:   ${statusData.currentUrl}`);
    console.log(`       Timestamp:     ${statusData.timestamp}`);
  } else {
    console.log(`[INFO] handshake_status.json not created yet.`);
  }

  // 4. Check auth_state.json
  if (fs.existsSync(AUTH_STATE_PATH)) {
    const authData = JSON.parse(fs.readFileSync(AUTH_STATE_PATH, 'utf8'));
    console.log(`[PASS] auth_state.json exists:`);
    console.log(`       Cookies count:  ${(authData.cookies || []).length}`);
    console.log(`       Origins count:  ${(authData.origins || []).length}`);
  } else {
    console.log(`[INFO] auth_state.json not created yet (user has not signed in or session is pending).`);
  }

  console.log('--- VERIFICATION COMPLETE ---');
}

verify().catch(e => {
  console.error('Verification error:', e);
  process.exit(1);
});
