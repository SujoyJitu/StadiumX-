"use client";

import { Suspense, useRef, useState } from "react";
import { Canvas } from "@react-three/fiber";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import StadiumModel from "./StadiumModel";
import StadiumLighting from "./StadiumLighting";
import StadiumControls from "./StadiumControls";

export default function StadiumScene({ controlsRef }: { controlsRef: React.RefObject<OrbitControlsImpl | null> }) {
  const [night, setNight] = useState(true);
  const [stand, setStand] = useState("Overview");
  const internal = useRef<OrbitControlsImpl>(null);
  const ref = controlsRef ?? internal;
  const focus = (value: string) => { setStand(value); const c = ref.current; if (!c) return; const points: Record<string, [number, number, number]> = { Overview: [39,31,45], North: [0,24,-61], South: [0,24,61], East: [67,24,0], West: [-67,24,0] }; const [x,y,z] = points[value]; c.target.set(0,4,0); c.object.position.set(x,y,z); c.update(); };
  return <><div className="scene-toolbar"><div className="stand-selector" aria-label="Focus stadium stand">{["Overview","North","South","East","West"].map(item=><button key={item} className={stand===item?"selected":""} onClick={()=>focus(item)}>{item}</button>)}</div><button className="lighting-toggle" onClick={()=>setNight(!night)}>{night?"☀ Day":"☾ Night"}</button></div><Canvas camera={{ position: [39, 31, 45], fov: 38 }} shadows dpr={[1, 1.35]} gl={{ antialias: true, powerPreference: "high-performance" }}><color attach="background" args={[night?"#101c29":"#91b9df"]} /><fog attach="fog" args={[night?"#101c29":"#91b9df", 65, 145]} /><StadiumLighting night={night} /><Suspense fallback={null}><StadiumModel /></Suspense><StadiumControls controlsRef={ref} /></Canvas></>;
}
