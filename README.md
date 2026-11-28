# fivev.io

The FiveV website: senior-led AI strategy, enablement and governance.
Static pages on **Firebase Hosting**, a contact-form **Cloud Function** that emails through the existing Hostinger mailbox, and automatic deploys from GitHub Actions.

```
public/              the website (what visitors see)
  index.html         homepage, edited by hand
  insights/          article pages (generated)
  brand/             logos (imported from the old site on the first deploy)
content/insights.json  article text in Markdown, the source for /insights
scripts/build.py     regenerates insights, privacy, 404 and sitemap
functions/index.js   contact form → email via smtp.hostinger.com
firebase.json        hosting config, redirects from old URLs, /api/contact route
.github/workflows/deploy.yml   deploys on every push to main
```

## One-time setup

### 1. Firebase project
1. In the [Firebase console](https://console.firebase.google.com), **Add project** with the project ID `fivev-web`.
   If that ID is taken, use another and replace `fivev-web` in `.firebaserc`, `.github/workflows/deploy.yml` and `functions/index.js`.
2. Upgrade it to the **Blaze** plan, linked to the same billing account as Civic Report. Hosting and this function stay within the free allowances at normal traffic.
3. Open **Build → Hosting → Get started** once, so Hosting is switched on.

### 2. Mailbox password as a secret
In the [Google Cloud console](https://console.cloud.google.com/security/secret-manager) for project `fivev-web`, go to **Security → Secret Manager → Create secret**:
- Name: `SMTP_PASS`
- Value: the password of the **support@fivev.io** mailbox in Hostinger

The password never goes into GitHub. To send from or to a different address, change `SMTP_USER` / `MAIL_TO` defaults in `functions/index.js`.

### 3. Deploy key for GitHub
In the Google Cloud console for `fivev-web`, go to **IAM & Admin → Service accounts → Create service account**, name it `github-deploy`, and grant:
- Editor
- Cloud Functions Admin
- Cloud Run Admin
- Secret Manager Admin
- Service Account User

Then open the account → **Keys → Add key → JSON**. In GitHub, go to **Settings → Secrets and variables → Actions → New repository secret**, name it `FIREBASE_SERVICE_ACCOUNT`, and paste the whole JSON file. Delete the downloaded file afterwards.

### 4. First deploy
GitHub → **Actions → Deploy to Firebase → Run workflow**. When it finishes, the site is live at `https://fivev-web.web.app`.

## Going live on fivev.io (email-safe)
1. Firebase console → **Hosting → Add custom domain** → `fivev.io`, then `www.fivev.io`.
2. Firebase shows **A** and **TXT** records. Add them in **hPanel → Domains → fivev.io → DNS / Nameservers**, replacing only the old A record for `@` and the old `www` record. **Do not touch MX, SPF, DKIM or DMARC records**, so email keeps working.
3. Add `fivev.ai` the same way and choose **Redirect to fivev.io**. Its nameservers must be Hostinger's for hPanel DNS to apply.
4. SSL is issued automatically, usually within an hour (up to 24 hours).

## Editing
- **Homepage:** edit `public/index.html`, commit, push. Live in about two minutes.
- **Articles:** edit or add an entry in `content/insights.json` (Markdown in `content`), then `pip install markdown && python3 scripts/build.py`, commit, push.

## Redirects kept from the old site
`/civicreport/sms` (and `/terms`, `/privacy` under it) → Civic Report's Firebase pages · `/contact` → `/#contact` · `/privacy-policy` → `/privacy` · old `/insights/<slug>` URLs are unchanged.
