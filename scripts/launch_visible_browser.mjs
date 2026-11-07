#!/usr/bin/env node
/**
 * launch_visible_browser.mjs
 * 
 * Milestone 0: Visible Browser Launch & Human-in-the-Loop Sign-In Handshake
 * ClearHandoff Reverse Engineering & Architecture Verification
 * 
 * Mandate:
 * 1. Launch a VISIBLE (headed: headless: false) Chromium browser on the local screen.
 * 2. Navigate directly to https://www.clearhandoff.com/en/.
 * 3. Use persistent browser context at:
 *    C:\Users\Vignesh.M\teamwork_projects\clearhandoff_replication\browser_profile
 * 4. Configure remote debugging on port 9222 (--remote-debugging-port=9222).
 * 5. Monitor for human sign-in / sign-up and persist authenticated storage state to:
 *    C:\Users\Vignesh.M\teamwork_projects\clearhandoff_replication\evidence\auth_state.json
 */

import fs from 'fs';
import path from 'path';
import http from 'http';
import { fileURLToPath } from 'url';
import { createRequire } from 'module';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Project directories
const PROJECT_ROOT = path.resolve(__dirname, '..');
const PROFILE_DIR = path.join(PROJECT_ROOT, 'browser_profile');
const EVIDENCE_DIR = path.join(PROJECT_ROOT, 'evidence');
const AUTH_STATE_PATH = path.join(EVIDENCE_DIR, 'auth_state.json');
const STATUS_PATH = path.join(EVIDENCE_DIR, 'handshake_status.json');
const LOG_PATH = path.join(EVIDENCE_DIR, 'browser_launch.log');

const TARGET_URL = 'https://www.clearhandoff.com/en/';
const CDP_PORT = 9222;

// Ensure directories exist
for (const dir of [PROFILE_DIR, EVIDENCE_DIR]) {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
}

function log(msg) {
  const ts = new Date().toISOString();
  const line = `[${ts}] ${msg}`;
  console.log(line);
  try {
    fs.appendFileSync(LOG_PATH, line + '\n');
  } catch (e) {
    // ignore
  }
}

// Resolve Playwright Chromium
function getPlaywrightChromium() {
  try {
    const req = createRequire(import.meta.url);
    const pw = req('playwright-core');
    if (pw && pw.chromium) return pw.chromium;
  } catch (e) {
    // fallback
  }

  const fallbackPath = 'D:/Resume/AI ML Volvo/REA/node_modules/playwright-core/package.json';
  if (fs.existsSync(fallbackPath)) {
    const req = createRequire(fallbackPath);
    const pw = req('playwright-core');
    if (pw && pw.chromium) return pw.chromium;
  }

  throw new Error('Could not locate playwright-core in local or REA node_modules.');
}

// Find Chromium executable
function findChromiumExecutable(chromium) {
  const localAppData = process.env.LOCALAPPDATA || '';
  const playwrightBase = path.join(localAppData, 'ms-playwright');

  if (fs.existsSync(playwrightBase)) {
    const entries = fs.readdirSync(playwrightBase)
      .filter(name => name.startsWith('chromium-'))
      .sort((a, b) => (parseInt(b.replace(/\D/g, ''), 10) || 0) - (parseInt(a.replace(/\D/g, ''), 10) || 0));

    for (const dir of entries) {
      for (const sub of ['chrome-win64', 'chrome-win']) {
        const candidate = path.join(playwrightBase, dir, sub, 'chrome.exe');
        if (fs.existsSync(candidate)) {
          return candidate;
        }
      }
    }
  }

  const systemCandidates = [
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'
  ];
  for (const candidate of systemCandidates) {
    if (fs.existsSync(candidate)) return candidate;
  }

  return chromium.executablePath();
}

