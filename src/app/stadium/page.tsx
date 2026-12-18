import StadiumViewer from "@/components/three/StadiumViewer";
import BookingFlow from "@/components/booking/BookingFlow";

function Mark() {
  return <span className="brand-mark" aria-hidden="true"><svg viewBox="0 0 36 36" fill="none"><path d="M18 3 32 11v14L18 33 4 25V11L18 3Z" stroke="currentColor" strokeWidth="2.2"/><path d="m11 21 7-12 7 12M14 17h8M12 25h12" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"/></svg></span>;
}

export default function StadiumPage() {
  return <main className="stadium-page">
    <header className="site-header"><nav className="nav-shell" aria-label="Main navigation"><a className="brand" href="/" aria-label="StadiumX home"><Mark/><span>stadium<span className="brand-x">X</span></span></a><div className="nav-links"><a href="/#home">Home</a><a href="/#matches">Matches</a><a className="active" href="/stadium">Explore Stadium</a><a href="/#about">About</a></div><div className="nav-actions"><a className="login-link" href="mailto:hello@stadiumx.com">Contact</a><a className="button button-small" href="/#matches">Find a match <span aria-hidden="true">→</span></a></div></nav></header>
    <section className="stadium-explorer section-wrap"><div className="stadium-page-heading"><div><div className="eyebrow"><span className="eyebrow-mark"/> STADIUMX 3D EXPLORER</div><h1>See the stadium <span>from every angle.</span></h1><p>Take a first look around our procedural football stadium prototype.</p></div><div className="prototype-pill"><i/> INTERACTIVE PROTOTYPE</div></div>
      <div className="stadium-workspace"><div className="stadium-view-column"><StadiumViewer /><div className="viewer-footer"><span><i/> CAMERA READY</span><span>Optimized for desktop &amp; touch</span></div><BookingFlow /></div>
        <aside className="stadium-info"><div className="info-kicker"><span>STADIUMX ORIGINAL</span><span className="info-index">01 / 01</span></div><div className="info-badge">SX</div><h2>The StadiumX<br/><span>Football Ground</span></h2><p className="info-description">A first procedural 3D prototype built to explore the atmosphere and scale of a modern football ground.</p><div className="info-divider"/><div className="info-stats"><div><span>CAPACITY</span><strong>48,000</strong></div><div><span>THE BOWL</span><strong>Four stands</strong></div><div><span>THE PITCH</span><strong>Natural grass</strong></div></div><div className="info-divider"/><div className="controls-guide"><h3>EXPLORE THE VIEW</h3><div><span className="guide-icon">↔</span><span><strong>Rotate</strong><small>Click and drag to look around</small></span><kbd>DRAG</kbd></div><div><span className="guide-icon">⌕</span><span><strong>Zoom</strong><small>Scroll or pinch the screen</small></span><kbd>PINCH</kbd></div><div><span className="guide-icon">↺</span><span><strong>Reset</strong><small>Return to the starting angle</small></span><kbd>BUTTON</kbd></div></div><div className="prototype-note"><span>i</span><p>This is an original procedural prototype. It does not represent a real stadium.</p></div></aside></div>
      <div className="stadium-mobile-tip"><span>↔</span> Drag to rotate <i>·</i> Pinch to zoom</div>
    </section><footer className="stadium-footer"><div className="section-wrap"><span>© 2026 StadiumX. Made for the love of the game.</span><a href="/">Back to StadiumX <span>↗</span></a></div></footer>
  </main>;
}
