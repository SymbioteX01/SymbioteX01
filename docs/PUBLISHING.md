# Publishing & Automation

GitHub automatically renders `README.md` from the default branch of `SymbioteX01/SymbioteX01` at the top of `https://github.com/SymbioteX01`.

The scheduled workflow `.github/workflows/refresh-profile.yml` runs every 2 hours (and on manual `workflow_dispatch`) to refresh live weather, clock hands, recent commit subjects, language shelf books, and dashboard metrics using least-privilege `GITHUB_TOKEN`.
