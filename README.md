# Scheduling review exercise

A small Django and Django REST Framework app, made for a live code-review exercise. Everything in it is invented: the people, the clients and the jobs.

The app schedules interpreters for appointments:

- **Job**: one appointment that needs an interpreter. It has a start time and the time zone of the place where it happens.
- **Interpreter**: a person who can take jobs.
- **Offer**: a job offered to one interpreter. A job can be offered to several interpreters, and the first to accept gets it.

## The exercise

Pull request #1 adds offer emails with a one-click accept link. Review it as if you were the last reviewer before it ships to production. Would you approve it, and what would you change first? Then we will work on it together.

## Run it

**In the browser:** Code → Codespaces → Create codespace. Setup runs by itself.

**On your machine** (Python 3.12):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py test
python manage.py runserver
```

Then open http://localhost:8000/api/jobs/.

To check out the pull request:

```bash
git fetch origin pull/1/head:offer-emails && git checkout offer-emails
```
