-- StadiumX core data model. Prices are stored as decimal GBP amounts.
create extension if not exists pgcrypto with schema extensions;
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null,
  full_name text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.stadiums (
  id uuid primary key default gen_random_uuid(),
  name text not null check (length(btrim(name)) > 0),
  location text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.matches (
  id uuid primary key default gen_random_uuid(),
  stadium_id uuid not null references public.stadiums(id) on delete restrict,
  home_team text not null check (length(btrim(home_team)) > 0),
  away_team text not null check (length(btrim(away_team)) > 0),
  starts_at timestamptz not null,
  status text not null default 'scheduled' check (status in ('scheduled', 'cancelled')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (home_team <> away_team)
);

create table public.seats (
  id uuid primary key default gen_random_uuid(),
  stadium_id uuid not null references public.stadiums(id) on delete restrict,
  stand text not null check (length(btrim(stand)) > 0),
  section text not null check (length(btrim(section)) > 0),
  row_number integer not null check (row_number > 0),
  seat_number integer not null check (seat_number > 0),
  price numeric(10,2) not null check (price >= 0),
  status text not null default 'available' check (status in ('available', 'reserved', 'sold', 'blocked')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (stadium_id, stand, section, row_number, seat_number)
);

create table public.bookings (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete restrict,
  match_id uuid not null references public.matches(id) on delete restrict,
  status text not null default 'pending' check (status in ('pending', 'confirmed', 'cancelled', 'expired')),
  total_price numeric(10,2) not null check (total_price >= 0),
  currency text not null default 'GBP' check (currency = 'GBP'),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.booking_seats (
  id uuid primary key default gen_random_uuid(),
  booking_id uuid not null references public.bookings(id) on delete cascade,
  seat_id uuid not null references public.seats(id) on delete restrict,
  unit_price numeric(10,2) not null check (unit_price >= 0),
  created_at timestamptz not null default now(),
  unique (booking_id, seat_id)
);

create index matches_stadium_starts_idx on public.matches (stadium_id, starts_at);
create index seats_stadium_status_idx on public.seats (stadium_id, status);
create index bookings_user_created_idx on public.bookings (user_id, created_at desc);
create index booking_seats_booking_idx on public.booking_seats (booking_id);
create index booking_seats_seat_idx on public.booking_seats (seat_id);

create function public.set_updated_at()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create trigger profiles_updated_at before update on public.profiles for each row execute function public.set_updated_at();
create trigger stadiums_updated_at before update on public.stadiums for each row execute function public.set_updated_at();
create trigger matches_updated_at before update on public.matches for each row execute function public.set_updated_at();
create trigger seats_updated_at before update on public.seats for each row execute function public.set_updated_at();
create trigger bookings_updated_at before update on public.bookings for each row execute function public.set_updated_at();

create function private.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id, email, full_name)
  values (new.id, new.email, coalesce(new.raw_user_meta_data ->> 'full_name', ''))
  on conflict (id) do update set email = excluded.email;
  return new;
end;
$$;

create trigger on_auth_user_created after insert on auth.users for each row execute function private.handle_new_user();
revoke all on function private.handle_new_user() from public, anon, authenticated;
