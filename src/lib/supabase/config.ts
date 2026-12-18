export function isSupabaseConfigured(): boolean {
  return process.env.NEXT_PUBLIC_SUPABASE_ENABLED === "true" &&
    Boolean(process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY);
}
