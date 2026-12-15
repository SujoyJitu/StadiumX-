const matches = [
  { home: "Arsenal", away: "Chelsea", initials: ["ARS", "CHE"], date: "SAT, 18 MAY · 17:30", venue: "Emirates Stadium", price: "£84", tint: "red" },
  { home: "Real Madrid", away: "Barcelona", initials: ["RMA", "BAR"], date: "SUN, 19 MAY · 20:00", venue: "Santiago Bernabéu", price: "€120", tint: "gold" },
  { home: "Manchester City", away: "Liverpool", initials: ["MCI", "LIV"], date: "WED, 22 MAY · 19:45", venue: "Etihad Stadium", price: "£96", tint: "sky" },
];

const steps = ["Choose a match", "Explore the stadium", "Pick your seat", "See the view", "Book your ticket"];

function Mark({ className = "" }: { className?: string }) {
  return <span className={`brand-mark ${className}`} aria-hidden="true"><svg viewBox="0 0 36 36" fill="none"><path d="M18 3 32 11v14L18 33 4 25V11L18 3Z" stroke="currentColor" strokeWidth="2.2"/><path d="m11 21 7-12 7 12M14 17h8M12 25h12" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"/></svg></span>;
}

function Arrow({ diagonal = false }: { diagonal?: boolean }) {
  return <svg aria-hidden="true" viewBox="0 0 20 20" fill="none" className="arrow-icon"><path d={diagonal ? "M5 15 15 5M6 5h9v9" : "M3.5 10h13m-5-5 5 5-5 5"} stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round"/></svg>;
}

function Icon({ kind }: { kind: number }) {
  const paths = [
    <><path d="M4 7h16M6 4h12l2 5H4l2-5Z"/><path d="M5 9v10h14V9M9 13h6"/></>,
    <><path d="M3 18 8 6l5 12 5-12 3 7"/><path d="M6 18h12"/></>,
    <><circle cx="12" cy="12" r="8.5"/><path d="M3.8 9h16.4M5.2 16h13.6M12 3.5c2.2 2.3 3.3 5.1 3.3 8.5s-1.1 6.2-3.3 8.5c-2.2-2.3-3.3-5.1-3.3-8.5S9.8 5.8 12 3.5Z"/></>,
    <><path d="M12 3v18M3 12h18"/><circle cx="12" cy="12" r="8.5"/><path d="m7 7 10 10M17 7 7 17"/></>,
  ];
  return <svg className="benefit-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[kind]}</svg>;
}

