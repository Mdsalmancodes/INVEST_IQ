"use client";

import { Environment } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { Suspense, useMemo, useRef } from "react";
import type * as THREE from "three";

import { usePrefersReducedMotion } from "../hooks/usePrefersReducedMotion";

/**
 * AnimatedBackground — cybernetic 3D backdrop with animated particle wave grid
 * in dark obsidian and cyan/teal, complementing the INVEST IQ MP4 visual identity.
 * Floating sphere orbs have been removed to eliminate clutter and maintain a
 * clean institutional aesthetic.
 */
function CyberWave({ reduceMotion }: { reduceMotion: boolean }) {
  const pointsRef = useRef<THREE.Points>(null);
  const rows = 36;
  const cols = 52;
  const count = rows * cols;

  const [positions, initialY] = useMemo(() => {
    const pos = new Float32Array(count * 3);
    const iniY = new Float32Array(count);
    let i = 0;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const x = (c - cols / 2) * 0.38;
        const z = (r - rows / 2) * 0.38 - 2.5;
        const y = Math.sin(x * 0.4) * Math.cos(z * 0.4) * 0.6 - 2.8;
        pos[i * 3] = x;
        pos[i * 3 + 1] = y;
        pos[i * 3 + 2] = z;
        iniY[i] = y;
        i++;
      }
    }
    return [pos, iniY];
  }, [rows, cols, count]);

  useFrame(({ clock }) => {
    if (reduceMotion || !pointsRef.current) return;
    const time = clock.getElapsedTime() * 0.7;
    const posAttr = pointsRef.current.geometry.attributes.position;
    if (!posAttr) return;
    const array = posAttr.array as Float32Array;

    for (let i = 0; i < count; i++) {
      const x = array[i * 3] ?? 0;
      const z = array[i * 3 + 2] ?? 0;
      const init = initialY[i] ?? 0;
      array[i * 3 + 1] =
        init + Math.sin(x * 0.35 + time) * Math.cos(z * 0.3 + time * 0.5) * 0.3;
    }
    posAttr.needsUpdate = true;
  });

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          args={[positions, 3]}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.06}
        color="#00F0FF"
        transparent
        opacity={0.45}
        sizeAttenuation
      />
    </points>
  );
}

export function AnimatedBackground() {
  const prefersReducedMotion = usePrefersReducedMotion();

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 -z-10 h-screen w-screen overflow-hidden"
    >
      <Canvas
        dpr={[1, 1.5]}
        camera={{ position: [0, 0, 7.5], fov: 50 }}
        gl={{ antialias: true, alpha: true }}
      >
        <Suspense fallback={null}>
          <ambientLight intensity={0.3} />
          <pointLight position={[6, 6, 4]} intensity={35} color="#00F0FF" />
          <pointLight position={[-6, -4, -2]} intensity={25} color="#00FFC2" />

          <CyberWave reduceMotion={prefersReducedMotion} />

          <Environment files="/assets/hdri/potsdamer_platz_1k.hdr" environmentIntensity={0.15} />
        </Suspense>
      </Canvas>
    </div>
  );
}

