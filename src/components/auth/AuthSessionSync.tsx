"use client";

import { useEffect } from "react";
import { createClient } from "@/lib/supabase/client";
import { useAuthStore } from "@/stores/useAuthStore";

export default function AuthSessionSync() {
  const setSupabaseUser = useAuthStore((state) => state.setSupabaseUser);

  useEffect(() => {
    const supabase = createClient();
    if (!supabase) return;

    let active = true;
    void supabase.auth.getUser().then(({ data }) => {
      if (!active) return;
      const authUser = data.user;
      setSupabaseUser(authUser ? {
        id: authUser.id,
        email: authUser.email ?? "",
        name: typeof authUser.user_metadata.full_name === "string" ? authUser.user_metadata.full_name : authUser.email?.split("@")[0] ?? "StadiumX fan",
      } : null);
    });

    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      const authUser = session?.user;
      setSupabaseUser(authUser ? {
        id: authUser.id,
        email: authUser.email ?? "",
        name: typeof authUser.user_metadata.full_name === "string" ? authUser.user_metadata.full_name : authUser.email?.split("@")[0] ?? "StadiumX fan",
      } : null);
    });
    return () => { active = false; subscription.unsubscribe(); };
  }, [setSupabaseUser]);

  return null;
}
