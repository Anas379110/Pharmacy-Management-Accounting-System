# Pharmacy Management & Accounting System

A bilingual (Arabic RTL / English LTR) administration system for pharmacies:
product catalog with barcodes, purchase receiving with per-batch expiry dates,
point-of-sale invoicing with FEFO stock deduction, customer and supplier accounts,
daily cash reconciliation, and financial and inventory reports.

## Status

| Layer | State |
| --- | --- |
| Backend API (Django REST) | Implemented, 31 tests passing |
| Admin UI (Nuxt 3, ar/en) | Implemented, production build passes |
| Docker (compose + CI docker smoke) | Implemented |
| Hosting | API on Render (Docker, free): https://pharmacy-api-0ray.onrender.com — UI on Vercel: https://pharmacy-management-accounting-syst.vercel.app |

## Stack

- **Backend:** Django 5 + Django REST Framework + SimpleJWT, PostgreSQL, Redis cache
- **Frontend:** Nuxt 3 + Pinia + @nuxtjs/i18n (Arabic RTL default, English LTR)
- **Infra:** Docker, docker-compose, GitHub Actions CI (backend tests, frontend build, docker smoke)

## Features

- Staff-only JWT authentication, throttled token endpoint
- Product catalog: unique barcode per product, unit, sale and purchase price,
  minimum stock level; barcode lookup endpoint for keyboard-wedge scanners
- Inventory in batches: every purchase receipt records batch number and expiry
  date; expired batches are excluded from sale and listed for disposal
- Purchase invoices: draft → posted (creates batches), supplier payments with
  overpayment protection, per-supplier outstanding balances
- Sales invoices: walk-in or registered customer; posting deducts stock
  first-expiry-first-out and rejects insufficient or expired stock; the rate is
  captured on the item at sale time; customer payments cash/card/transfer
- Accounting: daily cash reconciliation (received vs paid out per payment
  method), customer and supplier balance reports
- Reports: dashboard totals, low-stock and near-expiry counters, inventory
  valuation and sales CSV exports (UTF-8, Excel-ready)

## Decisions

See [DECISIONS.md](./DECISIONS.md). Scope in [SCOPE.md](./SCOPE.md), progress in
[STATUS.md](./STATUS.md).

## Run locally

```
docker compose up --build
# backend on http://localhost:8000 (GET /api/v1/health/), frontend on http://localhost:3000
```
