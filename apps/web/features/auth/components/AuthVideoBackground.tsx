"use client";

import { useEffect, useRef, useState } from "react";

/**
 * AuthVideoBackground — Premium cinematic 3D background for INVEST IQ authentication.
 * Uses /registerandsign.mp4 with layered cybernetic vignette, cyan atmospheric wash,
 * and high-contrast ambient darkening to ensure the glass card is crisp and readable
 * while preserving full visibility of the 3D command center environment.
 */
export function AuthVideoBackground() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isVideoLoaded, setIsVideoLoaded] = useState(false);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    // Ensure video is playing automatically and muted
    video.muted = true;
    const playPromise = video.play();
    if (playPromise !== undefined) {
      playPromise.catch(() => {
        const handleInteraction = () => {
          video.play().catch(() => {});
          window.removeEventListener("click", handleInteraction);
          window.removeEventListener("touchstart", handleInteraction);
        };
        window.addEventListener("click", handleInteraction, { once: true });
        window.addEventListener("touchstart", handleInteraction, { once: true });
      });
    }
  }, []);

  return (
    <div
      className="fixed inset-0 overflow-hidden pointer-events-none select-none z-0"
      aria-hidden="true"
    >
      {/* 1. Cinematic 3D Video Layer */}
      <video
        ref={videoRef}
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        onLoadedData={() => setIsVideoLoaded(true)}
        className={`absolute inset-0 h-full w-full object-cover transition-opacity duration-1000 ${
          isVideoLoaded ? "opacity-100" : "opacity-90"
        }`}
      >
        <source src="/registerandsign.mp4" type="video/mp4" />
      </video>

      {/* 2. Subtle Dark Overlay (Keeps 3D environment crisp and visible) */}
      <div className="absolute inset-0 bg-[#02070D]/25" />

      {/* 3. Cinematic Cyber Vignette (Gently frames the central holographic area) */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse at center, rgba(2, 7, 13, 0.05) 0%, rgba(2, 7, 13, 0.45) 75%, rgba(2, 7, 13, 0.8) 100%)",
        }}
      />

      {/* 4. Subtle Electric Cyan Atmospheric Glow */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(circle at 50% 15%, rgba(0, 240, 255, 0.08), transparent 60%), radial-gradient(circle at 80% 85%, rgba(0, 255, 194, 0.05), transparent 50%)",
        }}
      />
    </div>
  );
}
