import { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { sampleSeats } from "@/data/seats";
import { useStadiumStore } from "@/stores/useStadiumStore";

const standLength = 52;
const standDepth = 17;
export type SeatRecord = { id: string; stand: "North" | "South" | "East" | "West"; block: string; row: number; seat: number; position: [number, number, number]; rotation: number; available: boolean };

function Stand({ end = false, z = 0, x = 0 }: { end?: boolean; z?: number; x?: number }) {
  const count = end ? 12 * 28 : 12 * 42;
  const { positions, rotations, colors } = useMemo(() => {
    const positions = new Float32Array(count * 3);
    const rotations = new Float32Array(count);
    const colors = new Float32Array(count * 3);
    const palette = [new THREE.Color("#174e82"), new THREE.Color("#23689d"), new THREE.Color("#d8e7f5"), new THREE.Color("#123e6c"), new THREE.Color("#407daa")];
    let i = 0;
    for (let row = 0; row < 12; row++) {
      const t = row / 11;
      const distance = 13 + t * standDepth;
      const y = 2.1 + row * 0.72;
      const seats = end ? 28 : 42;
      for (let seat = 0; seat < seats; seat++) {
        const along = (seat / (seats - 1) - 0.5) * (end ? 27 : 48);
        const idx = i * 3;
        if (end) {
          positions[idx] = x + along;
          positions[idx + 1] = y;
          positions[idx + 2] = z + Math.sign(z || 1) * distance;
          rotations[i] = z < 0 ? 0 : Math.PI;
        } else {
          positions[idx] = x + Math.sign(x || 1) * distance;
          positions[idx + 1] = y;
          positions[idx + 2] = z + along;
          rotations[i] = x < 0 ? Math.PI / 2 : -Math.PI / 2;
        }
        const color = palette[(row * 17 + seat * 13 + Math.floor((seat + row) / 7)) % palette.length];
        colors[idx] = color.r; colors[idx + 1] = color.g; colors[idx + 2] = color.b;
        i++;
      }
    }
    return { positions, rotations, colors };
  }, [count, end, x, z]);
  const standId = end ? (z < 0 ? "North" : "South") : (x < 0 ? "West" : "East");

  return (
    <>
      <SeatInstances positions={positions} rotations={rotations} colors={colors} count={count} standId={standId} />
      {Array.from({ length: 12 }, (_, row) => {
        const d = 13 + (row / 11) * standDepth;
        const y = 1.8 + row * 0.72;
        return end ? <mesh key={row} position={[x, y - 0.24, z + Math.sign(z || 1) * d]}><boxGeometry args={[29, 0.18, 0.7]} /><meshStandardMaterial color={row % 3 === 0 ? "#8495a8" : "#485c72"} metalness={0.28} roughness={0.7} /></mesh>
          : <mesh key={row} position={[x + Math.sign(x || 1) * d, y - 0.24, z]}><boxGeometry args={[0.7, 0.18, 50]} /><meshStandardMaterial color={row % 3 === 0 ? "#8495a8" : "#485c72"} metalness={0.28} roughness={0.7} /></mesh>;
      })}
      {end ? <mesh position={[x, 5.8, z + Math.sign(z || 1) * 24]}><boxGeometry args={[32, 8, 4]} /><meshStandardMaterial color="#18293b" roughness={0.9} /></mesh>
        : <mesh position={[x + Math.sign(x || 1) * 24, 5.8, z]}><boxGeometry args={[4, 8, 56]} /><meshStandardMaterial color="#18293b" roughness={0.9} /></mesh>}
    </>
  );
}

function SeatInstances({ positions, rotations, colors, count, standId }: { positions: Float32Array; rotations: Float32Array; colors: Float32Array; count: number; standId: string }) {
  const instanceRef = useRef<THREE.InstancedMesh>(null);
  const selectedSeatId = useStadiumStore((state) => state.selectedSeatId);
  const selectSeat = useStadiumStore((state) => state.selectSeat);
  const seatsByInstance = useMemo(() => new Map(
    sampleSeats.filter((seat) => seat.standId === standId).map((seat) => [seat.geometryInstanceIndex, seat]),
  ), [standId]);
  const geometry = useMemo(() => new THREE.BoxGeometry(0.44, 0.35, 0.34), []);
  const material = useMemo(() => new THREE.MeshStandardMaterial({ roughness: 0.78 }), []);

  useEffect(() => {
    const instance = instanceRef.current;
    if (!instance) return;
    const dummy = new THREE.Object3D();
    for (let i = 0; i < count; i++) {
      dummy.position.set(positions[i * 3], positions[i * 3 + 1], positions[i * 3 + 2]);
      dummy.rotation.y = rotations[i];
      dummy.updateMatrix();
      instance.setMatrixAt(i, dummy.matrix);
    }
    instance.instanceMatrix.needsUpdate = true;
    instance.computeBoundingSphere();
  }, [count, positions, rotations]);

  useEffect(() => {
    const instance = instanceRef.current;
    if (!instance) return;
    for (let i = 0; i < count; i++) {
      const seat = seatsByInstance.get(i);
      const color = seat?.status === "unavailable"
        ? new THREE.Color("#8b929d")
        : seat?.id === selectedSeatId
          ? new THREE.Color("#155eef")
          : new THREE.Color(colors[i * 3], colors[i * 3 + 1], colors[i * 3 + 2]);
      instance.setColorAt(i, color);
    }
    if (instance.instanceColor) instance.instanceColor.needsUpdate = true;
  }, [colors, count, seatsByInstance, selectedSeatId]);

  return <instancedMesh
    ref={instanceRef}
    args={[geometry, material, count]}
    onClick={(event) => {
      event.stopPropagation();
      const instanceId = event.instanceId ?? event.intersections.find((hit) => hit.object === instanceRef.current)?.instanceId;
      if (instanceId === undefined) return;
      const seat = seatsByInstance.get(instanceId);
      if (seat) selectSeat(seat);
    }}
    onPointerOver={() => { document.body.style.cursor = "pointer"; }}
    onPointerOut={() => { document.body.style.cursor = ""; }}
  />;
}

function Goal({ z }: { z: number }) {
  const front = z < 0 ? -1 : 1;
  return (
    <group position={[0, 0.12, z]}>
      {[ -3.66, 3.66 ].map((x) => <mesh key={x} position={[x, 1.22, front * 0.82]}><cylinderGeometry args={[0.075, 0.075, 2.44, 8]} /><meshStandardMaterial color="#f7fbff" metalness={0.4} roughness={0.3} /></mesh>)}
      <mesh position={[0, 2.43, front * 0.82]}><boxGeometry args={[7.4, 0.12, 0.12]} /><meshStandardMaterial color="white" metalness={0.35} /></mesh>
      <mesh position={[0, 1.15, front * 2.35]}><boxGeometry args={[7.2, 2.2, 0.045]} /><meshBasicMaterial color="#dce7ee" wireframe transparent opacity={0.34} /></mesh>
      {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => <mesh key={`net-x-${i}`} position={[-3.6 + i * 0.9, 1.15, front * 2.34]}><boxGeometry args={[0.025, 2.15, 0.025]} /><meshBasicMaterial color="#e8f1f6" transparent opacity={0.48} /></mesh>)}
      {[0, 1, 2, 3].map((i) => <mesh key={`net-y-${i}`} position={[0, 0.2 + i * 0.63, front * 2.34]}><boxGeometry args={[7.2, 0.025, 0.025]} /><meshBasicMaterial color="#e8f1f6" transparent opacity={0.48} /></mesh>)}
    </group>
  );
}

