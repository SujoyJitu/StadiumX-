"use client";

import Link from "next/link";
import AuthNavActions from "@/components/auth/AuthNavActions";
import { useAuthStore } from "@/stores/useAuthStore";

export default function ProfilePage() {
  const user = useAuthStore((state) => state.user);
  return <main className="profile-page">
    <header className="site-header"><nav className="nav-shell" aria-label="Main navigation"><Link className="brand" href="/" aria-label="StadiumX home"><span className="brand-mark" aria-hidden="true">SX</span><span>stadium<span className="brand-x">X</span></span></Link><div className="nav-links"><Link href="/">Home</Link><Link href="/stadium">Explore Stadium</Link><Link className="active" href="/profile">Profile</Link></div><AuthNavActions /></nav></header>
    <section className="profile-content section-wrap"><div className="eyebrow"><span className="eyebrow-mark"/> YOUR STADIUMX ACCOUNT</div><h1>Your profile<span>.</span></h1>
      {!user ? <div className="profile-card profile-signed-out"><h2>Sign in to view your profile</h2><p>Your prototype profile appears here after you sign in or register.</p><Link className="button button-primary" href="/login">Go to login <span aria-hidden="true">→</span></Link></div> : <div className="profile-grid">
        <section className="profile-card"><span className="profile-avatar" aria-hidden="true">{user.name.charAt(0).toUpperCase()}</span><span className="profile-card-kicker">ACCOUNT DETAILS</span><h2>{user.name}</h2><p className="profile-email">{user.email}</p><div className="profile-divider"/><dl className="account-details"><div><dt>Account type</dt><dd>StadiumX demo profile</dd></div><div><dt>Status</dt><dd><span className="demo-status-dot"/> Prototype session</dd></div><div><dt>Authentication</dt><dd>Frontend only</dd></div></dl><p className="profile-note">Your session is held in memory for this demo. No password is saved.</p></section>
        <section className="profile-card booking-history"><span className="profile-card-kicker">YOUR BOOKINGS</span><h2>Booking history</h2><div className="empty-bookings"><span aria-hidden="true">▤</span><strong>No bookings yet</strong><p>Sample booking confirmations are not stored in a booking service.</p><Link href="/stadium">Explore seats <span aria-hidden="true">→</span></Link></div></section>
      </div>}
    </section>
  </main>;
}
