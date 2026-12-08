# News OPS — application handoff

A local learning application for Docker and Kubernetes. Python 3.12, FastAPI, PostgreSQL 16, RSS, Gemini and Brevo. No Dockerfile or Kubernetes manifests are supplied: these are the infrastructure exercises.

## Apply to the existing WSL project

1. Stop the existing Uvicorn process with Ctrl+C in its terminal. Keep PostgreSQL running.
2. From `~/newsops`, optionally back up your current source (`cp -a app app.backup`) and database (`sudo docker exec newsops-db pg_dump -U newsops -d newsops -Fc > newsops-before-update.dump`). Keep the dump private.
3. Extract the ZIP to a separate directory, then copy `app/`, `db/`, and `requirements.txt` into the existing project. Review and merge `.gitignore` if needed. Retain your actual `.env`, `.postgres.env`, `.venv`, Dockerfile and kubernetes directory. The example environment files are templates, not credentials.
4. From the project root, activate the existing venv and install requirements: `source .venv/bin/activate` then `python3 -m pip install -r requirements.txt`.
5. Initialize the current database: `sudo docker exec -i newsops-db psql -U newsops -d newsops -v ON_ERROR_STOP=1 < db/init.sql`. The script is additive and safe to rerun with the schema previously used in this project. It does not migrate incompatible pre-existing tables.
6. Check the connection: `python3 -m app.database`.
7. Start the local web application: `uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`.
8. From a second terminal: `curl -i http://127.0.0.1:8000/healthz` and `curl -i http://127.0.0.1:8000/readyz`. Both should return HTTP 200 when the database is available. Readiness returns 503 if PostgreSQL or required tables are unavailable; liveness remains 200. Neither endpoint calls Gemini or Brevo.
9. Open http://localhost:8000. Test immediate delivery and register your own test email. New subscriptions are inactive by default. To approve, identify your own subscription's actual ID using `SELECT id,email,source,active FROM subscribers;` in psql, then execute `UPDATE subscribers SET active=TRUE WHERE id=YOUR_ID;` after replacing YOUR_ID with the numeric ID. To deactivate, use `active=FALSE` for that same ID. Never activate addresses you do not own or have consent to use.
10. With the virtual environment active, run `python3 -m app.daily_worker` and immediately `echo $?`. The worker uses active subscriptions and does not prompt for input. Run it again the same IST day: completed deliveries should be skipped. Check `SELECT email,source,delivery_date,status FROM delivery_history;` in psql. The first run after upgrading may send another digest if earlier deliveries were not recorded.

## Runtime contract for infrastructure deployment

| Item | Value |
|---|---|
| Python | 3.12 |
| HTTP process | `uvicorn app.main:app --host 0.0.0.0 --port 8000` |
| HTTP container port | 8000/TCP |
| Database | PostgreSQL 16, 5432/TCP |
| Liveness | GET `/healthz` |
| Readiness | GET `/readyz` (checks required DB tables) |
| Batch process | `python3 -m app.daily_worker` |
| Batch exit status | 0 success/no work/already sent; 1 failures or unresolved attempts |
| Database init | `db/init.sql` (run against new DB before readiness succeeds) |
| Daily schedule target | `0 8 * * *`, time zone `Asia/Kolkata` |

Use the same application image for the web Deployment and CronJob, overriding the command for the CronJob. Do not use `--reload` in the deployed container. PostgreSQL is a separate workload with persistent storage. Docker/Kubernetes injected environment variables override local dotenv files. Exclude actual `.env` and `.postgres.env`, virtual environment, caches, dumps and Git metadata from the image/build context. No credentials belong in the Dockerfile or source control. The application and worker need outbound HTTPS to the configured RSS feeds, Gemini and Brevo plus connectivity to PostgreSQL. Use a service DNS name for `POSTGRES_HOST` in Kubernetes, not localhost. A fresh PostgreSQL instance will not inherit existing local data; use backup/restore if you need those records.

## Required environment

- `POSTGRES_HOST`, `POSTGRES_PORT` (default 5432), `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
- `GEMINI_API_KEY`, `GEMINI_MODEL` (retain your existing working model), `BREVO_API_KEY`, `SENDER_EMAIL`

## Scope and limitations

Local lab only: do not publish the website to the internet. Email ownership confirmation, authenticated unsubscribe, rate limiting, and full production security are not implemented. Registration requires manual approval and an operator can deactivate via SQL. Immediate sends are deliberately independent from the scheduled delivery history. Daily history protects against duplicate automated attempts by email/source/IST date; it does not guarantee exactly-once email delivery. A crash or ambiguous provider response leaves a record in `sending` or `needs_review`; do not clear or retry it blindly, check provider activity first. `sent` means accepted by Brevo, not necessarily delivered to the inbox. News summaries are based on RSS metadata, not full articles, and may include older articles. The same article can recur in different daily digests. No monitoring stack, Terraform, CI/CD or external infrastructure is required for this lab. Kubernetes needs to be running at schedule time.
