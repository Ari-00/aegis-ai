# Security boundary

The optional [cloud deployment](CLOUD.md) is intended for limited portfolio access with synthetic material. Use a dedicated Supabase project. Its secret key is privileged and belongs only on the backend. Vercel holds a reviewer password and a separate shared API key. Rotate both after unintended disclosure. Cloudflare receives text during indexing and search, even in Extractive mode. Do not enter personal or confidential information. A shared reviewer password does not replace per-user access control.

## Local profile

Keep services on loopback. Each installation belongs to a trusted OS account. Protect private/, local secrets, original attachments and all backups with OS permissions. The database and uploaded files are not encrypted by this app. Disable demo and open registration for restricted workspaces. Never publish a local instance directly.

Use synthetic material for demos, tests and external compute. Never send real contracts, secrets, tokens or private logs to Colab. Treat indexed text as untrusted input. Drafts require human review. Do not execute model output. Permit only named read-only tools under the current account.

Require server-side workspace and document checks for original files, retrieval, cache, follow-ups, reviews, exports, jobs and tools. Test both positive and denied paths. Keep recovery codes offline and private. A lost password and lost recovery code require a separate verified recovery process. Never request passwords or tokens in chat.

Stop services before a backup. Copy the entire private folder and matching version to protected storage. Restore only to a separate folder and verify document counts and permissions before switching. Do not open a restricted database with old code. Revoke sessions and regenerate codes after suspected exposure. Report problems privately with synthetic reproduction steps.
