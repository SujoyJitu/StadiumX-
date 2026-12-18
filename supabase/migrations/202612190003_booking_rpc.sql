create function public.create_booking(p_user_id uuid, p_match_id uuid, p_seat_ids uuid[])
returns uuid
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_user_id uuid := p_user_id;
  v_stadium_id uuid;
  v_booking_id uuid;
  v_seat_count integer;
  v_requested_count integer;
  v_unavailable_count integer;
  v_mismatch_count integer;
  v_total numeric(10,2);
begin
  if coalesce(auth.role(), '') <> 'service_role' or v_user_id is null then
    raise exception 'Server authorization required' using errcode = '42501';
  end if;
  if p_seat_ids is null or cardinality(p_seat_ids) < 1 or cardinality(p_seat_ids) > 6 then
    raise exception 'Select between one and six seats' using errcode = '22023';
  end if;
  select count(distinct requested.id) into v_requested_count from unnest(p_seat_ids) as requested(id);
  if v_requested_count <> cardinality(p_seat_ids) then
    raise exception 'Duplicate seats are not allowed' using errcode = '22023';
  end if;

  select m.stadium_id into v_stadium_id
  from public.matches m
  where m.id = p_match_id and m.status = 'scheduled' and m.starts_at > now();
  if v_stadium_id is null then
    raise exception 'Match is unavailable' using errcode = '22023';
  end if;

  -- Lock inventory in deterministic order so concurrent requests cannot reserve the same seat.
  perform s.id
  from public.seats s
  where s.id = any(p_seat_ids)
  order by s.id
  for update;

  select count(*), count(*) filter (where s.status <> 'available'),
         count(*) filter (where s.stadium_id <> v_stadium_id),
         coalesce(sum(s.price), 0)
  into v_seat_count, v_unavailable_count, v_mismatch_count, v_total
  from public.seats s
  where s.id = any(p_seat_ids);

  if v_seat_count <> cardinality(p_seat_ids) or v_unavailable_count > 0 or v_mismatch_count > 0 then
    raise exception 'One or more selected seats are unavailable' using errcode = '22023';
  end if;

  insert into public.bookings (user_id, match_id, status, total_price, currency)
  values (v_user_id, p_match_id, 'pending', v_total, 'GBP')
  returning id into v_booking_id;

  insert into public.booking_seats (booking_id, seat_id, unit_price)
  select v_booking_id, s.id, s.price from public.seats s where s.id = any(p_seat_ids);

  update public.seats set status = 'reserved' where id = any(p_seat_ids);
  return v_booking_id;
end;
$$;

revoke all on function public.create_booking(uuid, uuid, uuid[]) from public, anon, authenticated;
grant execute on function public.create_booking(uuid, uuid, uuid[]) to service_role;
