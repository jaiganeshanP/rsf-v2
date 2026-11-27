# RoleSkillMap API

FastAPI service and database migrations. This folder is the backend deploy root.

## Production deployment

- Build the container with this folder as its context: `docker build -t roleskillmap-api .`
- Set `DATABASE_URL` to a managed PostgreSQL database and `JWT_SECRET_KEY` to a unique, randomly generated secret. Never use the development value from `.env.example` in production.
- Set `CORS_ORIGINS` to the exact frontend origins, comma separated.
- Run `alembic upgrade head` as the platform's release/pre-deploy command, then start the container. The image starts Uvicorn with two workers.
- Use `/health` for the platform health check. It checks the database connection.
- The seed workbook is included at `data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx`; `WORKBOOK_PATH` can override it.

Provide any AI, SMTP, Redis, and encryption credentials through the hosting platform's secret/environment settings when those features are enabled. Do not commit `.env` files or credentials.

## Local development

Run `pip install -r requirements.txt`, set local environment variables, then run `uvicorn app.main:app --reload`. From the repository root, `docker compose up --build` starts the local development stack.
