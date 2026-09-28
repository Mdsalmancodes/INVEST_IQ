import { AuthCardContainer } from "../../features/auth/components/AuthCardContainer";
import { AuthVideoBackground } from "../../features/auth/components/AuthVideoBackground";

/**
 * (auth) route group layout — Document 2 §5.2.
 * Mounts the persistent cinematic /registerandsign.mp4 background video
 * and the floating glassmorphism AuthCardContainer.
 *
 * Persists continuously across route transitions (e.g. /login <-> /register),
 * ensuring the 3D environment never flickers, restarts, or unmounts.
 */
export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <main className="relative min-h-screen w-full overflow-x-hidden bg-transparent text-slate-100 antialiased selection:bg-cyan-500/30 selection:text-cyan-200">
      {/* 1. Continuous Background 3D Video & Cyber Overlays */}
      <AuthVideoBackground />

      {/* 2. Floating Glassmorphism Authentication Shell with Mouse Parallax */}
      <AuthCardContainer>{children}</AuthCardContainer>
    </main>
  );
}
