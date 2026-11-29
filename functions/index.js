// FiveV contact form: receives the website form and emails it through the
// existing Hostinger mailbox. The mailbox password lives in Google Secret
// Manager as SMTP_PASS and is never stored in this repository.
const { onRequest } = require("firebase-functions/v2/https");
const { defineSecret } = require("firebase-functions/params");
const logger = require("firebase-functions/logger");
const nodemailer = require("nodemailer");

const SMTP_PASS = defineSecret("SMTP_PASS");
// Mailbox that logs in and sends (support@ is an alias of this mailbox),
// and the address form messages are delivered to.
const SMTP_USER = "prashant@fivev.io";
const MAIL_TO = "support@fivev.io";

const ALLOWED_ORIGINS = new Set([
  "https://fivev.io",
  "https://www.fivev.io",
  "https://fivev-web.web.app",
  "https://fivev-web.firebaseapp.com",
]);
const PRACTICES = new Set([
  "AI Portfolio Workshop", "AI Priorities Sprint", "AI Strategy", "AI Strategy Advisory", "AI Enablement", "AI Implementation Planning", "AI Partner and Platform Selection", "AI Delivery Assurance",
  "AI Governance", "Fractional Chief AI Officer", "AI for the Board", "Not sure yet", "AI scorecard",
]);
const FREE_MAIL = new Set(["gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.uk", "yahoo.co.in", "ymail.com", "rocketmail.com", "hotmail.com", "hotmail.co.uk", "outlook.com", "live.com", "msn.com", "icloud.com", "me.com", "mac.com", "aol.com", "proton.me", "protonmail.com", "pm.me", "gmx.com", "gmx.net", "gmx.de", "mail.com", "yandex.com", "yandex.ru", "zoho.com", "zohomail.com", "rediffmail.com", "qq.com", "163.com", "126.com", "tutanota.com", "tuta.io", "hey.com", "fastmail.com", "inbox.com", "web.de", "libero.it", "free.fr", "orange.fr", "btinternet.com", "comcast.net", "verizon.net", "att.net", "sbcglobal.net", "cox.net", "mailinator.com", "guerrillamail.com", "10minutemail.com", "temp-mail.org", "yopmail.com"]);
const isWorkEmail = (e) => !FREE_MAIL.has(e.split("@").pop().toLowerCase());
const EMAIL_RE = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/;

// Small in-memory throttle per instance: at most 5 submissions per IP per 10 minutes.
const hits = new Map();
function throttled(ip) {
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((t) => now - t < 10 * 60 * 1000);
  recent.push(now);
  hits.set(ip, recent);
  return recent.length > 5;
}

const clean = (v, max) => String(v ?? "").replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").trim().slice(0, max);
const oneLine = (v, max) => clean(v, max).replace(/[\r\n]+/g, " ");

exports.contact = onRequest(
  { region: "us-central1", secrets: [SMTP_PASS], maxInstances: 2, memory: "256MiB", timeoutSeconds: 30 },
  async (req, res) => {
    const origin = req.get("origin") || "";
    if (origin && !ALLOWED_ORIGINS.has(origin)) return res.status(403).json({ ok: false, error: "Forbidden" });
    if (req.method !== "POST") return res.status(405).json({ ok: false, error: "Method not allowed" });

    const b = req.body || {};
    // Honeypot: real people never fill the hidden "website" field.
    if (clean(b.website, 200)) return res.status(200).json({ ok: true });

    const ip = (req.get("x-forwarded-for") || req.ip || "").split(",")[0].trim();
    if (throttled(ip)) return res.status(429).json({ ok: false, error: "Too many requests. Please email support@fivev.io." });

    const name = oneLine(b.name, 120);
    const email = oneLine(b.email, 200);
    const company = oneLine(b.company, 160);
    const practice = PRACTICES.has(b.practice) ? b.practice : "Not sure yet";
    const message = clean(b.message, 5000) || "(No priority given.)";
    if (!name || !company || !EMAIL_RE.test(email)) {
      return res.status(400).json({ ok: false, error: "Please fill in your name, a valid work email and your company." });
    }
    if (!isWorkEmail(email)) return res.status(400).json({ ok: false, error: "Please use your work email address. Personal addresses such as Gmail, Yahoo or Outlook.com are not accepted." });

    const transport = nodemailer.createTransport({
      host: "smtp.hostinger.com",
      port: 465,
      secure: true,
      auth: { user: SMTP_USER, pass: SMTP_PASS.value().trim() },
    });

    try {
      await transport.sendMail({
        from: `"FiveV website" <${SMTP_USER}>`,
        to: MAIL_TO,
        replyTo: `"${name.replace(/"/g, "")}" <${email}>`,
        subject: `Briefing request: ${company} (${practice})`,
        text: [
          `Name: ${name}`,
          `Email: ${email}`,
          `Company: ${company}`,
          `Interested in: ${practice}`,
          "",
          message,
          "",
          `Sent from fivev.io on ${new Date().toISOString()}`,
        ].join("\n"),
      });
      return res.status(200).json({ ok: true });
    } catch (err) {
      logger.error(`Contact email failed: code=${err.code} smtp=${err.responseCode} command=${err.command} reason=${String(err.response || err.message).slice(0, 300)}`);
      return res.status(502).json({ ok: false, error: "We couldn't send your request. Please email support@fivev.io." });
    }
  }
);
