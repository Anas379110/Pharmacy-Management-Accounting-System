# Technologies Used — Pharmacy Management & Accounting System

Implemented stack (see DECISIONS.md for why it replaces the original draft):

- Python, Django 5, Django REST Framework, SimpleJWT
- PostgreSQL (Neon in production), Redis (Upstash in production, cache)
- Nuxt 3, Vue 3, Pinia, @nuxtjs/i18n (Arabic RTL / English)
- Docker, docker-compose, GitHub Actions CI
- Hosting: Render (API, Docker), Vercel (admin UI)
- Barcode input via keyboard-wedge scanners, CSV reporting

Original draft stack: C#, ASP.NET Core, EF Core, SQL Server, React.
