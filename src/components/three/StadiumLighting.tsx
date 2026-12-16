export default function StadiumLighting({ night = true }: { night?: boolean }) {
  return (
    <>
      <ambientLight intensity={night ? 0.55 : 1.1} />
      <hemisphereLight args={[night ? "#dceeff" : "#eaf5ff", "#16251c", night ? 1 : 1.5]} />
      <directionalLight position={[-18, 28, 16]} intensity={night ? 1.5 : 3.2} color={night ? "#c9ddff" : "#fff0d2"} castShadow shadow-mapSize={[2048, 2048]} />
      <pointLight position={[0, 18, 0]} intensity={night ? 48 : 8} distance={55} color="#d9edff" />
      <pointLight position={[-31, 12, -24]} intensity={75} distance={55} color="#d9edff" />
      <pointLight position={[31, 12, -24]} intensity={75} distance={55} color="#d9edff" />
      <pointLight position={[-31, 12, 24]} intensity={75} distance={55} color="#d9edff" />
      <pointLight position={[31, 12, 24]} intensity={75} distance={55} color="#d9edff" />
    </>
  );
}
