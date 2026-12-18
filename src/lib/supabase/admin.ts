import "server-only";
import { createClient as createSupabaseClient } from "@supabase/supabase-js";
import type { SupabaseClient } from "@supabase/supabase-js";
import type { Database } from "@/types/database";
import { isSupabaseConfigured } from "@/lib/supabase/config";

/** Server-only client for privileged operations. Never import into client modules. */
export function createAdminClient(): SupabaseClient<Database> | null {
  const secretKey = process.env.SUPABASE_SECRET_KEY;
  if (!isSupabaseConfigured() || !secretKey) return null;
  return createSupabaseClient<Database>(process.env.NEXT_PUBLIC_SUPABASE_URL!, secretKey, {
    auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
  });
}
