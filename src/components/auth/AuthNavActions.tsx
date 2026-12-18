"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/useAuthStore";
import { createClient } from "@/lib/supabase/client";

export default function AuthNavActions() {
  const user = useAuthStore((state) => state.user);
  const signOut = useAuthStore((state) => state.signOut);
  const authMode = useAuthStore((state) => state.authMode);
  const router = useRouter();

  if (user) return <div className="nav-actions"><Link className="login-link" href="/profile">Profile</Link><button className="nav-logout" type="button" onClick={() => { if (authMode === "supabase") void createClient()?.auth.signOut(); signOut(); router.push("/"); }}>Logout</button></div>;
  return <div className="nav-actions"><Link className="login-link" href="/login">Login</Link><Link className="button button-small" href="/register">Register <span aria-hidden="true">→</span></Link></div>;
}
