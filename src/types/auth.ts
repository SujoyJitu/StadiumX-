export type PrototypeUser = {
  name: string;
  email: string;
};

export type AuthStatus = "logged-out" | "logged-in";

export type AuthState = {
  user: PrototypeUser | null;
  status: AuthStatus;
  signInDemo: (email: string) => void;
  signOut: () => void;
};
