import React, { useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Float, Sphere, MeshDistortMaterial } from '@react-three/drei';
import * as THREE from 'three';

interface OrbProps {
  isSpeaking?: boolean;
  isListening?: boolean;
}

const AnimatedCore: React.FC<OrbProps> = ({ isSpeaking = false, isListening = false }) => {
  const meshRef = useRef<THREE.Mesh>(null);
  const wireframeRef = useRef<THREE.Mesh>(null);
  const outerGlowRef = useRef<THREE.Mesh>(null);

  useFrame((state) => {
    const t = state.clock.getElapsedTime();

    if (meshRef.current) {
      meshRef.current.rotation.x = t * 0.25;
      meshRef.current.rotation.y = t * 0.35;
      const targetScale = isSpeaking ? 1.15 + Math.sin(t * 8) * 0.08 : isListening ? 1.08 + Math.sin(t * 4) * 0.04 : 1.0;
      meshRef.current.scale.lerp(new THREE.Vector3(targetScale, targetScale, targetScale), 0.1);
    }

    if (wireframeRef.current) {
      wireframeRef.current.rotation.x = -t * 0.15;
      wireframeRef.current.rotation.y = t * 0.2;
    }

    if (outerGlowRef.current) {
      outerGlowRef.current.rotation.z = t * 0.1;
    }
  });

  return (
    <group>
      {/* Central Glowing AI Nucleus with subtle organic distortion */}
      <Sphere ref={meshRef} args={[1.35, 64, 64]}>
        <MeshDistortMaterial
          color={isSpeaking ? "#9B8CFF" : isListening ? "#7189FF" : "#5d77fa"}
          attach="material"
          distort={isSpeaking ? 0.45 : isListening ? 0.35 : 0.22}
          speed={isSpeaking ? 3.5 : 1.8}
          roughness={0.2}
          metalness={0.65}
          emissive={new THREE.Color(isSpeaking ? 0x9B8CFF : 0x7189FF)}
          emissiveIntensity={isSpeaking ? 0.55 : 0.35}
          wireframe={false}
        />
      </Sphere>

      {/* Geometric Outer Wireframe Aura */}
      <Sphere ref={wireframeRef} args={[1.75, 24, 24]}>
        <meshStandardMaterial
          color="#9B8CFF"
          wireframe
          transparent
          opacity={0.16}
        />
      </Sphere>

      {/* Halo Shell */}
      <Sphere ref={outerGlowRef} args={[2.0, 16, 16]}>
        <meshStandardMaterial
          color="#7189FF"
          wireframe
          transparent
          opacity={0.06}
        />
      </Sphere>
    </group>
  );
};

// Subtle ambient particle field
const ParticleField: React.FC = () => {
  const pointsRef = useRef<THREE.Points>(null);
  const particleCount = 120;

  const [positions] = React.useState(() => {
    const pos = new Float32Array(particleCount * 3);
    for (let i = 0; i < particleCount; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 8;
      pos[i * 3 + 1] = (Math.random() - 0.5) * 8;
      pos[i * 3 + 2] = (Math.random() - 0.5) * 8;
    }
    return pos;
  });

  useFrame((state) => {
    if (pointsRef.current) {
      pointsRef.current.rotation.y = state.clock.getElapsedTime() * 0.04;
    }
  });

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={positions.length / 3}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.035}
        color="#7189FF"
        transparent
        opacity={0.6}
        sizeAttenuation
      />
    </points>
  );
};

export const AIOrb: React.FC<OrbProps> = ({ isSpeaking = false, isListening = false }) => {
  return (
    <div className="w-full h-full min-h-[340px] relative select-none">
      <Canvas
        camera={{ position: [0, 0, 4.5], fov: 45 }}
        gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
        style={{ pointerEvents: 'none' }}
      >
        <ambientLight intensity={0.7} />
        <directionalLight position={[5, 5, 5]} intensity={1.2} color="#F5F6FA" />
        <pointLight position={[-4, -2, -2]} intensity={1.5} color="#9B8CFF" />
        <pointLight position={[3, 3, 2]} intensity={1.5} color="#7189FF" />

        <Float speed={2} rotationIntensity={0.5} floatIntensity={0.6}>
          <AnimatedCore isSpeaking={isSpeaking} isListening={isListening} />
          <ParticleField />
        </Float>
      </Canvas>
    </div>
  );
};

export default AIOrb;
