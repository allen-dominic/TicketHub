# TicketHub

## Pulling / Pushing
- `git add .` stage changes
- `git pull` fetches and merges changes
- `git push -u origin main` push changes to remote repository (github)

## Running the app
- Start the backend from the repository root with `backend/.venv/bin/uvicorn backend.main:app --reload`.
- Start the frontend from `frontend/my-app` with `npm run dev`.
- Configure `DATABASE_URL`, `VITE_SUPABASE_URL`, and `VITE_SUPABASE_PUBLISHABLE_KEY` in the root `.env`. The backend accepts `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` as alternatives.
- The Supabase `profiles` table must exist with `id` referencing `auth.users.id` and a `full_name` column. Successful backend signup inserts or updates that profile.
