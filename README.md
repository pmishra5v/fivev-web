# fivev.io

The FiveV website: operator-led AI strategy, enablement and governance.
Static pages on **Firebase Hosting**, a contact-form **Cloud Function** that emails through the existing Hostinger mailbox, and automatic deploys from GitHub Actions.

```
src/partials/*.html    homepage sections and shared visuals (hero, problems, services path,
                       results, scorecard, faq, contact, funnel, weeks, ladder)
content/insights.json  article text in Markdown
scripts/build.py       builds every page: home, /services + 7 service pages, /track-record,
                       /scorecard, /contact, /insights, /privacy, 404, sitemap, robots.txt, llms.txt
public/assets/         site.css, site.js (menu, contact form), map.js, scorecard.js
public/brand/          logos
functions/index.js     contact and scorecard forms → email via smtp.hostinger.com
firebase.json          hosting config, redirects from old URLs, /api/contact route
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

The password never goes into GitHub. To send from or to a different address, change `SMTP_USER` / `MAIL_TO` at the top of `functions/index.js`.

### 3. Keyless deploy access for GitHub
Service account keys are blocked by the organisation policy, so GitHub signs in with Workload Identity Federation instead.

1. Google Cloud console (project `fivev-web`) → **IAM & Admin → Service accounts → Create service account** named `github-deploy`, with roles: Editor, Cloud Functions Admin, Cloud Run Admin, Secret Manager Admin, Service Account User. Do not create a key.
2. Open **Cloud Shell** (the `>_` icon at the top right) and run:

```bash
PROJECT_ID=fivev-web
REPO=pmishra5v/fivev-web
gcloud config set project $PROJECT_ID
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
gcloud services enable iamcredentials.googleapis.com sts.googleapis.com
gcloud iam workload-identity-pools create github --location=global --display-name="GitHub Actions"
gcloud iam workload-identity-pools providers create-oidc fivev-web --location=global \
  --workload-identity-pool=github --display-name="fivev-web repo" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition="assertion.repository=='$REPO'"
gcloud iam service-accounts add-iam-policy-binding github-deploy@$PROJECT_ID.iam.gserviceaccount.com \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/github/attribute.repository/$REPO"
echo "projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/github/providers/fivev-web"
```

3. Copy the last line it prints. In GitHub → **Settings → Secrets and variables → Actions → Variables → New repository variable**, name it `GCP_WIF_PROVIDER` and paste the value.

Only this repository can use the access: the provider refuses tokens from any other repo.

### 4. First deploy
GitHub → **Actions → Deploy to Firebase → Run workflow**. When it finishes, the site is live at `https://fivev-web.web.app`.

## Going live on fivev.io (email-safe)
1. Firebase console → **Hosting → Add custom domain** → `fivev.io`, then `www.fivev.io`.
2. Firebase shows **A** and **TXT** records. Add them in **hPanel → Domains → fivev.io → DNS / Nameservers**, replacing only the old A record for `@` and the old `www` record. **Do not touch MX, SPF, DKIM or DMARC records**, so email keeps working.
3. Add `fivev.ai` the same way and choose **Redirect to fivev.io**. Its nameservers must be Hostinger's for hPanel DNS to apply.
4. SSL is issued automatically, usually within an hour (up to 24 hours).

## Editing
Change the source, then rebuild and push:
```
pip install markdown
python3 scripts/build.py
git add -A && git commit -m "..." && git push
```
- **Service pages, track record, scorecard and contact copy:** `scripts/build.py` (the SERVICES list near the top).
- **Homepage sections:** `src/partials/*.html`.
- **Articles:** `content/insights.json`.
- **Styles and scripts:** `public/assets/`.

## SEO and AI search
Every page has its own title, description, canonical URL and Open Graph tags, plus JSON-LD (ProfessionalService on every page; Service, BreadcrumbList, FAQPage, Article, WebApplication where relevant). `sitemap.xml` is regenerated with each build. `robots.txt` explicitly allows search engines and AI assistants (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended and others). `llms.txt` gives AI assistants a plain-text summary of FiveV, its services and articles.

## Redirects kept from the old site
`/civicreport/sms` (and `/terms`, `/privacy` under it) → Civic Report's Firebase pages · `/contact` → `/#contact` · `/privacy-policy` → `/privacy` · old `/insights/<slug>` URLs are unchanged.
