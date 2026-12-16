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

  return <OrbitControls ref={controlsRef} makeDefault target={[0, 4, 0]} enableDamping dampingFactor={0.08} minDistance={27} maxDistance={92} minPolarAngle={0.18} maxPolarAngle={1.42} rotateSpeed={0.65} zoomSpeed={0.8} />;
}
