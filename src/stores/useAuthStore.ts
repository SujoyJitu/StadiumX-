import { create } from "zustand";
import type { AuthState } from "@/types/auth";

const nameFromEmail = (email: string) => {
  const prefix = email.split("@")[0] ?? "StadiumX fan";
  return prefix.split(/[._-]/).filter(Boolean).map((part) => part[0].toUpperCase() + part.slice(1)).join(" ") || "StadiumX fan";
};

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  status: "logged-out",
  signInDemo: (email) => set({ user: { email, name: nameFromEmail(email) }, status: "logged-in" }),
  signOut: () => set({ user: null, status: "logged-out" }),
}));
