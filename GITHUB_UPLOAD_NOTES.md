# Uploading this CORA source package to GitHub

This ZIP contains the source tree in a top-level `CORA-main/` folder. It is a clean source-upload archive, not a production certification or a deployed release.

1. Download and extract `CORA-GitHub-Upload-Source.zip` on your computer.
2. Open your existing private GitHub repository for CORA.
3. Upload the **contents inside** the extracted `CORA-main` folder to the repository root, preserving all folders and paths. Do not upload the ZIP as a single repository file.
4. Do not upload `.env`, API keys, local `.db`/`.sqlite` files, or personal backups. The archive excludes those files; `.env.example` is safe to include.
5. Commit the replacement files to the `main` branch. The connected Vercel project can then build the new commit automatically.
6. In Vercel, verify the new deployment uses Python 3.12. Then open the CORA Brain dashboard and run Deployment readiness and Test AI provider connections.

## Current Vercel preparation

The CORA Vercel project has `CRON_SECRET` configured for Production and Preview. The value is stored as a Vercel secret and is intentionally not included in this source archive or printed here. The existing production deployment has not been replaced with this local source package because the package has not yet been uploaded to GitHub.

## Validation status

The current source passed 80 automated pytest tests, the standalone Brain/Phase 1 checks, Python compilation, JavaScript syntax checks, and Vercel/TOML configuration parsing in the available Python 3.13 workspace. The project declares Python 3.12, and the existing Vercel build log confirms Vercel selected Python 3.12 for the previous GitHub commit. The current local source has not yet been built by Vercel under Python 3.12, and live PostgreSQL/provider/cron checks remain outstanding. Do not describe this archive as production-certified until those checks pass after upload.
