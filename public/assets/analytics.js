{
// FiveV analytics: Google Analytics 4 with Consent Mode v2.
// - Advertising storage and signals are always off.
// - Visitors in the EEA, UK and Switzerland start with analytics off and see a
//   consent banner; everyone else starts with analytics on and can opt out
//   from "Cookie settings" in the footer. The choice is remembered.
// - Pages call window.fvTrack(name, params) for key events.
const ID = 'G-CYMQL0C7RQ';
window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
window.gtag = gtag;

const CONSENT_REGIONS = ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','IS','LI','NO','GB','CH'];
const ADS_OFF = { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' };
gtag('consent', 'default', { ...ADS_OFF, analytics_storage: 'denied', region: CONSENT_REGIONS, wait_for_update: 500 });
gtag('consent', 'default', { ...ADS_OFF, analytics_storage: 'granted' });

const KEY = 'fv-consent';
const read = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
const save = (v) => { try { localStorage.setItem(KEY, v); } catch (e) {} };
const choice = read();
if (choice === 'granted' || choice === 'denied') gtag('consent', 'update', { analytics_storage: choice });

gtag('js', new Date());
gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
const s = document.createElement('script');
s.async = true;
s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
document.head.appendChild(s);

window.fvTrack = (name, params) => { try { gtag('event', name, params || {}); } catch (e) {} };

// Consent banner. Shown automatically only to visitors whose time zone is in
// Europe (a stand-in for the regions above); anyone can open it from the footer.
const inEurope = (() => { try { return /^Europe\//.test(Intl.DateTimeFormat().resolvedOptions().timeZone || ''); } catch (e) { return false; } })();
function banner() {
  if (document.getElementById('fvc')) return;
  const d = document.createElement('div');
  d.id = 'fvc';
  d.className = 'fvc';
  d.setAttribute('role', 'dialog');
  d.setAttribute('aria-label', 'Cookie choice');
  d.innerHTML = '<p>We use Google Analytics cookies to see which pages help visitors. No advertising, and we never sell data. <a href="/privacy#cookies">Privacy</a></p>'
    + '<div class="fvcb"><button type="button" class="btn" data-c="granted">Accept</button><button type="button" class="btn ghost" data-c="denied">Decline</button></div>';
  d.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-c]');
    if (!b) return;
    const v = b.dataset.c;
    save(v);
    gtag('consent', 'update', { analytics_storage: v });
    d.remove();
    document.body.classList.remove('has-fvc');
  });
  document.body.appendChild(d);
  document.body.classList.add('has-fvc');
}
window.fvCookieSettings = banner;
const ready = () => {
  if (!read() && inEurope) banner();
  document.addEventListener('click', (e) => { if (e.target.closest('#fv-cookies')) { e.preventDefault(); banner(); } });
};
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
}
