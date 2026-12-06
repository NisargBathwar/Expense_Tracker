# Expense Tracker API

A REST API for tracking personal expenses. Each user has their own account and can only see and change their own expenses. It includes monthly totals and a per-category breakdown.

**Live demo:** [https://expense-tracker-api-ar2s.onrender.com](https://expense-tracker-api-ar2s.onrender.com)
*(Hosted on a free plan, so the first load can take up to a minute.)*

## Features

- User registration and login
- Passwords hashed with Argon2
- JWT access tokens with an expiry (OAuth2 password flow)
- Create, read, update and delete expenses, each with a title, amount, category, description and date
- Per-user access: users can only view, edit or delete their own expenses
- Monthly total spending, with the amount per category
- Simple web UI for trying the API

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- PyJWT (JSON Web Tokens)
- pwdlib with Argon2 (password hashing)
- Simple HTML/JS frontend
- Deployed on Render

## Setup

1. Clone the repository and open the folder.
2. Create and activate a virtual environment:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the packages:
   ```
   pip install fastapi uvicorn sqlalchemy psycopg2-binary python-dotenv pyjwt "pwdlib[argon2]" python-multipart
   ```
4. Create a PostgreSQL database.
5. Create a `.env` file in the project folder:
   ```
   DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/DATABASE_NAME
   SECRET_KEY=your-long-random-secret
   ```
   Never commit this file.
6. Run the server:
   ```
   uvicorn main:app --reload
   ```
7. Open `http://127.0.0.1:8000/docs` to try the API.

## Authentication

1. Create an account with the registration endpoint.
2. Log in with `POST /login` using your email as the username and your password. It returns an `access_token`.
3. In `/docs`, click **Authorize** and log in there, or send the token as `Authorization: Bearer <token>`.

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `[register path]` | No | Create a new user |
| POST | `/login` | No | Log in and get a token |
| GET | `/expenses` | Yes | List your expenses |
| GET | `/expenses/{id}` | Yes | Get one of your expenses |
| POST | `/expenses` | Yes | Create an expense |
| PUT | `/expenses/{id}` | Yes | Update one of your expenses |
| DELETE | `/expenses/{id}` | Yes | Delete one of your expenses |
| GET | `[summary path]` | Yes | Monthly total and per-category totals |

## Deployment

Deployed on Render. Environment variables (`DATABASE_URL`, `SECRET_KEY`) are set in Render's settings, and the `.env` file is never committed.

## What I Learned

- Token-based authentication, from login to verifying a token on each request
- Why passwords are hashed and why tokens expire
- Tying data to a user so people can't access each other's expenses
- Aggregating data in SQL with `SUM` and `GROUP BY`
- Deploying a FastAPI and PostgreSQL app and managing secrets through environment variables
