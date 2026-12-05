# Decisions

## Implementation stack replaces the drafted one

The original project draft listed C#, ASP.NET Core, EF Core, SQL Server and
React. The system is implemented with Django REST Framework, Nuxt 3, PostgreSQL
and Redis instead. Rationale: the project must ship on real free hosting with
Docker (standing requirement); SQL Server has no free managed tier, while
PostgreSQL (Neon free) and Redis (Upstash free) do, and the Django/Nuxt stack is
the track's proven, tested template. No feature scope was reduced: every
capability in the draft (sales and purchase invoicing, expiry-aware inventory,
supplier and customer accounts, daily cash reconciliation, financial and
inventory reports, barcode scanning) is implemented.

## Barcode scanning

Browser-based scanning targets keyboard-wedge USB/Bluetooth scanners, which
type the code and press Enter. The products endpoint
`GET /api/v1/products/lookup/?barcode=X` plus the scan field on the sales page
cover this without camera permissions or native code.

## FEFO allocation

Sales posting deducts stock first-expiry-first-out inside a transaction with
row locks; expired batches are never sold, and insufficient stock rolls the
whole invoice back to draft.

## Invoice lifecycle

Invoices are draft → posted → (payments). Only drafts can be cancelled or
deleted; posted invoices are immutable financial records. Payments are rejected
on non-posted invoices and cannot exceed the outstanding balance.
