export default function StadiumLighting() {
  return (
    <>
      <ambientLight intensity={1.05} />
      <hemisphereLight args={["#dceeff", "#16251c", 1.5]} />
      <directionalLight position={[-18, 28, 16]} intensity={2.6} castShadow shadow-mapSize={[2048, 2048]} />
      <pointLight position={[0, 18, 0]} intensity={48} distance={55} color="#d9edff" />
      <pointLight position={[-31, 12, -24]} intensity={75} distance={55} color="#d9edff" />
      <pointLight position={[31, 12, -24]} intensity={75} distance={55} color="#d9edff" />
      <pointLight position={[-31, 12, 24]} intensity={75} distance={55} color="#d9edff" />
      <pointLight position={[31, 12, 24]} intensity={75} distance={55} color="#d9edff" />
    </>
  );
}
