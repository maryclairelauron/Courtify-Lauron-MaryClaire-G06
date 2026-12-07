
# Courtify

Courtify is a court-booking web application developed using Django and PostgreSQL (Supabase). It allows customers to manage court reservations while administrators manage courts and monitor bookings.

## Features

### 1. Account Management
- User registration and login/logout
- Role-based access for Admin and Customer
- User profile management
- Role-based dashboards

### 2. Court Management
- Create, view, update, and delete court records
- Manage court names and environments
- Set hourly rates and maximum player capacity
- Track court availability and maintenance status

### 3. Court Booking
- Customers can create court reservations
- Customers can view their own bookings
- Customers can update and cancel eligible bookings
- Administrators can view all bookings
- Automatic booking price calculation
- Validation for past dates, invalid times, and overlapping reservations

## Technology Stack
- Python
- Django
- PostgreSQL via Supabase
- HTML and Bootstrap 5

## Project Setup

1. Clone the repository.
2. Create and activate a virtual environment:

   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root and configure your database credentials and Django secret key.

5. Apply migrations:

   ```bash
   python manage.py migrate
   ```

6. Create an administrator account if needed:

   ```bash
   python manage.py createsuperuser
   ```

7. Run the development server:

   ```bash
   python manage.py runserver 8080
   ```

8. Open `http://127.0.0.1:8080/` in your browser.

## User Roles
- **Admin:** Manages courts and views customer bookings.
- **Customer:** Registers, manages their profile, and creates and manages court bookings.

## Author
Mary Claire Lauron  
Section G06


## Running the tests

```
pip install -r requirements.txt
python manage.py test
```

Tests use a local SQLite database. A `.env` file is still required (SECRET_KEY and DB_* values).

Set `DEBUG` and `ALLOWED_HOSTS` in `.env`. To preview error pages with `DEBUG=False`, run `python manage.py runserver --insecure` so static files still load.

## Deployment

**Live site:** https://courtify-maryclairelauron.onrender.com

> Hosted on Render's free tier. The first load after a period of inactivity can take about 50 seconds while the service wakes up.

**Repository:** https://github.com/maryclairelauron/Courtify-Lauron-MaryClaire-G06

### Test accounts (test passwords only)

| Role     | Username            | Password            |
|----------|---------------------|---------------------|
| Admin    | `<admin username>`  | `<admin password>`  |
| Customer | `<customer username>` | `<customer password>` |

### Tech stack (deployment)
- Django, served by gunicorn
- Static files served by WhiteNoise
- Supabase PostgreSQL (hosted database)
- Render (free web service), deployed from the `main` branch over HTTPS

### Deployment steps
1. Created a Supabase PostgreSQL project and copied the Session pooler connection details (Render's free tier is IPv4 only).
2. Added production settings on `deploy/production-settings`: WhiteNoise, gunicorn, `STATIC_ROOT`, `CSRF_TRUSTED_ORIGINS`, secure cookies, and `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` and database credentials read from environment variables.
3. Updated `requirements.txt` and merged `deploy/production-settings` into `develop`, then `develop` into `main` through pull requests.
4. Created a Render Web Service (Python 3) connected to the GitHub repository, branch `main`, on the free instance type.
5. Build command:
   `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`
6. Start command:
   `gunicorn courtify.wsgi:application`
7. Set these environment variables on Render: `PYTHON_VERSION`, `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
8. After the first deploy, set `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` to the Render domain and let the service redeploy.
9. Verified in a private window: HTTPS, styled pages, the custom 404 page, login for each role, and the booking feature.
