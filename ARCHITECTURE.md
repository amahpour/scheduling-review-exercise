# Architecture

A small Django and Django REST Framework app that schedules interpreters for appointments. This page describes the `main` branch. Pull request #1 adds offer emails, described under [Offer emails](#offer-emails-pull-request-1).

## At a glance

```mermaid
flowchart LR
    client["API client"] -->|"JSON over HTTP"| router["DRF router<br/>/api/"]
    router --> jobs["JobViewSet<br/>read only"]
    router --> offers["OfferViewSet<br/>list and create"]
    jobs --> serializers["serializers.py"]
    offers --> serializers
    serializers --> models["models.py<br/>Interpreter, Job, Offer"]
    models --> db[("SQLite<br/>db.sqlite3")]
    seed["seed_demo command"] --> models
    tests["Django tests"] --> router
```

- One Django project (`config`) and one app (`scheduling`).
- `main` has no front end, login, admin site, background worker or outgoing email.

## Data model

```mermaid
erDiagram
    INTERPRETER ||--o{ OFFER : "is offered"
    JOB ||--o{ OFFER : "is offered through"
    INTERPRETER |o--o{ JOB : "is assigned to"

    INTERPRETER {
        bigint id PK
        string name
        string email UK
    }
    JOB {
        bigint id PK
        string client_name
        string language
        datetime starts_at "stored in UTC"
        string timezone "where the job happens"
        int duration_minutes
        text notes
        string status "open, assigned or cancelled"
        bigint interpreter_id FK "empty until assigned"
    }
    OFFER {
        bigint id PK
        bigint job_id FK
        bigint interpreter_id FK
        datetime created_at
        datetime accepted_at "empty until accepted"
    }
```

- **Interpreter**: a person who can take jobs. Email addresses are unique.
- **Job**: one appointment that needs an interpreter. `starts_at` is stored in UTC (`USE_TZ = True`, `TIME_ZONE = "UTC"`), and `timezone` names the zone where the job happens, such as `America/New_York`.
- **Offer**: a job offered to one interpreter. A job can be offered to several interpreters, and the first to accept gets it. The database allows one offer per interpreter per job (`one_offer_per_interpreter_per_job`). On `main`, nothing sets `accepted_at` yet.
- Deleting a job or an interpreter deletes their offers. Deleting an interpreter clears the interpreter on their jobs.

## API

Every endpoint returns JSON. There is no authentication and no pagination.

| Method | Path | What it does |
|---|---|---|
| GET | `/api/` | Lists the endpoints |
| GET | `/api/jobs/` | All jobs, soonest first, with the assigned interpreter's name |
| GET | `/api/jobs/<id>/` | One job |
| GET | `/api/offers/` | All offers, newest first |
| POST | `/api/offers/` | Offers a job to an interpreter. Body: `{"job": <id>, "interpreter": <id>}` |

### Offering a job

```mermaid
sequenceDiagram
    actor Coordinator
    participant View as OfferViewSet
    participant Serializer as OfferSerializer
    participant DB as SQLite
    Coordinator->>View: POST /api/offers/ with job and interpreter ids
    View->>Serializer: validate
    Serializer->>DB: do the job and interpreter exist, and is there an offer for the pair already?
    alt valid
        Serializer->>DB: insert the offer
        View-->>Coordinator: 201 Created
    else unknown id or duplicate offer
        View-->>Coordinator: 400 Bad Request
    end
```

## Offer emails (pull request #1)

Pull request #1 emails interpreters the offers they have not been sent yet, with a one-click link that accepts an offer.

New fields:

- `Interpreter.accept_token`: a UUID in the interpreter's accept link. Each interpreter has one link.
- `Offer.sent_at`: when the offer's email went out. Empty until then.

```mermaid
flowchart LR
    cron["scheduler<br/>every 5 minutes"] --> cmd["send_offers command"]
    cmd --> emails["emails.py<br/>body and accept link"]
    emails --> mail["Django mail<br/>console backend"]
    mail --> inbox["interpreter's inbox"]
    inbox -->|"click"| view["accept_offer view<br/>/offers/accept/&lt;token&gt;/"]
    cmd --> models["models.py"]
    view --> models
```

### Sending offers

```mermaid
sequenceDiagram
    participant Cron as Scheduler
    participant Cmd as send_offers
    participant Mail as emails.py
    participant DB as SQLite
    Cron->>Cmd: run every 5 minutes
    Cmd->>DB: offers not sent, not accepted, job open
    loop each offer
        Cmd->>Mail: send_offer_email(offer)
        Mail-->>Cmd: sent
    end
    Cmd->>DB: set sent_at on the offers it sent
```

### Accepting an offer

```mermaid
sequenceDiagram
    actor Interpreter
    participant View as accept_offer
    participant DB as SQLite
    Interpreter->>View: GET /offers/accept/<token>/
    View->>DB: find the interpreter by accept_token
    alt unknown token
        View-->>Interpreter: 404
    else found
        View->>DB: their newest offer not yet accepted
        alt no open offer
            View-->>Interpreter: 404 "You have no open offers right now."
        else offer found
            View->>DB: set the offer's accepted_at
            View->>DB: assign the interpreter to the job, status assigned
            View-->>Interpreter: 200 "You are booked"
        end
    end
```

## Code layout

```text
config/                      settings, root URLs, WSGI
scheduling/                  the app
  models.py                  Interpreter, Job, Offer
  serializers.py             JSON shapes for the API
  views.py                   JobViewSet, OfferViewSet, accept_offer
  emails.py                  offer email body and accept link (PR #1)
  urls.py                    DRF router under /api/
  migrations/                schema history
  management/commands/
    seed_demo.py             replaces the data with a made-up set
    send_offers.py           emails unsent offers (PR #1)
  tests/                     API tests
.devcontainer/               Codespaces set-up
.github/workflows/tests.yml  CI
```

## Settings

These are exercise settings, not production ones: `DEBUG` is on, `SECRET_KEY` is a placeholder and every host is allowed.

- Database: SQLite, in `db.sqlite3`.
- Email: Django's console backend, so anything sent is printed instead of delivered.
- `SITE_URL` is the app's own address, `http://localhost:8000`.

## Data for trying it

`python manage.py seed_demo` wipes the database and loads 3 interpreters, 5 jobs and 5 offers: a weekly series offered to one interpreter, a job offered to two interpreters, and a job that is already assigned.

## Tests and CI

- `python manage.py test` runs the suite with Django's test runner.
- GitHub Actions (`.github/workflows/tests.yml`) runs it on Python 3.12 for every push to `main` and every pull request.
- Codespaces uses `.devcontainer/devcontainer.json`, which installs the requirements, migrates and runs `seed_demo`.
