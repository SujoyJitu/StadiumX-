alter table public.profiles enable row level security;
alter table public.stadiums enable row level security;
alter table public.matches enable row level security;
alter table public.seats enable row level security;
alter table public.bookings enable row level security;
alter table public.booking_seats enable row level security;

revoke all on public.profiles, public.stadiums, public.matches, public.seats, public.bookings, public.booking_seats from anon, authenticated;
grant select on public.profiles, public.stadiums, public.matches, public.seats, public.bookings, public.booking_seats to authenticated;
grant select on public.stadiums, public.matches, public.seats to anon;
grant update (full_name) on public.profiles to authenticated;

create policy "Users read their own profile" on public.profiles
  for select to authenticated using ((select auth.uid()) = id);
create policy "Users update their own profile name" on public.profiles
  for update to authenticated using ((select auth.uid()) = id) with check ((select auth.uid()) = id);

create policy "Public can read stadiums" on public.stadiums
  for select to anon, authenticated using (true);
create policy "Public can read scheduled matches" on public.matches
  for select to anon, authenticated using (status = 'scheduled');
create policy "Public can read seat map and availability" on public.seats
  for select to anon, authenticated using (true);

create policy "Users read their own bookings" on public.bookings
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "Users read seats in their own bookings" on public.booking_seats
  for select to authenticated using (
    exists (
      select 1 from public.bookings b
      where b.id = booking_id and b.user_id = (select auth.uid())
    )
  );

-- Client roles receive no INSERT/UPDATE/DELETE grants on seat inventory or bookings.
-- Reservation writes are performed atomically by create_booking() in the next migration.