export default function StadiumModel() {
  return (
    <group>
      <mesh position={[0, -0.5, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[160, 160]} /><meshStandardMaterial color="#111d2a" roughness={1} /></mesh>
      <mesh position={[0, -0.05, 0]} receiveShadow><boxGeometry args={[68, 0.55, 46]} /><meshStandardMaterial color="#293c4a" roughness={0.95} /></mesh>
      <mesh position={[0, 0.31, 0]} receiveShadow><boxGeometry args={[105, 0.1, 68]} /><meshStandardMaterial color="#5e6570" roughness={0.94} /></mesh>
      <mesh position={[0, 0.31, 0]} receiveShadow><boxGeometry args={[54, 0.12, 34]} /><meshStandardMaterial color="#458651" roughness={0.96} /></mesh>
      {Array.from({ length: 10 }, (_, i) => <mesh key={i} position={[0, 0.375, -15.3 + i * 3.4]}><boxGeometry args={[53.8, 0.012, 3.4]} /><meshStandardMaterial color={i % 2 ? "#4c9258" : "#43834e"} roughness={1} /></mesh>)}
      <mesh position={[0, 0.39, 0]}><boxGeometry args={[0.12, 0.015, 33.6]} /><meshBasicMaterial color="#eff7ec" /></mesh>
      <mesh position={[0, 0.4, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[4.8, 4.92, 64]} /><meshBasicMaterial color="#eff7ec" side={THREE.DoubleSide} /></mesh>
      <mesh position={[0, 0.4, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.18, 24]} /><meshBasicMaterial color="#eff7ec" side={THREE.DoubleSide} /></mesh>
      {[-1,1].map((s)=><group key={`markings-${s}`}>
        <mesh position={[s*25.8,0.4,0]}><boxGeometry args={[2.35,0.015,23.8]}/><meshBasicMaterial color="#eff7ec"/></mesh>
        <mesh position={[s*26.5,0.4,0]} rotation={[-Math.PI/2,0,0]}><ringGeometry args={[0.72,0.85,32]}/><meshBasicMaterial color="#eff7ec" side={THREE.DoubleSide}/></mesh>
      </group>)}
      {[-1, 1].map((s) => <group key={s}>
        <mesh position={[s * 20.5, 0.4, 0]}><boxGeometry args={[13, 0.015, 23.8]} /><meshBasicMaterial color="#eff7ec" wireframe /></mesh>
        <mesh position={[s * 25.8, 0.4, 0]}><boxGeometry args={[2.35, 0.015, 10.8]} /><meshBasicMaterial color="#eff7ec" wireframe /></mesh>
        <mesh position={[s * 26.5, 0.4, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.72, 0.85, 32]} /><meshBasicMaterial color="#eff7ec" side={THREE.DoubleSide} /></mesh>
      </group>)}
      <Goal z={-17.2} /><Goal z={17.2} />
      {[-1,1].map(s=><mesh key={`board-${s}`} position={[0,0.95,s*19.2]}><boxGeometry args={[53,0.82,0.28]}/><meshStandardMaterial color={s<0?"#155eef":"#17a879"} emissive={s<0?"#062d87":"#064d35"} emissiveIntensity={0.35} roughness={0.42}/></mesh>)}
      <Stand x={-1} /><Stand x={1} /><Stand end z={-1} /><Stand end z={1} />
      {[-1, 1].map((sx) => [-1, 1].map((sz) => <group key={`${sx}-${sz}`} position={[sx * 32, 0, sz * 24]}>
        <mesh position={[0, 14, 0]}><cylinderGeometry args={[0.42, 0.7, 28, 8]} /><meshStandardMaterial color="#647687" metalness={0.72} roughness={0.3} /></mesh>
        <mesh position={[0, 28.2, 0]}><boxGeometry args={[4.6, 0.5, 1.2]} /><meshStandardMaterial color="#d9efff" emissive="#b9e3ff" emissiveIntensity={3.8} /></mesh>
        <pointLight position={[0, 26, 0]} color="#d9efff" intensity={110} distance={40} />
      </group>))}
      {[-1, 1].map((s) => <group key={`roof-${s}`}>
        <mesh position={[0, 23, s * 28]}><boxGeometry args={[74, 1, 2.1]} /><meshStandardMaterial color="#354c61" metalness={0.64} roughness={0.38} /></mesh>
        <mesh position={[s * 36, 23, 0]}><boxGeometry args={[2.1, 1, 56]} /><meshStandardMaterial color="#354c61" metalness={0.64} roughness={0.38} /></mesh>
      </group>)}
      {[-1, 1].map((s) => <mesh key={`truss-${s}`} position={[s * 29, 22.1, 0]}><boxGeometry args={[0.42, 0.7, 52]} /><meshStandardMaterial color="#9aabba" metalness={0.72} roughness={0.34} /></mesh>)}
      {[-1, 1].map((s) => <mesh key={s} position={[s * 36.4, 12, 0]}><boxGeometry args={[0.45, 23, 0.45]} /><meshStandardMaterial color="#637689" metalness={0.7} /></mesh>)}
    </group>
  );
}
