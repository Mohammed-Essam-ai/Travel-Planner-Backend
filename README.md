# Travel Planner API

A Django REST Framework backend for a travel planning application. It provides account and profile management, destination discovery, travel preference data, favourites, itinerary recommendations, trip cost calculation, and analysis proxy endpoints.

## Part of the TripMate project

This repository contains the backend component of the larger TripMate travel planning project. The diagram below illustrates the broader project's request flow and how its components work together.

![TripMate project request flow](docs/tripmate_request_flow.png)

## Tech stack

- Python and Django
- Django REST Framework
- JWT authentication with `djangorestframework-simplejwt`
- PostgreSQL configured through `DATABASE_URL`
- External recommendation service for destination recommendations
- Wikimedia Commons for destination image lookup

## Requirements

- Python compatible with the Django version pinned in `requirements.txt`
- A PostgreSQL database and its connection URL
- Network access to the external recommendation and analysis services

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

## API documentation

The complete frontend integration guide, including request and response examples, authentication, query parameters, and error behavior, is in [`ApiDocs.txt`](ApiDocs.txt).

The API has no version prefix. For local development, use `http://127.0.0.1:8000` as the base URL. JSON requests should send `Content-Type: application/json`. Protected endpoints require a JWT access token:

```http
Authorization: Bearer <access_token>
```

### Endpoint overview

| Method | Path | Description | Authentication |
| --- | --- | --- | --- |
| GET | `/` | Health check | No |
| POST | `/users/register/` | Create an account and issue JWT tokens | No |
| POST | `/users/token/` | Obtain access and refresh tokens | No |
| POST | `/users/token/refresh/` | Refresh an access token | No |
| GET | `/users/me/` | Get the current user's account and profile | Required |
| PATCH | `/users/user/update/` | Update account email and/or password | Required |
| PATCH | `/users/update-traveler-profile/` | Update traveler profile | Required, traveler role |
| PATCH | `/users/update-tour-guide-profile/` | Update tour guide profile | Required, tour guide role |
| GET | `/users/tour-guides/` | List tour guide profiles | No |
| GET | `/places/` | List places; optional `interest`, `page`, `page_size` query parameters | No |
| GET | `/places/top/` | List places ordered by rating; supports the same query parameters | No |
| GET | `/places/<place_id>` | Get place details | No |
| GET | `/places/<place_id>/feedback/` | List a place's feedback | No |
| POST | `/places/<place_id>/feedback/` | Submit a rating and comment for a place | Required |
| GET | `/options/` | List transport, budget, trip type, and interest options | No |
| GET | `/countries/` | List countries represented in place records | No |
| GET | `/interests/` | List interests | No |
| GET | `/favourites/` | List the current user's favourites | Required |
| POST | `/favourites/<place_id>/` | Add a place to favourites | Required |
| DELETE | `/favourites/<place_id>/` | Remove a place from favourites | Required |
| POST | `/recommendations/` | Get recommendations and split them across trip days | No |
| POST | `/make-trip/` | Build an itinerary from place IDs and calculate costs | No |
| POST | `/save-trip/` | Save a trip for the current user | Required |
| GET | `/get-trips/` | List the current user's saved trips | Required |
| GET | `/get-trip/<trip_id>/` | Get one of the current user's saved trips | Required |
| GET | `/analysis/`, `/analysis/destinations/`, `/analysis/attractions/`, `/analysis/seasonality/`, `/analysis/forecast/` | Proxy analysis service endpoints | No |
| ? | `/admin/` | Django administration site | Admin account |

### Quick examples

Register an account:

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

Request itinerary recommendations (the `days` field is required by the current implementation):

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
  "trip_type": "Couple",
  "days": 3
}
```

Calculate trip details and costs from place IDs:

```http
POST /make-trip/
Content-Type: application/json
```

```json
{
  "tour_guide_id": 7,
  "days": [
    {"day": 1, "place_ids": [12, 15]},
    {"day": 2, "place_ids": [21]}
  ]
}
```

Recommendations depend on an external recommendation service. Analysis routes proxy requests to an external analysis service. See [`ApiDocs.txt`](ApiDocs.txt) for the response formats, limitations, and failure cases for each endpoint.

## Project structure

- `users`: registration, JWT endpoints, user updates, and profiles.
- `destinations`: places, interests, travel options, favourites, and recommendations.
- `trips`: saved trip data model; its endpoints are registered in `destinations`.
- `config`: Django project settings and URL configuration.

## Notes

- Travel options and destination data are managed in the database and Django admin. Add the required records before using endpoints that depend on them.
- Place listing uses pagination with a default page size of 10 and a maximum of 50.
- Review `config/settings.py` and configure it for your deployment environment. Development settings should not be used as-is in production.
- `requirements.txt` pins the project dependencies.
