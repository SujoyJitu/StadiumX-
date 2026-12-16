"use client";

import { OrbitControls } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { useEffect } from "react";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";

export default function StadiumControls({ controlsRef }: { controlsRef: React.RefObject<OrbitControlsImpl | null> }) {
  const { camera } = useThree();
  useEffect(() => {
    camera.position.set(39, 31, 45);
    camera.lookAt(0, 4, 0);
  }, [camera]);

  return <OrbitControls ref={controlsRef} makeDefault target={[0, 4, 0]} enableDamping dampingFactor={0.08} minDistance={8} maxDistance={110} minPolarAngle={0.12} maxPolarAngle={1.48} rotateSpeed={0.65} zoomSpeed={0.8} />;
}