// Helper: Query CDP version info
function checkCdpStatus(port = CDP_PORT) {
  return new Promise((resolve) => {
    const req = http.get(`http://127.0.0.1:${port}/json/version`, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try {
          resolve({ ok: true, data: JSON.parse(data) });
        } catch (e) {
          resolve({ ok: false, error: e.message });
        }
      });
    });
    req.on('error', (err) => resolve({ ok: false, error: err.message }));
    req.setTimeout(1500, () => {
      req.destroy();
      resolve({ ok: false, error: 'Timeout' });
    });
  });
}

// Check for authentication signs in a page/context
async function evaluateAuthState(page, context) {
  const indicators = [];
  let isAuthenticated = false;
  let userDetails = {};

  try {
    const currentUrl = page.url();

    // 1. URL pattern check
    const authUrlPatterns = [
      /\/dashboard/i,
      /\/projects/i,
      /\/app\b/i,
      /\/review\b/i,
      /\/drawings\b/i,
      /\/models\b/i,
      /\/workspace/i,
      /\/account/i
    ];
    for (const pattern of authUrlPatterns) {
      if (pattern.test(currentUrl)) {
        indicators.push(`URL matches authenticated route: ${pattern}`);
        isAuthenticated = true;
      }
    }

    // 2. Cookie inspection
    const cookies = await context.cookies();
    const authCookiePatterns = [
      /^sessionid$/i,
      /^ch_auth/i,
      /^ch_token/i,
      /^sb-.*-auth-token/i,
      /^sb-access-token/i,
      /^sb-refresh-token/i,
      /^access_token$/i,
      /^refresh_token$/i,
      /^user_session$/i
    ];
    for (const c of cookies) {
      const name = c.name.toLowerCase();
      // Skip public security tokens, cloudflare, and marketing cookies
      if (['csrftoken', 'cf_clearance', '_gcl_au', 'test_cookie'].includes(name)) {
        continue;
      }
      for (const pattern of authCookiePatterns) {
        if (pattern.test(c.name)) {
          indicators.push(`Found authenticated cookie: ${c.name} (${c.domain})`);
          isAuthenticated = true;
        }
      }
    }

    // 3. LocalStorage & SessionStorage inspection
    try {
      const storageData = await page.evaluate(() => {
        const local = {};
        const session = {};
        try {
          for (let i = 0; i < localStorage.length; i++) {
            const k = localStorage.key(i);
            local[k] = localStorage.getItem(k);
          }
        } catch (e) {}
        try {
          for (let i = 0; i < sessionStorage.length; i++) {
            const k = sessionStorage.key(i);
            session[k] = sessionStorage.getItem(k);
          }
        } catch (e) {}
        return { local, session };
      });

      // Check keys
      for (const [key, val] of Object.entries(storageData.local || {})) {
        const lowerKey = key.toLowerCase();
        if (['chakra-ui-color-mode', 'i18nextlng', '_gcl_ls', 'loglevel'].includes(lowerKey)) {
          continue;
        }
        if (/access_token|refresh_token|ch_token|supabase\.auth\.token|sb-.*-auth-token|user_profile/i.test(key)) {
          indicators.push(`LocalStorage contains auth token: ${key}`);
          isAuthenticated = true;
          try {
            const parsed = JSON.parse(val);
            if (parsed.email) userDetails.email = parsed.email;
            if (parsed.user && parsed.user.email) userDetails.email = parsed.user.email;
          } catch (e) {}
        }
      }
    } catch (e) {
      // Storage access might be restricted on cross-origin frames
    }

    // 4. DOM inspection
    try {
      const domDetails = await page.evaluate(() => {
        const hasLogout = Array.from(document.querySelectorAll('a, button'))
          .some(el => /log\s*out|sign\s*out|abmelden/i.test(el.textContent || ''));
        const hasDashboardLink = Array.from(document.querySelectorAll('a'))
          .some(el => /\/dashboard|\/projects|\/drawings|\/models/i.test(el.getAttribute('href') || ''));
        const userAvatar = !!document.querySelector('[data-testid*="user"], [class*="avatar"], [class*="profile"]');
        return { hasLogout, hasDashboardLink, userAvatar };
      });

      if (domDetails.hasLogout) {
        indicators.push('Found logout / sign-out button in DOM');
        isAuthenticated = true;
      }
      if (domDetails.hasDashboardLink) {
        indicators.push('Found dashboard / projects navigation link in DOM');
        isAuthenticated = true;
      }
    } catch (e) {}

    return {
      isAuthenticated,
      currentUrl,
      title: await page.title().catch(() => ''),
      indicators,
      userDetails,
      cookieCount: cookies.length
    };
  } catch (err) {
    return {
      isAuthenticated: false,
      error: err.message,
      indicators: []
    };
  }
}

