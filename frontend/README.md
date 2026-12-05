# Ledger frontend

A small static frontend for the Expense Tracker API. It supports account creation and sign-in, monthly category totals, expense search, add/edit/delete, and a current-month filter.

## Deploy

The repository root contains `vercel.json`. Import the GitHub repository into Vercel with the project root set to `.` and the Framework Preset set to **Other**. The config publishes this folder and proxies `/api/*` to the live API, so the browser uses the frontend's own origin and does not need a separate CORS change.

After deployment, open the Vercel URL, create an account, and add an expense. The API service may take a little time to wake after inactivity on its free plan.

## Local preview

Because the API proxy is configured at Vercel, preview the frontend through a Vercel deployment to use sign-in and expense features. Opening `index.html` directly will display the interface but API requests will not be proxied.
