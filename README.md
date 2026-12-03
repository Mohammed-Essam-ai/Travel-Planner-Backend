# Travel Planner API

A Django REST Framework backend for a travel planning application. It supports user accounts and profiles, destination discovery, travel preference options, saved favourite places, and AI-assisted itinerary recommendations.

## Part of the TripMate project

This repository contains the backend component of the larger TripMate travel planning project. The diagram below illustrates the broader project's request flow and how its components work together.

![TripMate project request flow](docs/tripmate_request_flow.png)

## Tech stack

- Python and Django
- Django REST Framework
- JWT authentication with `djangorestframework-simplejwt`
- PostgreSQL configured through `DATABASE_URL`
- Google Gemini for itinerary generation
- Wikimedia Commons for destination image lookup

## Requirements

- Python compatible with the Django version pinned in `requirements.txt`
- A PostgreSQL database and its connection URL
- A valid Gemini API key for itinerary recommendations

## Local setup

1. Create and activate a virtual environment, then install dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root with your local settings:

   ```dotenv
   SECRET_KEY=replace_with_a_secret_key
   DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DB_NAME
   GEMINI_API_KEY=replace_with_your_gemini_api_key
   ```

   Do not commit `.env` files or service credentials to Git.

3. Apply database migrations and optionally create an administrator:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. Start the development server:

   ```bash
   python manage.py runserver
   ```

The local server is available at `http://127.0.0.1:8000/`.

## API endpoints

Append these paths to the server URL, for example `http://127.0.0.1:8000`.

| Method   | Path                      | Description                                                 | Authentication                   |
| -------- | ------------------------- | ----------------------------------------------------------- | -------------------------------- |
| GET      | `/`                       | Check that the API is running                               | No                               |
| POST     | `/users/register/`        | Register a user and return access and refresh tokens        | No                               |
| POST     | `/users/token/`           | Obtain JWT tokens with login credentials                    | No                               |
| POST     | `/users/token/refresh/`   | Refresh an access token                                     | No                               |
| PUT      | `/users/user/update/`     | Update the email address or password                        | Required                         |
| GET, PUT | `/users/profile/`         | Retrieve or update the current user's profile               | Required                         |
| GET      | `/places/top`             | Get the featured top places                                 | No                               |
| GET      | `/places/<place_id>`      | Retrieve a place by ID                                      | No                               |
| GET      | `/options/`               | Get transportation, budget, trip type, and interest options | No                               |
| GET      | `/favourites/`            | List the current user's favourite places                    | Required                         |
| POST     | `/favourites/<place_id>/` | Add a place to favourites                                   | Required                         |
| DELETE   | `/favourites/<place_id>/` | Remove a place from favourites                              | Required                         |
| POST     | `/recommendations/`       | Generate recommendations and a trip itinerary               | Depends on service configuration |
| —        | `/admin/`                 | Django administration site                                  | Admin account                    |

For authenticated endpoints, send the access token in the request header:

```http
Authorization: Bearer <access_token>
```

## Request examples

### Register

```http
POST /users/register/
Content-Type: application/json
```

```json
{
  "username": "traveler",
  "email": "traveler@example.com",
  "password": "choose-a-strong-password"
}
```

The response includes the user data and `access` and `refresh` tokens.

### Log in

```http
POST /users/token/
Content-Type: application/json
```

```json
{
  "username": "traveler",
  "password": "choose-a-strong-password"
}
```

### Generate a trip itinerary

```http
POST /recommendations/
Content-Type: application/json
```

```json
{
  "country": "Egypt",
  "interests": ["nature", "beaches"],
  "transportation": "plane",
  "budget_level": "medium",
  "trip_type": "Couple"
}
```

This endpoint depends on an external recommendation service, Gemini, and the image source. Set `GEMINI_API_KEY` and ensure these services are reachable.

## Project structure

- `users`: registration, JWT endpoints, user updates, and profiles.
- `destinations`: places, interests, travel options, favourites, and recommendations.
- `trips`: trip application.
- `config`: Django project settings and URL configuration.

## Notes

- Travel options and destination data are managed in the database and Django admin. Add the required records before using endpoints that depend on them.
- Review `config/settings.py` and configure it for your deployment environment. Development settings should not be used as-is in production.
- `requirements.txt` pins the project dependencies.
