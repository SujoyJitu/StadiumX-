import { NextResponse, type NextRequest } from "next/server";
import { createClient as createUserClient } from "@/lib/supabase/server";
import { createAdminClient } from "@/lib/supabase/admin";

const uuidPattern = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

/** Server-side entry point for atomic booking creation. It accepts IDs only. */
export async function POST(request: NextRequest) {
  const userClient = await createUserClient();
  if (!userClient) {
    return NextResponse.json({ error: "Supabase is not configured." }, { status: 503 });
  }

  const { data: { user }, error: authError } = await userClient.auth.getUser();
  if (authError || !user) {
    return NextResponse.json({ error: "Sign in to continue." }, { status: 401 });
  }
  const adminClient = createAdminClient();
  if (!adminClient) {
    return NextResponse.json({ error: "Server booking is not configured." }, { status: 503 });
  }

  let payload: unknown;
  try {
    payload = await request.json();
  } catch {
    return NextResponse.json({ error: "A JSON request body is required." }, { status: 400 });
  }

  if (!payload || typeof payload !== "object") {
    return NextResponse.json({ error: "Invalid booking request." }, { status: 400 });
  }
  const body = payload as { matchId?: unknown; seatIds?: unknown };
  if (typeof body.matchId !== "string" || !uuidPattern.test(body.matchId) ||
      !Array.isArray(body.seatIds) || body.seatIds.length < 1 || body.seatIds.length > 6 ||
      !body.seatIds.every((id): id is string => typeof id === "string" && uuidPattern.test(id))) {
    return NextResponse.json({ error: "Provide a match ID and one to six seat IDs." }, { status: 400 });
  }

  const { data: bookingId, error: bookingError } = await adminClient.rpc("create_booking", {
    p_user_id: user.id,
    p_match_id: body.matchId,
    p_seat_ids: body.seatIds,
  });
  if (bookingError || !bookingId) {
    return NextResponse.json({ error: "Those seats could not be booked. Refresh availability and try again." }, { status: 409 });
  }

  return NextResponse.json({ bookingId }, { status: 201 });
}
