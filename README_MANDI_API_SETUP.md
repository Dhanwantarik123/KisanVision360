# KisanVision360+ Mandi Market API setup

## What was corrected
- Corrected the Data.gov.in state filter to `filters[state.keyword]`.
- Added `/api/market/health` to show whether the configured government API is reachable.
- The market prices API now returns a clear connection/configuration error instead of silently presenting an empty table when the API is unavailable.
- No sample or fabricated mandi prices are inserted.

## Required setup
1. Open the `z2` folder.
2. Copy `.env.example` to `.env`.
3. Obtain an API key from your data.gov.in account.
4. Open the exact Mandi dataset on data.gov.in and check its **API Details** section. The official page for the legacy resource currently reports that its API does not exist. If the API has not been enabled, use **Request API** and wait for approval, or use the active resource ID supplied by the portal.
5. Put the key in `.env` as `DATA_GOV_API_KEY=YOUR_KEY`.
6. Put the active API resource URL in `DATA_GOV_RESOURCE_URL=...`.
7. Restart Flask and log in. Open `/api/market/health` to check the connection, then open `/market`.

## Important
- Never commit or share `.env`; it contains your private API key.
- Data.gov.in may not publish a record for every commodity/market every day. An empty result for a filter is different from an API connection failure.
- The API response is fetched server-side by Flask; the browser does not need direct access to the API key.
