# GovtJob Radar

A GitHub Pages recruitment dashboard with a six-hourly GitHub Actions scanner that discovers candidate recruitment links on configured official Indian government organisation websites.

## Important accuracy note

This project is an **official-link discovery and tracking tool**, not an authoritative eligibility engine. Government recruitment notices are often PDFs, scanned documents, or dynamic pages. The scanner intentionally does not invent vacancy counts, SC vacancy numbers, salary, age relaxation, dates, accepted branches, or selection stages. Those fields display as “verify in official notice” until checked. A discovered link is not proof that an application is open or that the user is eligible.

The dashboard profile is configured as SC, B.Tech CSE, age range 26–30, permanent/regular preference. The scanner does not mark a job as a confirmed profile match based on title alone. Confirm the exact branch wording, category roster, age cut-off date, relaxations, and employment type in the official PDF.

## Features

- Responsive dark recruitment dashboard with search, filters, sorting, stats, and light theme.
- All-India official source list in `config/sources.json`.
- GitHub Actions scheduled scan: `0 */6 * * *` (UTC).
- Manual scan through **Actions → GovtJob Radar - six-hour scan → Run workflow**.
- Stable URL-derived IDs and a duplicate registry (`data/seen.json`).
- Direct official source/notice links.
- Dashboard-only notification feed (no email or Telegram delivery in this configuration).
- No API keys or paid services required.

## 1. Create the GitHub repository

1. Create a new public repository named `govtjob-radar` (or another name).
2. Extract this ZIP on your Mac.
3. In Terminal, enter the extracted project folder:
   ```bash
   cd ~/Downloads/GovtJob-Radar
   ```
4. Initialise and push:
   ```bash
   git init
   git add .
   git commit -m "Initial GovtJob Radar project"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/govtjob-radar.git
   git push -u origin main
   ```

## 2. Enable GitHub Pages

1. Open repository **Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select branch `main`, folder `/ (root)`, then Save.
4. Your dashboard will be available at:
   `https://YOUR-USERNAME.github.io/govtjob-radar/`

If the repository is named `YOUR-USERNAME.github.io`, the site URL is the root GitHub Pages URL.

## 3. Enable scheduled scanning

1. Open **Settings → Actions → General**.
2. Under Workflow permissions, allow read and write permissions.
3. Ensure Actions are enabled.
4. Open **Actions → GovtJob Radar - six-hour scan → Run workflow** for the first scan.
5. The scheduled workflow then runs every six hours. GitHub may delay scheduled jobs during high load; it is not a guaranteed exact-time service.

The scanner commits updated `data/jobs.json` and `data/seen.json` to `main`. GitHub Pages serves the refreshed JSON file.

## 4. Run locally on macOS

Requires Python 3.10+ and Git.

```bash
cd GovtJob-Radar
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python scripts/scan_recruitment.py
```

Then serve the site locally (in a second Terminal tab, from the project directory):

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000`.

## 5. Add or edit official sources

Edit `config/sources.json` and add entries:

```json
{
  "name": "Organisation name",
  "url": "https://official-domain.gov.in/recruitment",
  "kind": "html"
}
```

Use only official organisation domains. The current scanner reads ordinary HTML anchor text and links; it does not bypass CAPTCHAs, logins, robots restrictions, or access controls. Some organisations use JavaScript-rendered pages or third-party application portals, so they may need a dedicated parser. Check each organisation's terms and robots policy before increasing scan frequency.

## 6. Recruitment fields and verification

| Field | Current handling |
|---|---|
| Organisation / post | Source page and matching link text |
| Total / SC vacancies | Verify in official PDF |
| Qualification / accepted branches | Verify exact degree and branch list |
| Age limit / SC relaxation | Verify cut-off date and applicable rules |
| Salary / pay level / allowances | Verify official pay matrix |
| Opening / closing dates | Verify official notice |
| Exam / interview | Verify selection scheme |
| Permanent / contractual | Verify appointment terms |
| Notification PDF | Candidate official link, where discovered |
| Application link | Official recruitment page; portal may be separate |

For a notice to be a genuine match, manually confirm all mandatory criteria. CSE may be written as Computer Science, Computer Engineering, Computer Science & Engineering, IT, or another accepted discipline; these are not automatically interchangeable.

## 7. Duplicate prevention

The scanner generates a stable SHA-256-derived ID from organisation and URL, writes discovered IDs to `data/seen.json`, and de-duplicates the current feed by ID. This prevents duplicate records for the same URL. It does not currently send push/email/Telegram alerts; the dashboard is the selected notification channel.

## 8. Troubleshooting

- **Workflow does not run:** use Actions → Run workflow, verify Actions are enabled, and check workflow permissions.
- **Pages shows 404:** confirm Settings → Pages points to `main` and `/ (root)`.
- **No notices found:** inspect workflow logs and add the organisation's actual recruitment page to `config/sources.json`.
- **Some fields are blank:** expected when the notice cannot be reliably extracted. Open the official PDF and verify manually.
- **No live update:** wait for the workflow to finish; refresh the dashboard. Browser caching can delay updates briefly.

## Project structure

```text
GovtJob-Radar/
├── .github/workflows/scan.yml
├── assets/app.js
├── assets/style.css
├── config/sources.json
├── data/jobs.json
├── data/seen.json
├── scripts/scan_recruitment.py
├── index.html
├── requirements.txt
└── README.md
```

## Privacy and security

No personal identity data, credentials, API keys, or applicant documents are collected. The profile values are static project configuration. Do not commit passwords, tokens, Aadhaar details, or other sensitive information.

## License

MIT. Recruitment notices and logos remain the property of their respective organisations. This project is independent and is not affiliated with any government department.
