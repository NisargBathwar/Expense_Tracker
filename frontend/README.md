# Ledger frontend

A small static frontend for the Expense Tracker API. It supports account creation and sign-in, monthly category totals, expense search, add/edit/delete, and a current-month filter.

## Deploy

The Render service serves the frontend at `/` and the API at `/api`. The root `render.yaml` starts `web_app.py`, which mounts the existing API and serves this folder from the same origin. Push changes to `main` to trigger a Render deploy.

After deployment, open the existing Render service URL, create an account, and add an expense. The API service may take a little time to wake after inactivity on its free plan.

## Local preview

Opening `index.html` directly will display the interface, but API requests need the app served from the Render service so `/api` resolves to the mounted backend.