// Main execution
async function main() {
  const args = process.argv.slice(2);

  // Status check mode
  if (args.includes('--status')) {
    const cdp = await checkCdpStatus();
    console.log(JSON.stringify({ cdpStatus: cdp, statusFile: fs.existsSync(STATUS_PATH) ? JSON.parse(fs.readFileSync(STATUS_PATH, 'utf8')) : null }, null, 2));
    process.exit(0);
  }

  // Save state on demand mode
  if (args.includes('--save')) {
    log('Connecting to running browser on port 9222 to save storage state...');
    const chromium = getPlaywrightChromium();
    const browser = await chromium.connectOverCDP(`http://127.0.0.1:${CDP_PORT}`);
    const context = browser.contexts()[0];
    const page = context.pages().find(p => !p.isClosed()) || context.pages()[0];
    await context.storageState({ path: AUTH_STATE_PATH });
    log(`Saved storage state to ${AUTH_STATE_PATH}`);
    const authInfo = await evaluateAuthState(page, context);
    const authStatus = {
      status: authInfo.isAuthenticated ? 'authenticated' : 'waiting_for_user_login',
      authenticated: authInfo.isAuthenticated,
      timestamp: new Date().toISOString(),
      cdpPort: CDP_PORT,
      currentUrl: authInfo.currentUrl,
      title: authInfo.title,
      indicators: authInfo.indicators,
      userDetails: authInfo.userDetails,
      cookieCount: authInfo.cookieCount,
      browserProfile: PROFILE_DIR,
      authStatePath: AUTH_STATE_PATH,
      message: authInfo.isAuthenticated ? 'Authenticated session captured!' : 'Pre-authenticated state captured.'
    };
    fs.writeFileSync(STATUS_PATH, JSON.stringify(authStatus, null, 2), 'utf8');
    console.log(JSON.stringify(authStatus, null, 2));
    await browser.close();
    process.exit(0);
  }

  log('========================================================================');
  log('Starting ClearHandoff Visible Browser Automation (Milestone 0)');
  log(`Target URL: ${TARGET_URL}`);
  log(`Persistent Browser Profile: ${PROFILE_DIR}`);
  log(`CDP Port: ${CDP_PORT}`);
  log(`Evidence Directory: ${EVIDENCE_DIR}`);
  log('========================================================================');

  const chromium = getPlaywrightChromium();
  const execPath = findChromiumExecutable(chromium);
  log(`Resolved Chromium executable: ${execPath}`);

  // Launch persistent context
  log('Launching VISIBLE Chromium browser window...');
  const context = await chromium.launchPersistentContext(PROFILE_DIR, {
    executablePath: execPath,
    headless: false, // MANDATORY: Headed visible browser window on user screen
    args: [
      `--remote-debugging-port=${CDP_PORT}`,
      '--start-maximized',
      '--no-default-browser-check',
      '--no-first-run'
    ],
    viewport: null // allows full native window display
  });

  const pid = process.pid;
  log(`Browser launched successfully! Runner Process PID: ${pid}`);

  // Get or create page
  const pages = context.pages();
  const page = pages.length > 0 ? pages[0] : await context.newPage();

  log(`Navigating page to ${TARGET_URL}...`);
  try {
    await page.goto(TARGET_URL, { waitUntil: 'domcontentloaded', timeout: 30000 });
    log(`Navigation complete. Current URL: ${page.url()}`);
  } catch (err) {
    log(`Initial navigation warning: ${err.message}. Still proceeding with monitoring.`);
  }

  // Update initial status
  const initialStatus = {
    status: 'waiting_for_user_login',
    authenticated: false,
    timestamp: new Date().toISOString(),
    pid,
    cdpPort: CDP_PORT,
    currentUrl: page.url(),
    title: await page.title().catch(() => ''),
    browserProfile: PROFILE_DIR,
    authStatePath: AUTH_STATE_PATH,
    message: 'VISIBLE browser opened on user screen. Waiting for human sign-in / sign-up...'
  };
  fs.writeFileSync(STATUS_PATH, JSON.stringify(initialStatus, null, 2), 'utf8');

  log('------------------------------------------------------------------------');
  log('HUMAN-IN-THE-LOOP ACTIVE:');
  log('Please sign in or sign up in the visible browser window on your screen.');
  log('This script will actively monitor and detect authentication automatically.');
  log('CDP is active at http://127.0.0.1:9222 for DevTools and inspection.');
  log('------------------------------------------------------------------------');

  let authSaved = false;

  // Polling loop to detect authentication
  const monitorInterval = setInterval(async () => {
    try {
      const activePages = context.pages();
      const currentPage = activePages.find(p => !p.isClosed()) || page;

      if (!currentPage || currentPage.isClosed()) {
        log('Active page closed or not accessible.');
        return;
      }

      const authInfo = await evaluateAuthState(currentPage, context);

      if (authInfo.isAuthenticated) {
        log(`[AUTH DETECTED] Route: ${authInfo.currentUrl} | Indicators: ${authInfo.indicators.join('; ')}`);

        // Save authenticated storage state
        await context.storageState({ path: AUTH_STATE_PATH });
        log(`[SAVED] Authenticated storage state successfully written to: ${AUTH_STATE_PATH}`);

        const authStatus = {
          status: 'authenticated',
          authenticated: true,
          timestamp: new Date().toISOString(),
          pid,
          cdpPort: CDP_PORT,
          currentUrl: authInfo.currentUrl,
          title: authInfo.title,
          indicators: authInfo.indicators,
          userDetails: authInfo.userDetails,
          cookieCount: authInfo.cookieCount,
          browserProfile: PROFILE_DIR,
          authStatePath: AUTH_STATE_PATH,
          message: 'Human-in-the-loop sign-in handshake SUCCESSFUL! Session state captured.'
        };
        fs.writeFileSync(STATUS_PATH, JSON.stringify(authStatus, null, 2), 'utf8');
        authSaved = true;
      } else {
        // Still waiting
        const waitingStatus = {
          status: 'waiting_for_user_login',
          authenticated: false,
          timestamp: new Date().toISOString(),
          pid,
          cdpPort: CDP_PORT,
          currentUrl: authInfo.currentUrl,
          title: authInfo.title,
          browserProfile: PROFILE_DIR,
          authStatePath: AUTH_STATE_PATH,
          message: 'Waiting for human-in-the-loop sign-in or sign-up in visible browser window.'
        };
        fs.writeFileSync(STATUS_PATH, JSON.stringify(waitingStatus, null, 2), 'utf8');
      }
    } catch (pollErr) {
      // Ignore transient polling errors
    }
  }, 2500);

  // Clean shutdown handlers
  async function cleanup() {
    clearInterval(monitorInterval);
    log('Shutting down visible browser session...');
    try {
      if (context) {
        // Save final storage state before exit
        await context.storageState({ path: AUTH_STATE_PATH }).catch(() => {});
        await context.close().catch(() => {});
      }
    } catch (e) {}
    log('Browser session closed.');
    process.exit(0);
  }

  process.on('SIGINT', cleanup);
  process.on('SIGTERM', cleanup);

  context.on('close', () => {
    log('Browser window was closed by user or system.');
    clearInterval(monitorInterval);
    process.exit(0);
  });
}

main().catch((err) => {
  log(`FATAL ERROR: ${err.message}\n${err.stack}`);
  process.exit(1);
});
