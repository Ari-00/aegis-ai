# AegisAI on free cloud tiers

This profile runs the full document workflow on hosted services. Your laptop can be off. Use a personal portfolio with fictional files only. Free plans have quotas, cold starts and account verification rules. If a dashboard requires a payment card, stop before entering billing information. There is no guarantee that every account can activate free compute without verification.

## 1. Check Render first

Sign in at [Render](https://dashboard.render.com/) with GitHub. Check that **New → Web Service** offers the **Free** instance type for your account. Use the free workspace. Do not provision a paid database or disk. You will create the service in step 4.

## 2. Create a dedicated Supabase Free project

1. In [Supabase](https://supabase.com/dashboard), create a fresh project. Use a password manager to generate a long random database password. A password of 40 random letters and numbers avoids URL escaping.
2. Open **SQL Editor → New query**, paste [scripts/supabase.sql](scripts/supabase.sql) and run once. Verify the private bucket **aegis-files** exists in Storage. Keep the schema **aegis** out of exposed API schemas. The backend creates its own tables at startup.
3. Use **Connect → Session pooler** with port **5432**. Copy your exact host and username. Change only the prefix from `postgresql://` to `postgresql+psycopg://` and replace the password placeholder, including brackets. URL-encode special characters in the password. Leave out optional driver parameters. The backend requires SSL.
4. Save the project URL (without a trailing slash) and a server-only [secret key](https://supabase.com/docs/guides/getting-started/api-keys) from project settings. Never use a publishable or anon key here. Do not put this secret in Vercel or Git.

Example database URL shape, with placeholders to replace

```text
postgresql+psycopg://postgres.PROJECT_REF:PASSWORD@POOLER_HOST:5432/postgres
```

## 3. Enable Cloudflare Workers AI

In the [Cloudflare dashboard](https://dash.cloudflare.com/), select the account and open Workers AI. Use its [REST API setup](https://developers.cloudflare.com/workers-ai/get-started/rest-api/) to create a token scoped to that account for Workers AI inference. Copy the 32-character account ID and token. No Worker script or paid AI Gateway is needed.

The backend sends passage text, titles and queries to [BGE Small](https://developers.cloudflare.com/workers-ai/models/bge-small-en-v1.5/) for 384-dimensional vectors. It combines vector and BM25 rankings and uses lexical reranking. Cloudflare mode requests a structured Llama 3.1 8B draft and checks the citations. Extractive mode skips the Llama call but still uses cloud embeddings. A rejected draft returns excerpts. Embedding failures require retrying when the service is available.

## 4. Deploy the API on Render

Choose two different random values with a password manager. Use 48 alphanumeric characters for AEGIS_PROXY_KEY and 24 for AEGIS_SITE_PASSWORD. Only the proxy key goes into both dashboards. Keep both out of source control.

Choose **New → Blueprint**. Connect the GitHub repository and select the branch containing [render.yaml](render.yaml). Confirm the plan says Free. Supply the six requested values, then deploy.

| Render variable | Value |
| --- | --- |
| AEGIS_DATABASE_URL | SQLAlchemy session pooler URL from step 2 |
| SUPABASE_URL | https://PROJECT_REF.supabase.co |
| SUPABASE_SECRET_KEY | Server secret starting with sb_secret_ |
| CF_ACCOUNT_ID | Account ID from step 3 |
| CF_API_TOKEN | Workers AI token |
| AEGIS_PROXY_KEY | Random value shared with Vercel |

If using **New → Web Service** instead, select Python, leave Root Directory empty, choose Free and enter the commands from render.yaml. Also copy all fixed envVars from the file. Keep one worker. Do not use the local Dockerfile or requirements.lock for this service. Give the service a unique name if the default is taken.

Open the assigned HTTPS URL followed by `/health`. Expect an AegisAI JSON response. Direct requests to `/api/state` should give 403. The health check alone does not test AI or file storage.

## 5. Deploy the Next.js frontend

Use [Vercel Hobby](https://vercel.com/pricing) for personal, non-commercial use. Import the same repository, choose **Next.js** and set **Root Directory** to **frontend**. Use Node.js 22.x and the default build settings. Add the following values before deploying to production.

| Vercel variable | Value |
| --- | --- |
| AEGIS_CLOUD | 1 |
| API_URL | Render HTTPS origin without a trailing slash or /api |
| AEGIS_PROXY_KEY | Exactly the same proxy key as Render |
| AEGIS_SITE_PASSWORD | Separate 24-character reviewer password |

Use the same branch as Render. If the cloud code is on a non-default branch, configure that branch for production or deploy a trusted preview with these variables scoped to that branch. Redeploy after changing variables. Never add a NEXT_PUBLIC_ prefix to credentials.

## 6. Verify before sharing

1. Open the Vercel URL. Enter **reviewer** and the site password in the browser prompt. This gate protects the free quotas. Use a separate app account for persistent data. A demo workspace uses four fictional documents and cannot be recovered by email.
2. Choose **Explore a private demo**. In AI Workspace select **Cloudflare**, **Agentic** and Top 4. Ask “Compare the backup requirements of Northstar and Meridian against the internal security standard. Calculate the difference in hours.” Check all three sources and differences of 24 and 0 hours.
3. Look for **Generated draft** on a fresh answer and confirm usage in Cloudflare. Excerpts alone verify retrieval only. If drafts repeatedly fail, check the API token, model availability, response checks and quota.
4. Sign out, create a persistent app account with fictional details, then upload [Reference.txt](tests/fixtures/Reference.txt) and [Vendor.txt](tests/fixtures/Vendor.txt). Compare them and save a review note. Sign out and back in. Confirm both originals open and the review persists after a Render restart.
5. Test a small scanned English PDF. Cloud uploads have limits of 4 MiB per file, 25 PDF pages and 160 passages. Shorten dense documents. Multiple large scans or concurrent users can exceed free memory.

## Operating limits

- [Render Free](https://render.com/docs/free) sleeps after 15 idle minutes. Wait for startup and retry once. Incomplete queued jobs with saved payloads resume on startup. For failed jobs resolve the cause and upload again.
- [Supabase Free](https://supabase.com/kb/faqs/platform/free-project-pausing) can pause inactive projects. Restore the project from its dashboard before restarting Render. Database and object storage are separate services. After failed writes, check for orphaned files before removing any data.
- [Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) has a daily free allocation. Indexing also consumes it. Review usage on all four dashboards, including Vercel [request limits](https://vercel.com/docs/functions/limitations).
- If the browser keeps prompting, check the reviewer password. For API 403, compare the proxy keys. For connection failures check the session pooler host, project reference and password. For upload failures check the private bucket, file limits and server key.
- To switch back to local development, unset the cloud variables and database URL, then rebuild the UI. Local records do not migrate automatically. Do not use cloud credentials during local tests.
