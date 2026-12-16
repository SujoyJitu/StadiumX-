"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState } from "react";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";

const StadiumScene = dynamic(() => import("./StadiumScene"), { ssr: false, loading: () => <div className="stadium-loading"><span className="loading-spinner" />Preparing your stadium view…</div> });

export default function StadiumViewer() {
  const controls = useRef<OrbitControlsImpl>(null);
  const [fullscreen, setFullscreen] = useState(false);
  useEffect(() => {
    const syncFullscreen = () => setFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", syncFullscreen);
    return () => document.removeEventListener("fullscreenchange", syncFullscreen);
  }, []);
  const reset = () => controls.current?.reset();
  const toggleFullscreen = async () => {
    const shell = document.querySelector(".stadium-viewer-shell");
    if (!document.fullscreenElement && shell) await shell.requestFullscreen();
    else if (document.fullscreenElement) await document.exitFullscreen();
  };
  return <div className="stadium-viewer-shell">
    <div className="stadium-canvas"><StadiumScene controlsRef={controls} /></div>
    <div className="viewer-topline"><span><i /> LIVE 3D VIEW</span><span>PROCEDURAL PROTOTYPE</span></div>
    <div className="viewer-actions"><button onClick={reset} aria-label="Reset camera"><span>↺</span> Reset view</button><button onClick={toggleFullscreen} aria-label={fullscreen ? "Exit fullscreen" : "Enter fullscreen"}><span>{fullscreen ? "⤢" : "⛶"}</span></button></div>
    <div className="viewer-hint"><b>DRAG</b> to rotate <span>·</span> <b>SCROLL</b> to zoom</div>
    <div className="viewer-compass" aria-hidden="true">N<span>▲</span></div>
  </div>;
}
