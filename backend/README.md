# Noir Café — Backend API

Django + Django REST Framework + JWT (SimpleJWT) backend for the Noir Café
website (hero, menu, reviews, contact form, newsletter, etc.).

## Tech stack

- **Django 5/6** — web framework
- **Django REST Framework (DRF)** — REST API layer
- **djangorestframework-simplejwt** — JWT authentication (access + refresh tokens)
- **django-cors-headers** — allows the frontend (a different origin) to call the API
- **django-filter** — `?category=espresso`, `?tag=popular`, `?search=latte` style filtering
- **SQLite** by default (swap `DATABASES` in `settings.py` for Postgres/MySQL in production)

## Project layout

```
noircafe_backend/
├── manage.py
├── requirements.txt
├── .env.example
├── noircafe_backend/        # project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── api/                      # the single app holding all business logic
    ├── models.py              # Category, MenuItem, Review, ContactMessage, NewsletterSubscriber
    ├── serializers.py
    ├── views.py
    ├── urls.py
    ├── permissions.py
    └── admin.py
```

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env              # then edit values as needed

python manage.py migrate
python manage.py createsuperuser  # admin account for /admin/ and write access
python manage.py runserver
```

The API is served at `http://127.0.0.1:8000/api/` and the Django admin at
`http://127.0.0.1:8000/admin/`.

## Authentication (JWT)

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/auth/register/` | POST | Public | Create an account |
| `/api/auth/login/` | POST | Public | Get `access` + `refresh` tokens |
| `/api/auth/token/refresh/` | POST | Public | Exchange `refresh` for a new `access` token |
| `/api/auth/token/verify/` | POST | Public | Verify a token is valid |
| `/api/auth/me/` | GET/PATCH | JWT required | View or update your own profile |

**Register**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"jane","email":"jane@example.com","password":"StrongPass123","password2":"StrongPass123"}'
```

**Login**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"jane","password":"StrongPass123"}'
# → { "access": "...", "refresh": "..." }
```

**Calling a protected endpoint**
```bash
curl http://127.0.0.1:8000/api/auth/me/ \
  -H "Authorization: Bearer <access_token>"
```

Access tokens expire after **30 minutes**, refresh tokens after **7 days**
(configurable in `SIMPLE_JWT` inside `settings.py`).

## Main resources

| Endpoint | Public access | Authenticated | Staff/Admin |
|---|---|---|---|
| `GET /api/menu/` | ✅ list & detail | — | — |
| `POST/PUT/PATCH/DELETE /api/menu/` | ❌ | ❌ | ✅ |
| `GET /api/categories/` | ✅ | — | — |
| `POST/PUT/DELETE /api/categories/` | ❌ | ❌ | ✅ |
| `GET /api/reviews/` | ✅ approved only | ✅ approved only | ✅ all |
| `POST /api/reviews/` | ❌ | ✅ (creates own review) | ✅ |
| `PATCH/DELETE /api/reviews/<id>/` | ❌ | ✅ own review only | ✅ any |
| `POST /api/contact/` | ✅ (send message) | ✅ | ✅ |
| `GET /api/contact/` | ❌ | ❌ | ✅ (read inbox) |
| `POST /api/newsletter/` | ✅ (subscribe) | ✅ | ✅ |
| `GET /api/newsletter/` | ❌ | ❌ | ✅ (subscriber list) |

Notes:
- New reviews are created with `is_approved = False`; approve them from
  `/admin/` (or via `PATCH` as staff) before they show publicly — mirrors
  moderating real customer reviews.
- `MenuItem.image_url` lets you point to an external image (e.g. Unsplash)
  without uploading a file; `MenuItem.image` is for real file uploads and
  takes priority when both are set.
- `/api/menu/` supports `?category__slug=espresso`, `?tag=best_seller`,
  `?is_available=true`, `?search=latte`, `?ordering=price`.

## Example: creating menu data as an admin

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"<your-admin-password>"}' | python -c "import sys,json;print(json.load(sys.stdin)['access'])")

curl -X POST http://127.0.0.1:8000/api/categories/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"Espresso","slug":"espresso"}'

curl -X POST http://127.0.0.1:8000/api/menu/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{
    "name": "Signature Espresso",
    "description": "Rich, bold, single-origin Ethiopian shot.",
    "price": "4.50",
    "tag": "best_seller",
    "image_url": "https://images.unsplash.com/photo-1572286258217-40142c1c6a70"
  }'
```

## Connecting the Noir Café frontend

From the static site's JavaScript, call the API like this:

```js
// Subscribe to the newsletter
await fetch('http://127.0.0.1:8000/api/newsletter/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email }),
});

// Load the menu
const res = await fetch('http://127.0.0.1:8000/api/menu/');
const { results } = await res.json();
```

Make sure the site's origin (e.g. `http://127.0.0.1:5500`) is listed in
`CORS_ALLOWED_ORIGINS` in `.env`.

## Production checklist (not done here — dev defaults are on)

- Set `DJANGO_DEBUG=False` and a real `DJANGO_SECRET_KEY`
- Set `DJANGO_ALLOWED_HOSTS` to your real domain(s)
- Swap SQLite for Postgres
- Serve behind gunicorn/uwsgi + nginx, not `runserver`
- Restrict `CORS_ALLOWED_ORIGINS` to your real frontend domain
