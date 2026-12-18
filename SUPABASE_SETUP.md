# StadiumX Supabase foundation

This repository contains an optional Supabase foundation. The current sample authentication and booking experience remains available when project configuration is absent. Supabase behavior has not been connected to a real project or verified because no project URL or publishable key was provided.

## Configure a Supabase project

1. Create a Supabase project.
2. Copy `.env.local.example` to `.env.local`.
3. Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` from the project's API settings. The publishable key is designed for browser requests; RLS is mandatory.
4. For server booking, set `SUPABASE_SECRET_KEY` from the project's secret API key. It must remain server-only and must never use a `NEXT_PUBLIC_` prefix.
5. In Supabase Auth settings, configure the site URL and allowed redirect URLs for local development and the deployed application. Choose whether email confirmation is required.
6. Apply the SQL migrations in `supabase/migrations/` in timestamp order using the Supabase CLI (`supabase link` then `supabase db push`) or the SQL editor.
7. Verify sign up, login, session refresh, RLS behavior, and the booking RPC in the project, then set `NEXT_PUBLIC_SUPABASE_ENABLED=true`.
8. Restart the Next.js server after changing environment variables.

The auth form uses Supabase signup/sign-in only when the explicit enable flag and both public settings are present. Keep the flag `false` until the project is configured and verified. If email confirmation is enabled, registration asks the user to confirm before signing in. Otherwise, the existing prototype flow remains available and is clearly marked as a prototype. The browser session is synchronized from Supabase Auth; `src/proxy.ts` refreshes cookie sessions for server requests.

## Migrations

- `202612190001_schema.sql` creates profiles, stadiums, matches, seats, bookings, booking seats, constraints, indexes, and profile creation triggers.
- `202612190002_rls.sql` enables RLS, grants only required reads and profile-name updates, and scopes private booking reads to their owner.
- `202612190003_booking_rpc.sql` adds the transactional `create_booking` operation. It accepts IDs and a user ID only from the server secret-key role, validates that role, match, stadium, and current seat state, locks seats against concurrent bookings, and calculates prices from database inventory.

Bookings start in `pending` and selected seats become `reserved` within one database transaction. No payment, confirmation, cancellation, or reservation-expiry processing is implemented. Those lifecycle operations need separately authorized server-side flows before production use.

## Server booking endpoint

`POST /api/bookings` is the prepared server-side entry point. It validates the caller with their Supabase cookie session and the shape of match/seat IDs, then calls the database RPC using the server-only secret key. It intentionally ignores client prices and availability. The existing sample booking UI does not call this endpoint yet and remains unchanged until a real project is configured and verified.

## Security notes

- Only the Supabase URL and publishable key are read by browser code. The optional secret key is only read in `src/lib/supabase/admin.ts`, which is marked `server-only`, and the server booking route verifies the user before using it.
- RLS restricts profile and booking data to the authenticated owner. Direct client writes to seats, bookings, or booking seats are not granted.
- Public reads are limited to stadiums, scheduled match details, and seat-map availability. Review whether public seat availability is acceptable for the deployed product.
- `create_booking` is a `SECURITY DEFINER` function granted only to `service_role`, with an empty `search_path`, a fixed schema-qualified implementation, a role assertion, row locks, and server-derived prices. Review SQL in a staging project and test concurrent requests before production use.
- This repository does not contain real credentials and no backend operation can be claimed as working until migrations are applied and the project settings are verified.
