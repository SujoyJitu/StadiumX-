export type PrototypeUser = {
  id: string | null;
  name: string;
  email: string;
};

export type AuthStatus = "logged-out" | "logged-in";

export type AuthState = {
  user: PrototypeUser | null;
  status: AuthStatus;
  authMode: "prototype" | "supabase" | null;
  signInDemo: (email: string) => void;
  setSupabaseUser: (user: PrototypeUser | null) => void;
  signOut: () => void;
};
