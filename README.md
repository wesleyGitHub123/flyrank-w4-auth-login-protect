# Task API with Supabase Auth

A FastAPI project for practicing email and password authentication. Users can create an account, sign in, view their profile and dashboard, and sign out of their current session. FastAPI checks the bearer token with Supabase before running each protected endpoint.

PostgreSQL stores the shared task list. **All task routes are public.** Anyone who can reach the API can read, change, or delete tasks. Use sample data for this local demo.

## Run locally

You'll need Docker with Compose, a running Docker engine, and a Supabase project with email and password sign-in enabled. Docker runs both the API and PostgreSQL.

From the project root, copy [`.env.example`](.env.example) to `.env`. In PowerShell, run `Copy-Item .env.example .env`. On macOS or Linux, run `cp .env.example .env`.

| Variable | What to put in `.env` |
| --- | --- |
| `SUPABASE_URL` | Your Supabase project URL |
| `SUPABASE_KEY` | The publishable key for the same project |
| `POSTGRES_PASSWORD` | A new local database password. Use letters and numbers so it fits directly in the connection URL. |
| `DATABASE_URL` | Leave the example value unchanged for Docker. Compose builds the container's connection URL from `POSTGRES_PASSWORD`. |

Keep `.env` out of Git. The app only needs a publishable Supabase key.

Start both services with one command.

```sh
docker compose up --build
```

Open [the health check](http://localhost:8000/health). Once it returns `{"status":"ok"}`, open [Swagger UI](http://localhost:8000/docs).

To stop the services, press Ctrl+C and run `docker compose down`. The `taskdata` volume keeps your tasks between runs.

## Try authentication in Swagger UI

For each request, expand the endpoint, select **Try it out**, then **Execute**.

1. Call `GET /protected/profile` before signing in. Expect `401` with `{"error":"Access token required"}`.
2. Use `POST /auth/signup` with an email address you control and a password. If your Supabase project requires email confirmation, follow the link in your inbox before logging in.
3. Call `POST /auth/login` with the same credentials. Copy just the `access_token` value, without quotes.
4. Select **Authorize**, paste the token, then select **Authorize** and **Close**. Swagger adds the `Bearer` prefix.
5. Run `GET /protected/profile` again. A successful request returns `200` with your user ID, email, and account creation time. Try `GET /protected/dashboard` to see the same identity used in a greeting.
6. Call `POST /auth/logout`. Expect `204` with an empty body. Clear the saved token in Swagger using **Authorize** → **Logout**.

Signing out revokes the current session's refresh token. An issued access token can still work until it expires. See [Supabase's sign-out guide](https://supabase.com/docs/guides/auth/signout).

![Swagger UI showing a 200 response from GET /protected/profile with the test user's ID, email, and creation time](docs/swagger-auth.png)

## API reference

Outside Swagger, send `Authorization: Bearer <access_token>` on routes marked **Yes**.

| Method | Path | Bearer token required | Successful response |
| --- | --- | --- | --- |
| POST | `/auth/signup` | No | `201` New user |
| POST | `/auth/login` | No | `200` Access and refresh tokens |
| GET | `/public/info` | No | `200` Public welcome message |
| GET | `/protected/profile` | **Yes** | `200` Verified user's profile |
| GET | `/protected/dashboard` | **Yes** | `200` Personalized greeting |
| POST | `/auth/logout` | **Yes** | `204` Empty body |

Signup and login accept a JSON body with `email` and `password`. Missing or empty credentials return `400`. Incorrect login credentials return `401`.

### Public task and service routes

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Read the API name and version |
| GET | `/health` | Check that the API is running |
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create a task with a required `title` and optional `description` |
| GET | `/tasks/{id}` | Read one task |
| PUT | `/tasks/{id}` | Change the `title`, the `done` flag, or both |
| DELETE | `/tasks/{id}` | Delete a task |
