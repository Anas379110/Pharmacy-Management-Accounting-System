# Status

- [x] Scope and decisions recorded
- [x] Django backend: catalog, inventory, purchases, sales, reports
- [x] 31 backend tests passing locally
- [x] Nuxt 3 bilingual admin UI builds
- [x] Dockerfile + docker compose + CI (tests, build, docker smoke)
- [x] CI green on GitHub (31 tests, frontend build, docker smoke)
- [x] API deployed on Render (Docker, free): https://pharmacy-api-0ray.onrender.com — /api/v1/health/ returns 200; all business endpoints reject anonymous calls (401)
- [x] Frontend deployed on Vercel: https://pharmacy-management-accounting-syst.vercel.app — serves 200 with the correct API base URL
- [x] Visual verification (1366px + 390px, ar + en): login, dashboard, products, inventory, sales, purchases, accounts, reports — no horizontal overflow
- [ ] Portfolio card
- [ ] LinkedIn post + Projects entry
