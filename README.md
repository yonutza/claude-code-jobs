# claude-code-jobs

Daily job scanner for Customer Success and Account Executive/Manager roles in Israel.
Runs via GitHub Actions: searches job sites via the Tavily Search API and reads
the official job boards of the companies in `config.json` (Greenhouse/Lever/Ashby);
an OpenAI model extracts and scores, job_scraper.py filters/deduplicates.

- `seen_jobs.json` - IDs of jobs already reported (used for deduplication).
- `latest_results.json` - results from the most recent scan.
- `config.json` - search terms, filters, and the German-language preference.
- Shortlisted jobs get a final liveness check; postings no longer accepting
  applications are dropped before the report is written.
- Keeps the last 14 days of reports below, so a missed day is still visible.

# דוח משרות יומי - 17/12/2026

## Customer Success (3 משרות)

1. **AppHarbr by GeoEdge** – [Customer Success Manager – AppHarbr](https://jobs.secrettelaviv.com/job/customer-success-manager-appharbr)
   _Secret Tel Aviv_

2. **Cardo** – [Customer Experience Manager](https://jobs.secrettelaviv.com/job/customer-experience-manager-13-3)
   _Secret Tel Aviv_

3. **Corsa** – [Founding Customer Success Manager](https://www.linkedin.com/jobs/view/founding-customer-success-manager-at-corsa-4494691608)
   _תל אביב יפו | LinkedIn_

## Account Executive / Account Manager / Pre-Sales (2 משרות)

1. **חברה לא ידועה** – [AWS Account Manager](https://jobs.secrettelaviv.com/job/aws-account-manager-3)
   _Secret Tel Aviv_

2. **חברה לא ידועה** – [Strategic Account Executive - Public Sector](https://jobify360.co.il/jobs/4495539366-in)
   _Jobify_

---
סה"כ: 5 משרות חדשות

_נבדקו 69 משרות חדשות. נפסלו: 1 כפילות, 18 בכירות, 9 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 22 מחוץ לישראל, 1 מיקום, 13 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 16/12/2026

## Customer Success (5 משרות)

1. **Age of Learning, Inc.** – [Customer Success Manager](https://job-boards.greenhouse.io/ageoflearninginc/jobs/4524264009)
   _Greenhouse_

2. **חברה לא ידועה** – [Customer Success Manager](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8942059)
   _AllJobs_

3. **חברה לא ידועה** – [איש Customer Success](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8941190)
   _AllJobs_

4. **חברה לא ידועה** – [Customer Experience Engineer](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8944230)
   _AllJobs_

5. **חברה לא ידועה** – [Junior Customer Success Manager](https://jobs.secrettelaviv.com/job/junior-customer-success-manager-20)
   _Secret Tel Aviv_

## Account Executive / Account Manager / Pre-Sales (4 משרות)

1. **חברה לא ידועה** – [Technical Account Manager Architect - EMEA (Israel)](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8922296)
   _Israel | AllJobs_

2. **חברה לא ידועה** – [global channel partner manager בתל אביב יפו](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8917105)
   _תל אביב יפו | AllJobs_

3. **טלרון מקבוצת לובינסקי** – [מנהל /ת תיקי לקוחות אסטרטגיים ארצי /ת](https://jobify360.co.il/jobs/8875833-aj)
   _Jobify_

4. **D2L** – [Strategic Account Manager](https://boards.greenhouse.io/d2l/jobs/8474900)
   _Greenhouse_

---
סה"כ: 9 משרות חדשות

_נבדקו 85 משרות חדשות. נפסלו: 14 בכירות, 6 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 24 מחוץ לישראל, 31 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 15/12/2026

## Customer Success (2 משרות)

1. 🇩🇪 **Klavi** – [Customer Success Manager, At Scale (German speaking)](https://www.linkedin.com/jobs/klavi-jobs-worldwide?f_C=72690043)
   _Gedera, Israel | LinkedIn_

2. **חברה לא ידועה** – [Customer Success Manager](https://jobify360.co.il/jobs/4495010400-in)
   _Jobify_

## Account Executive / Account Manager / Pre-Sales (3 משרות)

1. **חברה לא ידועה** – [מנהל /ת תיקי לקוחות לחברת אנרגיה מובילה במשק- שילוב היברידי](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8908197)
   _Petah Tikva | AllJobs_

2. **Wiz (a Google Company)** – [Account Executive-B2B Account / Regional Sales Manager - East / Business Development](https://www.linkedin.com/jobs/wiz-%28a-google-company%29-jobs-israel-oh)
   _Israel | LinkedIn_

3. **Splunk** – [Splunk Solutions Engineer - Israel](https://jobify360.co.il/jobs/4495286396-in)
   _Israel | Jobify_

---
סה"כ: 5 משרות חדשות | 1 עם יתרון גרמנית 🇩🇪

_נבדקו 85 משרות חדשות. נפסלו: 1 כפילות, 17 בכירות, 11 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 26 מחוץ לישראל, 1 מיקום, 24 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 14/12/2026

## Customer Success (0 משרות)

## Account Executive / Account Manager / Pre-Sales (5 משרות)

1. **Riskified** – [Account Manager](https://www.linkedin.com/jobs/view/account-manager-at-riskified-4496909854?refId=f7MgeL8l6HPeOTIGCKWrVg%3D%3D&trackingId=Xslv4EgyDOCssJawPZGKGg%3D%3D)
   _Israel | LinkedIn_

2. **PointFive** – [Enterprise Customer Account Manager](https://www.linkedin.com/jobs/view/enterprise-customer-account-manager-at-pointfive-4500604000)
   _Tel Aviv | LinkedIn_

3. **קבוצת אוטו שי** – [מנהל/ת תיקי לקוחות ליסינג תפעולי](https://jobify360.co.il/jobs/35351289-dr)
   _Jobify_

4. **חברה לא ידועה** – [מנהל/ת תיקי לקוחות דובר/ת רוסית](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8901661)
   _נתניה | AllJobs_

5. **REDLattice, Inc.** – [Technical Account Manager](https://www.linkedin.com/jobs/view/technical-account-manager-at-redlattice-inc-4500162005)
   _Tel Aviv | LinkedIn_

---
סה"כ: 5 משרות חדשות

_נבדקו 87 משרות חדשות. נפסלו: 24 בכירות, 7 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 18 מחוץ לישראל, 2 מיקום, 31 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 13/12/2026

## Customer Success (3 משרות)

1. **PalWallet** – [Customer Success Manager – Fintech & Payments](https://jobify360.co.il/jobs/4493412888-in)
   _Ramat Gan, Israel | Jobify_

2. **Justplay** – [Customer Success Manager Enterprise](https://www.linkedin.com/jobs/justplay-jobs-worldwide?f_C=69769203)
   _Tel Aviv-Yafo, Tel Aviv District, Israel | LinkedIn_

3. **Snipki** – [Customer Success Specialist](https://www.linkedin.com/jobs/snipki-die-ki-enablement-company-jobs-worldwide)
   _Tel Aviv District, Israel | LinkedIn_

## Account Executive / Account Manager / Pre-Sales (1 משרות)

1. **חברה לא ידועה** – [Account Manager, Spanish Desk](https://jobify360.co.il/jobs/4493843450-in)
   _Jobify_

---
סה"כ: 4 משרות חדשות

_נבדקו 67 משרות חדשות. נפסלו: 17 בכירות, 9 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 14 מחוץ לישראל, 2 מיקום, 21 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 12/12/2026

## Customer Success (0 משרות)

## Account Executive / Account Manager / Pre-Sales (0 משרות)

---
סה"כ: 0 משרות חדשות

_נבדקו 74 משרות חדשות. נפסלו: 22 בכירות, 6 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 22 מחוץ לישראל, 24 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 11/12/2026

## Customer Success (1 משרות)

1. **DoiT International (PerfectScale)** – [Customer Success Manager, PerfectScale](https://job-boards.greenhouse.io/doitintl/jobs/8220749003)
   _Remote (open to candidates in Israel, UK, Netherlands, Estonia, Sweden, Spain) | Greenhouse_

## Account Executive / Account Manager / Pre-Sales (0 משרות)

---
סה"כ: 1 משרות חדשות

_נבדקו 61 משרות חדשות. נפסלו: 20 בכירות, 1 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 22 מחוץ לישראל, 1 מיקום, 16 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 10/12/2026

## Customer Success (0 משרות)

## Account Executive / Account Manager / Pre-Sales (1 משרות)

1. **DoiT International / Attribute** – [Account Executive, Strategic Deals - Attribute™, EMEA (Israel office)](https://job-boards.greenhouse.io/doitintl/jobs/8178437003)
   _Tel Aviv, Israel (also remote EU options) | Greenhouse_

---
סה"כ: 1 משרות חדשות

_נבדקו 58 משרות חדשות. נפסלו: 14 בכירות, 6 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 16 מחוץ לישראל, 3 מיקום, 17 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 09/12/2026

## Customer Success (3 משרות)

1. **חברה לא ידועה** – [Onboarding Manager- Mid Market & Enterprise team](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8934604)
   _AllJobs_

2. **SQ מקבוצת מטריקס** – [מנהל/ת תיקי לקוחות Customer Success](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8934840)
   _AllJobs_

3. **חברה לא ידועה** – [Customer Success manager (Hybrid)](https://jobs.secrettelaviv.com/job/customer-success-manager-544)
   _Israel | Secret Tel Aviv_

## Account Executive / Account Manager / Pre-Sales (2 משרות)

1. **AppHarbr / GeoEdge (מאחוריה)** – [Presales Engineer](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8931492)
   _תל אביב יפו | AllJobs_

2. **AllJobs** – [מנהל/ת תיקי לקוחות אסטרטגיים ב-ALLJOBS](https://jobify360.co.il/jobs/8876471-aj)
   _Jobify_

---
סה"כ: 5 משרות חדשות

_נבדקו 60 משרות חדשות. נפסלו: 1 כפילות, 17 בכירות, 1 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 19 מחוץ לישראל, 1 מיקום, 16 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 08/12/2026

## Customer Success (1 משרות)

1. **Eon** – [Technical Customer Success](https://jobs.secrettelaviv.com/job/technical-customer-success-6)
   _Secret Tel Aviv_

## Account Executive / Account Manager / Pre-Sales (0 משרות)

---
סה"כ: 1 משרות חדשות

_נבדקו 63 משרות חדשות. נפסלו: 3 כפילות, 17 בכירות, 2 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 23 מחוץ לישראל, 1 מיקום, 16 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 08/12/2026

## Customer Success (1 משרות)

1. **חברה לא ידועה** – [Customer Success Manager – LATAM (Spanish Speaker)](https://jobs.secrettelaviv.com/job/customer-success-manager-latam-spanish-speaker)
   _Secret Tel Aviv_

## Account Executive / Account Manager / Pre-Sales (0 משרות)

---
סה"כ: 1 משרות חדשות

_נבדקו 50 משרות חדשות. נפסלו: 1 כפילות, 11 בכירות, 5 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 20 מחוץ לישראל, 5 מיקום, 7 תפקיד לא רלוונטי._
_[לרשימת המשרות שנפסלו, עם קישורים](rejected_jobs.md)_

# דוח משרות יומי - 08/12/2026

## Customer Success (1 משרות)

1. **Mize** – [Customer Success Manager](https://jobs.secrettelaviv.com/job/customer-success-manager-655)
   _Secret Tel Aviv_

## Account Executive / Account Manager / Pre-Sales (2 משרות)

1. **AppHarbr** – [Presales Solution Engineer](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8933068)
   _ישראל | AllJobs_

2. **חברה לא ידועה** – [Account Executive](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8931929)
   _תל אביב - יפו | AllJobs_

---
סה"כ: 3 משרות חדשות

_נבדקו 55 משרות חדשות. נפסלו: 1 כפילות, 20 בכירות, 2 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 15 מחוץ לישראל, 14 תפקיד לא רלוונטי._

# דוח משרות יומי - 07/12/2026

## Customer Success (1 משרות)

1. **חברה לא ידועה** – [Customer Success Team Leader](https://jobify360.co.il/jobs/21_7350-emp)
   _Jobify_

## Account Executive / Account Manager / Pre-Sales (5 משרות)

1. **GenScript Biotech** – [Sales Account Manager, Israel](https://jobify360.co.il/jobs/4468486816-in)
   _Israel | Jobify_

2. **Cymulate** – [Technical Account Manager](https://job-boards.eu.greenhouse.io/cymulate/jobs/4953985101)
   _Israel | Greenhouse_

3. **חברה לא ידועה** – [Customer Solutions Engineer](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8931923)
   _AllJobs_

4. **חברה לא ידועה** – [מנהל/ת תיקי לקוחות B2B (מדפסות / ערוצי הפצה)](https://www.alljobs.co.il/Search/UploadSingle.aspx?JobID=8906446)
   _יבנה / תל אביב-יפו / פתח תקווה / הוד השרון / הרצליה / רעננה | AllJobs_

5. **חברה לא ידועה** – [Strategic Partner Manager, Sellside (Hebrew, English)](https://jobify360.co.il/jobs/4491180752-in)
   _Jobify_

---
סה"כ: 6 משרות חדשות

_נבדקו 61 משרות חדשות. נפסלו: 2 כפילות, 18 בכירות, 4 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 12 מחוץ לישראל, 18 תפקיד לא רלוונטי._

# דוח משרות יומי - 06/12/2026

## Customer Success (4 משרות)

1. **DoiT International** – [Customer Success Manager, PerfectScale](https://job-boards.greenhouse.io/doitintl/jobs/8220690003)
   _Remote (open to Israel) | Greenhouse_

2. **Similarweb** – [Customer Success Manager - Enterprise](https://job-boards.greenhouse.io/similarweb/jobs/8437719)
   _Tel Aviv | Greenhouse_

3. **Similarweb** – [Customer Success Manager- SMB ](https://job-boards.greenhouse.io/similarweb/jobs/8377855)
   _Tel aviv, Israel | Greenhouse_

4. **Cloudinary** – [Customer Success Manager, Enterprise Accounts](https://jobs.lever.co/cloudinary/a24bff9c-0b9e-4084-9be9-fc9de916b9b3)
   _Israel | Lever_

## Account Executive / Account Manager / Pre-Sales (10 משרות)

1. **Riskified** – [Account Executive - Emerging Products](https://www.riskified.com/careers/job-description/?gh_jid=8961954002)
   _Tel Aviv | Greenhouse_

2. **AppsFlyer** – [Account Executive- Russian Speaker](https://careers.appsflyer.com/jobs/position/8926348002?gh_jid=8926348002)
   _Herzliya | Greenhouse_

3. **Wiz, Inc.** – [Enterprise Account Executive](https://www.wiz.io/careers/job/4663668006/:title?gh_jid=4663668006)
   _Tel Aviv | Greenhouse_

4. **Similarweb** – [Enterprise Account Manager](https://job-boards.greenhouse.io/similarweb/jobs/8312125)
   _Tel Aviv | Greenhouse_

5. **Datadog** – [Commercial Account Executive - Israel](https://careers.datadoghq.com/detail/8245889/?gh_jid=8245889)
   _Tel Aviv, Israel | Greenhouse_

6. **Datadog** – [Strategic Account Executive - Israel](https://careers.datadoghq.com/detail/7297575/?gh_jid=7297575)
   _Israel, Remote | Greenhouse_

7. **MongoDB** – [Commercial Growth Account Executive - Acquisition](https://www.mongodb.com/careers/job/?gh_jid=8143761)
   _Tel Aviv | Greenhouse_

8. **MongoDB** – [Enterprise Account Executive (Cyber)](https://www.mongodb.com/careers/job/?gh_jid=7628750)
   _Tel Aviv | Greenhouse_

9. **MongoDB** – [Enterprise Account Executive, Growth](https://www.mongodb.com/careers/job/?gh_jid=7996805)
   _Israel | Greenhouse_

10. **MongoDB** – [Enterprise Account Executive, Growth (Digital Native)](https://www.mongodb.com/careers/job/?gh_jid=6640101)
   _Tel Aviv | Greenhouse_

---
סה"כ: 14 משרות חדשות

_נבדקו 74 משרות חדשות. נפסלו: 1 כפילות, 15 בכירות, 5 דרישת רקע (משפטי/הנדסה/חשבונאות/תכנות), 20 מחוץ לישראל, 1 מיקום, 16 תפקיד לא רלוונטי._
_עוד 1 משרות מתאימות יופיעו בימים הבאים._