export default function Home() {
  return <>
    <a className="skip-link" href="#main-content">Skip to content</a>
    <header className="site-header"><nav className="nav-shell" aria-label="Main navigation">
      <a className="brand" href="#home" aria-label="StadiumX home"><Mark/><span>stadium<span className="brand-x">X</span></span></a>
      <div className="nav-links"><a className="active" href="#home">Home</a><a href="#matches">Matches</a><a href="#experience">Explore Stadium</a><a href="#about">About</a></div>
      <div className="nav-actions"><a className="login-link" href="mailto:hello@stadiumx.com">Contact</a><a className="button button-small" href="#matches">Find a match <Arrow/></a></div>
    </nav></header>
    <main id="main-content">
      <section className="hero" id="home"><div className="hero-photo"/><div className="hero-shade"/><div className="hero-inner">
        <div className="hero-copy"><div className="eyebrow light"><span className="live-dot"/> THE NEW WAY TO BE THERE</div><h1>Experience every seat <span>before you book.</span></h1><p>Step inside the stadium before match day. Find your view, feel the atmosphere, and make every ticket count.</p><div className="hero-buttons"><a className="button button-white" href="#experience">Explore the stadium <Arrow/></a><a className="button button-glass" href="#matches">Browse matches</a></div><div className="hero-proof"><div className="avatar-stack" aria-hidden="true"><i>J</i><i>M</i><i>A</i><i>+</i></div><span><strong>12,000+</strong> fans found their seat</span></div></div>
        <div className="hero-note"><span className="note-line"/><span>EMIRATES STADIUM · LONDON</span><span className="note-coords">51°33′N 0°06′W</span></div>
        <div className="floating-card" aria-hidden="true"><span className="floating-pin">⌖</span><span><small>YOUR VIEW, BEFORE YOU GO</small><strong>Find your perfect seat</strong></span><Arrow diagonal/></div>
      </div><a className="scroll-cue" href="#matches"><span/> SCROLL TO EXPLORE</a></section>

      <section className="matches-section section-wrap" id="matches"><div className="section-heading"><div><div className="eyebrow"><span className="eyebrow-mark"/> THE FIXTURE LIST</div><h2>Big games. <span>Better seats.</span></h2><p>Find your next unforgettable matchday.</p></div><span className="fixture-count">03 FEATURED FIXTURES</span></div>
        <div className="match-grid">{matches.map((match) => <article className="match-card" key={match.home}><div className="match-top"><span className="match-tag"><span/> SAMPLE FIXTURE</span><span className="match-league">PREMIER LEAGUE</span></div><div className="teams"><div className="team"><span className={`team-crest ${match.tint}`} aria-hidden="true">{match.initials[0]}</span><span>{match.home}</span></div><span className="versus">VS</span><div className="team"><span className={`team-crest ${match.tint}`} aria-hidden="true">{match.initials[1]}</span><span>{match.away}</span></div></div><div className="match-meta"><span><b className="meta-symbol" aria-hidden="true">◷</b>{match.date}</span><span><b className="meta-symbol" aria-hidden="true">⌖</b>{match.venue}</span></div><div className="match-bottom"><span>Tickets from <strong>{match.price}</strong></span><span className="match-preview-note">Sample price</span></div></article>)}</div>
      </section>

      <section className="how-section" id="about"><div className="section-wrap"><div className="center-heading"><div className="eyebrow"><span className="eyebrow-mark"/> A BETTER WAY TO BOOK</div><h2>From kickoff to <span>your seat.</span></h2><p>Your matchday starts long before you reach the turnstiles.</p></div><div className="steps">{steps.map((step, index) => <div className="step" key={step}><span className="step-number">0{index + 1}</span><span className="step-dot">{index < steps.length - 1 && <i/>}</span><strong>{step}</strong></div>)}</div></div></section>

      <section className="experience-section section-wrap" id="experience"><div className="experience-copy"><div className="eyebrow"><span className="eyebrow-mark"/> THE VIEW CHANGES EVERYTHING</div><h2>Feel the matchday. <span>From every angle.</span></h2><p>Get closer before you even arrive. Explore a preview of the Emirates and see how an interactive stadium experience will help you choose a seat.</p><span className="button button-primary button-disabled" aria-disabled="true">3D experience coming soon</span><div className="experience-caption"><span className="caption-line"/> A WHOLE NEW PERSPECTIVE</div></div><div className="stadium-visual" role="img" aria-label="Illustrated football stadium preview with pitch, stands, and a notice that interactive 3D is coming in a later phase"><div className="stadium-atmosphere" aria-hidden="true"><div className="stadium-roof"/><div className="stand stand-upper"/><div className="stand stand-lower"/><div className="stadium-field"><span className="field-halfway"/><span className="field-circle"/><span className="field-box field-box-left"/><span className="field-box field-box-right"/></div><div className="stand-lights"><i/><i/><i/><i/><i/></div></div><div className="stadium-overlay"/><div className="view-label"><span className="preview-status-dot"/> 3D STADIUM PREVIEW</div><div className="preview-status"><span className="preview-status-dot"/><span><strong>Interactive 3D experience</strong><small>Coming in a later phase</small></span></div><div className="stadium-corner">EMIRATES<br/>STADIUM</div></div></section>

      <section className="benefits-section"><div className="section-wrap"><div className="section-heading benefit-heading"><div><div className="eyebrow light-eyebrow"><span className="eyebrow-mark"/> BUILT FOR THE BEAUTIFUL GAME</div><h2>Make every seat <span>your seat.</span></h2></div><p>Because the best matchday memories start with the right view.</p></div><div className="benefit-grid">{["See it before you book", "Seats that feel yours", "Take in every angle", "Tickets, made easy"].map((title, i) => <article className="benefit" key={title}><span className="benefit-number">0{i + 1}</span><Icon kind={i}/><h3>{title}</h3><p>{["Preview your exact view so there are no surprises on matchday.", "Choose your spot with a seat map that feels natural to explore.", "Look around a full 360° stadium panorama from your section.", "A smooth, simple booking journey from first click to kickoff."][i]}</p></article>)}</div></div></section>
    </main>
    <footer className="site-footer" id="footer"><div className="footer-main section-wrap"><div className="footer-brand"><a className="brand" href="#home" aria-label="StadiumX, back to top"><Mark/><span>stadium<span className="brand-x">X</span></span></a><p>Closer to the game.<br/>Closer to your seat.</p><div className="socials"><a href="https://instagram.com" aria-label="Instagram">ig</a><a href="https://x.com" aria-label="X">𝕏</a><a href="https://facebook.com" aria-label="Facebook">f</a></div></div><div className="footer-column"><strong>EXPLORE</strong><a href="#matches">Matches</a><a href="#experience">Explore Stadium</a><a href="#about">How it works</a></div><div className="footer-column"><strong>STADIUMX</strong><a href="#about">About us</a><a href="mailto:hello@stadiumx.com">Contact</a><a href="mailto:hello@stadiumx.com?subject=StadiumX%20question">Ask us a question</a></div><div className="footer-column"><strong>THE GOOD STUFF</strong><p>Matchday stories, straight to your inbox.</p><a className="newsletter-link" href="mailto:hello@stadiumx.com">hello@stadiumx.com <Arrow/></a></div></div><div className="footer-bottom section-wrap"><span>© 2026 StadiumX. Made for the love of the game.</span><div><span>EN · GBP £</span></div></div></footer>
  </>;
}
