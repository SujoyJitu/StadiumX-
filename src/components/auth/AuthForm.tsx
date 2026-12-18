"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/useAuthStore";
import { createClient } from "@/lib/supabase/client";

type AuthFormProps = { mode: "login" | "register" };

export default function AuthForm({ mode }: AuthFormProps) {
  const isRegister = mode === "register";
  const signInDemo = useAuthStore((state) => state.signInDemo);
  const setSupabaseUser = useAuthStore((state) => state.setSupabaseUser);
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    const normalizedEmail = email.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) { setError("Enter a valid email address."); return; }
    if (password.length < 8) { setError("Use a password with at least 8 characters."); return; }
    if (isRegister && password !== confirmPassword) { setError("Your passwords do not match."); return; }
    setLoading(true);
    try {
      const supabase = createClient();
      if (!supabase) {
        await new Promise((resolve) => setTimeout(resolve, 450));
        signInDemo(normalizedEmail);
        router.push("/profile");
        return;
      }

      if (isRegister) {
        const { data, error: authError } = await supabase.auth.signUp({
          email: normalizedEmail,
          password,
          options: { data: { full_name: normalizedEmail.split("@")[0] } },
        });
        if (authError) throw authError;
        if (!data.session) {
          setError("Check your email to confirm your account, then sign in.");
          return;
        }
        const authUser = data.user;
        if (authUser) setSupabaseUser({ id: authUser.id, email: authUser.email ?? normalizedEmail, name: typeof authUser.user_metadata.full_name === "string" ? authUser.user_metadata.full_name : normalizedEmail.split("@")[0] });
      } else {
        const { data, error: authError } = await supabase.auth.signInWithPassword({ email: normalizedEmail, password });
        if (authError) throw authError;
        const authUser = data.user;
        if (authUser) setSupabaseUser({ id: authUser.id, email: authUser.email ?? normalizedEmail, name: typeof authUser.user_metadata.full_name === "string" ? authUser.user_metadata.full_name : normalizedEmail.split("@")[0] });
      }
      router.push("/profile");
    } catch (authError) {
      setError(authError instanceof Error ? authError.message : "Unable to complete sign in. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return <section className="auth-card" aria-labelledby="auth-title">
    <div className="auth-card-brand"><span className="brand-mark" aria-hidden="true">SX</span><span>stadium<span className="brand-x">X</span></span></div>
    <span className="auth-kicker">YOUR MATCHDAY STARTS HERE</span>
    <h1 id="auth-title">{isRegister ? "Create your account" : "Welcome back"}</h1>
    <p className="auth-intro">{isRegister ? "Join StadiumX and keep your matchday details together." : "Sign in to view your StadiumX profile."}</p>
    <form onSubmit={submit} noValidate>
      <label className="auth-label" htmlFor="email">Email</label>
      <input className="auth-input" id="email" name="email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" required />
      <label className="auth-label" htmlFor="password">Password</label>
      <div className="auth-password-wrap"><input className="auth-input" id="password" name="password" type={showPassword ? "text" : "password"} autoComplete={isRegister ? "new-password" : "current-password"} value={password} onChange={(event) => setPassword(event.target.value)} placeholder="At least 8 characters" required minLength={8} /><button type="button" className="password-toggle" onClick={() => setShowPassword((value) => !value)} aria-label={showPassword ? "Hide password" : "Show password"}>{showPassword ? "Hide" : "Show"}</button></div>
      {isRegister && <><label className="auth-label" htmlFor="confirm-password">Confirm password</label><input className="auth-input" id="confirm-password" name="confirm-password" type={showPassword ? "text" : "password"} autoComplete="new-password" value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} placeholder="Enter your password again" required /></>}
      {error && <p className="auth-error" role="alert">{error}</p>}
      <button className="auth-submit" type="submit" disabled={loading}>{loading ? <><span className="auth-spinner" aria-hidden="true"/> {isRegister ? "Creating profile…" : "Signing in…"}</> : isRegister ? "Create account" : "Sign in"}</button>
    </form>
    <p className="auth-switch">{isRegister ? "Already have an account?" : "New to StadiumX?"} <Link href={isRegister ? "/login" : "/register"}>{isRegister ? "Log in" : "Create an account"}</Link></p>
    <p className="auth-prototype-note">Frontend prototype only. This demo does not provide secure authentication or store your password.</p>
  </section>;
}
