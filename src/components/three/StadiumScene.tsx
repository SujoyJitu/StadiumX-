"use client";

import { Suspense, useRef } from "react";
import { Canvas } from "@react-three/fiber";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import StadiumModel from "./StadiumModel";
import StadiumLighting from "./StadiumLighting";
import StadiumControls from "./StadiumControls";

export default function StadiumScene({ controlsRef }: { controlsRef: React.RefObject<OrbitControlsImpl | null> }) {
  const internal = useRef<OrbitControlsImpl>(null);
  const ref = controlsRef ?? internal;
  return <Canvas camera={{ position: [39, 31, 45], fov: 38 }} shadows dpr={[1, 1.6]} gl={{ antialias: true, powerPreference: "high-performance" }}><color attach="background" args={["#101c29"]} /><fog attach="fog" args={["#101c29", 65, 145]} /><StadiumLighting /><Suspense fallback={null}><StadiumModel /></Suspense><StadiumControls controlsRef={ref} /></Canvas>;
}
