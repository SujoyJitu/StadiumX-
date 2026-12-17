"use client";

import { Suspense, useRef, useState } from "react";
import { Canvas } from "@react-three/fiber";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import StadiumModel from "./StadiumModel";
import StadiumLighting from "./StadiumLighting";
import StadiumControls from "./StadiumControls";
import { useStadiumStore } from "@/stores/useStadiumStore";
import { stadiumStands } from "@/data/stadiumSections";
import { Vector3 } from "three";

type CameraGoal = { position: Vector3; target: Vector3; transitioning: boolean };

export default function StadiumScene({ controlsRef }: { controlsRef: React.RefObject<OrbitControlsImpl | null> }) {
  const [night, setNight] = useState(true);
  const selectedStandId = useStadiumStore((state) => state.selectedStandId);
  const selectedSectionId = useStadiumStore((state) => state.selectedSectionId);
  const selectStand = useStadiumStore((state) => state.selectStand);
  const selectSection = useStadiumStore((state) => state.selectSection);
  const cameraGoal = useRef<CameraGoal>({ position: new Vector3(39, 31, 45), target: new Vector3(0, 4, 0), transitioning: false });
  const internal = useRef<OrbitControlsImpl>(null);
  const ref = controlsRef ?? internal;
  const selectedStand = stadiumStands.find((item) => item.id === selectedStandId) ?? null;
  const selectedSection = selectedStand?.sections.find((item) => item.id === selectedSectionId) ?? null;
  const focus = (value: string) => {
    selectStand(value === "Overview" ? null : value);
    const c = ref.current;
    if (!c) return;
    const points: Record<string, [number, number, number]> = {
      Overview: [39, 31, 45], North: [0, 24, -61], South: [0, 24, 61],
      East: [67, 24, 0], West: [-67, 24, 0],
    };
    const [x, y, z] = points[value];
    cameraGoal.current.target.set(0, 4, 0);
    cameraGoal.current.position.set(x, y, z);
    cameraGoal.current.transitioning = true;
  };
  const focusSection = (sectionId: string) => {
    const section = selectedStand?.sections.find((item) => item.id === sectionId);
    if (!section?.cameraFocus) return;
    selectSection(section.id);
    cameraGoal.current.position.set(...section.cameraFocus.position);
    cameraGoal.current.target.set(...section.cameraFocus.target);
    cameraGoal.current.transitioning = true;
  };
  return <>
    <div className="scene-toolbar">
      <div className="scene-selection-controls">
        <div className="stand-selector" aria-label="Focus stadium stand">
          {["Overview", "North", "South", "East", "West"].map((item) => <button key={item} className={(item === "Overview" ? selectedStandId === null : selectedStandId === item) ? "selected" : ""} onClick={() => focus(item)}>{item}</button>)}
        </div>
        {selectedStand && <div className="section-selector" aria-label={`${selectedStand.name} sections`}>
          {selectedStand.sections.map((section) => <button key={section.id} className={selectedSectionId === section.id ? "selected" : ""} onClick={() => focusSection(section.id)}>{section.id}</button>)}
        </div>}
        <div className="selection-summary" aria-live="polite">Stand: {selectedStand?.name ?? "Overview"}{selectedSection ? ` · Section: ${selectedSection.id}` : ""}</div>
      </div>
      <button className="lighting-toggle" onClick={() => setNight(!night)}>{night ? "☀ Day" : "☾ Night"}</button>
    </div>
    <Canvas camera={{ position: [39, 31, 45], fov: 38 }} shadows dpr={[1, 1.35]} gl={{ antialias: true, powerPreference: "high-performance" }}><color attach="background" args={[night ? "#101c29" : "#91b9df"]} /><fog attach="fog" args={[night ? "#101c29" : "#91b9df", 65, 145]} /><StadiumLighting night={night} /><Suspense fallback={null}><StadiumModel /></Suspense><StadiumControls controlsRef={ref} cameraGoal={cameraGoal} /></Canvas>
  </>;
}
