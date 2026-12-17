"use client";

import { OrbitControls } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect } from "react";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import type { Vector3 } from "three";

type CameraGoalRef = { current: { position: Vector3; target: Vector3; transitioning: boolean } };

export default function StadiumControls({ controlsRef, cameraGoal }: { controlsRef: React.RefObject<OrbitControlsImpl | null>; cameraGoal: CameraGoalRef }) {
  const { camera } = useThree();
  useEffect(() => {
    camera.position.set(39, 31, 45);
    camera.lookAt(0, 4, 0);
  }, [camera]);

  useFrame((_, delta) => {
    const controls = controlsRef.current;
    if (!controls || !cameraGoal.current.transitioning) return;
    const amount = 1 - Math.exp(-5 * delta);
    camera.position.lerp(cameraGoal.current.position, amount);
    controls.target.lerp(cameraGoal.current.target, amount);
    if (camera.position.distanceTo(cameraGoal.current.position) < 0.04 && controls.target.distanceTo(cameraGoal.current.target) < 0.04) {
      camera.position.copy(cameraGoal.current.position);
      controls.target.copy(cameraGoal.current.target);
      cameraGoal.current.transitioning = false;
    }
    controls.update();
  });

  return <OrbitControls ref={controlsRef} makeDefault target={[0, 4, 0]} enableDamping dampingFactor={0.08} minDistance={8} maxDistance={110} minPolarAngle={0.12} maxPolarAngle={1.48} rotateSpeed={0.65} zoomSpeed={0.8} />;
}
