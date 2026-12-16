# notapetbottle.com

Site files for notapetbottle.com (WordPress on Hostinger).

- `.github/workflows/napb-snapshot.yml`: read-only download of the site files for a malware scan. It never writes to the server. Run it from Actions → "notapetbottle.com read-only snapshot", or push a change to `.napb-snapshot-trigger`.
- Secrets: `NAPB_FTP_USERNAME`, `NAPB_FTP_PASSWORD` (FTPS account rooted at public_html), optional `NAPB_FTP_SERVER`.
