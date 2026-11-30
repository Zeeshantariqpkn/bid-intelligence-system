# Bid Intelligence System

A multi-tenant Django application for construction estimators: organize projects, collect contractor bids per project, and (in progress) compare bid line items to spot over-priced, under-priced and missing items.

`Python` · `Django` · `django-allauth` · `Bootstrap 5` · `SQLite (dev)`

> **Status: work in progress.** Authentication, organizations, projects, plan limits and PDF bid uploads work. Bid analysis, the REST API and payments are planned (see [Roadmap](#roadmap)).

## The problem

When a general contractor receives five subcontractor bids for the same scope, an estimator compares them line by line in spreadsheets. Missing items and outliers are easy to overlook, and on a shared team it's hard to keep each client's bids separate. This project aims to give each company its own workspace where bids are stored per project and compared automatically.

## What works today

- **Email-based sign-up and login** via django-allauth, including password reset
- **Organizations (multi-tenant):** users belong to organizations through `OrganizationMember` with roles (owner, admin, member, viewer). A middleware resolves the active organization from the session and checks membership on every request
- **Tenant-scoped projects:** create, list, view, edit and delete projects. Every query is filtered by the active organization, so one company can never read another's projects
- **Bid uploads:** members upload contractor bids (PDF, up to 10 MB) to a project, then view or delete them. Members of other organizations are redirected away
- **Plans and limits:** Free, Basic, Professional and Enterprise plans with limits on projects and bids per project
- **Data model for bid analysis:** `Bid`, `BidItem` (quantity, unit price, total) and `RiskAnalysis` (over-/under-priced items, missing items, risk score with low/medium/high levels)
- **Django admin** for all models

## Architecture

```text
bid_intelligence_system/   settings, root URLs
apps/
  accounts/        allauth adapter, sign-up forms
  organizations/   Organization, OrganizationMember, active-org middleware
  projects/        tenant-scoped project CRUD + dashboard
  bids/            Bid, BidItem, RiskAnalysis, upload views
  subscriptions/   SubscriptionPlan, Subscription, plan pages
  api/             Django REST Framework app (endpoints planned)
templates/         Bootstrap 5 templates per app
```

Data model:

```text
User ──< OrganizationMember >── Organization ──< Project ──< Bid ──< BidItem
                                     │                         └── RiskAnalysis (1:1)
                                     └── Subscription ── SubscriptionPlan
```

## Run locally

Requires Python 3.11+.

```bash
git clone https://github.com/Zeeshantariqpkn/bid-intelligence-system.git
cd bid-intelligence-system
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000 and sign up. Your first visit to the dashboard creates an organization for you, with you as the owner.

## Tests

```bash
python manage.py test apps.bids.tests
```

Covers bid upload, view and delete for organization members; blocks the same actions for users from another organization; and rejects non-PDF uploads.

## Configuration

Settings are currently in `bid_intelligence_system/settings.py`, set up for local development (`DEBUG = True`, SQLite). Before any deployment, move `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` and the database URL into environment variables.

## Roadmap

- [x] Bid upload, detail and delete restricted to members of the owning organization, with tests
- [ ] PostgreSQL via `DATABASE_URL`; settings from environment variables
- [ ] Tests for projects and plan limits
- [ ] Parse uploaded bid files (CSV/Excel first, then PDF) into `BidItem` rows
- [ ] Bid comparison: flag line items above/below the median and items missing from a bid
- [ ] REST API (Django REST Framework) for projects, bids and bid items
- [ ] Stripe billing for paid plans
- [ ] Docker Compose (web + Postgres), GitHub Actions CI and a public demo

## Author

**Zeeshan Tariq**, Python backend developer · [LinkedIn](https://www.linkedin.com/in/zeeshantariqpkn) · [DataPoch](https://datapoch.com)
