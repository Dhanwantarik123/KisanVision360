# KisanVision360+ Advanced Upgrade

This archive is an upgrade of the supplied `z2.zip` project. Existing Flask routes, templates, AI model files, uploads and database code have been retained.

## Added in this upgrade

- Agricultural equipment catalogue expanded from 10 to 28 entries.
- Equipment favourites saved in the browser's local storage, with a Favourites filter.
- Finance CSV ledger export at `/finance/export.csv`.
- Finance page includes a browser print action; choose **Save as PDF** in the print dialog to create a PDF report.
- Optional Firebase Cloud Messaging (FCM) web push registration and server-side delivery scaffolding.
- Firebase service worker served from `/firebase-messaging-sw.js`.
- `.env.example` and setup documentation.

## Important integration notes

1. The original project uses PostgreSQL-compatible SQL and expects its existing database configuration. No live database credentials are included.
2. Firebase keys and a Firebase Admin service-account JSON are project-owner credentials. They are intentionally not bundled. Configure them as described in `docs/FCM_SETUP.md`.
3. Android native FCM still requires your Firebase Android app registration, the correct package/application ID, `google-services.json`, and Capacitor native plugin installation. See `docs/ANDROID_FCM_SETUP.md`. The archive does not fabricate these credentials.
4. Equipment catalogue prices are indicative examples, not live dealer quotes. Verify local pricing, availability, rental terms and subsidy eligibility before purchase.
5. Equipment photographs currently use the original project's Unsplash-hosted image references and a selection of farm imagery URLs. Internet access is required to load these remote photographs.
6. PDF export uses the browser's Print > Save as PDF workflow; it does not claim to generate a server-side PDF file.

## Windows / VS Code setup

1. Extract this ZIP to a short folder path, for example `D:\\KisanVision360`.
2. Open the folder in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\\venv\\Scripts\\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and enter your own `SECRET_KEY`, `DATABASE_URL`, weather and Firebase values as required.
6. Confirm your PostgreSQL database is reachable and has the required tables.
7. Run:
   ```powershell
   python app.py
   ```
8. Open the local URL printed by Flask. Sign in with a valid existing farmer account to test farmer-only modules.

## Verification performed for this archive

- ZIP source archive integrity was checked before editing.
- All Python files in the original archive compiled successfully before changes.
- Post-upgrade Python syntax compilation and targeted static checks are recorded in `TESTING_REPORT.md`.
- No claim is made that external APIs, PostgreSQL credentials, Firebase delivery, Android build, or production deployment were tested; those require the project owner's credentials and runtime environment.
