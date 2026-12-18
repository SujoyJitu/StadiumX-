import type { Metadata } from "next";
import "./globals.css";
import AuthSessionSync from "@/components/auth/AuthSessionSync";

export const metadata: Metadata = {
  title: "StadiumX — Find your perfect seat",
  description:
    "Experience every seat before you book. Explore upcoming football matches and find your perfect view with StadiumX.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body><AuthSessionSync />{children}</body>
    </html>
  );
}
