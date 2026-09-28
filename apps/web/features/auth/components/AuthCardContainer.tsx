"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef } from "react";

interface AuthCardContainerProps {
  children: React.ReactNode;
}

/**
 * AuthCardContainer — The physical glassmorphism command panel for INVEST IQ.
 * Floating in the empty central holographic volume with subtle mouse parallax
 * (max ±5px X/Y), realistic glass highlights, and authentic INVEST IQ branding.
 */
export function AuthCardContainer({ children }: AuthCardContainerProps) {
  const cardRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Check preferences and device type
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const isTouch = window.matchMedia("(pointer: coarse)").matches;
    if (prefersReducedMotion || isTouch) return;

    let rafId: number | null = null;
    let targetX = 0;
    let targetY = 0;
    let currentX = 0;
    let currentY = 0;

    const handleMouseMove = (e: MouseEvent) => {
      const { innerWidth, innerHeight } = window;
      const centerX = innerWidth / 2;
      const centerY = innerHeight / 2;
      // Max displacement ±5px
      targetX = ((e.clientX - centerX) / centerX) * 5;
      targetY = ((e.clientY - centerY) / centerY) * 5;

      if (!rafId) {
        rafId = requestAnimationFrame(updateTransform);
      }
    };

    const updateTransform = () => {
      currentX += (targetX - currentX) * 0.12;
      currentY += (targetY - currentY) * 0.12;

      if (cardRef.current) {
        // Direct DOM update avoids React re-renders while typing
        cardRef.current.style.transform = `translate3d(${currentX.toFixed(2)}px, ${currentY.toFixed(2)}px, 0px) rotateY(${(currentX * 0.18).toFixed(2)}deg) rotateX(${(-currentY * 0.18).toFixed(2)}deg)`;
      }

      if (Math.abs(targetX - currentX) > 0.04 || Math.abs(targetY - currentY) > 0.04) {
        rafId = requestAnimationFrame(updateTransform);
      } else {
        rafId = null;
      }
    };

    window.addEventListener("mousemove", handleMouseMove, { passive: true });
    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, []);

  return (
    <div className="relative z-10 flex min-h-screen w-full items-center justify-center px-4 py-8 sm:py-12">
      {/* Centered Glassmorphism Card */}
      <div
        ref={cardRef}
        style={{ willChange: "transform" }}
        className="group relative w-full max-w-[460px] rounded-2xl border border-cyan-500/25 bg-[#061521]/75 p-6 sm:p-8 backdrop-blur-2xl shadow-[0_16px_50px_rgba(0,0,0,0.75),0_0_35px_rgba(0,240,255,0.08)] transition-all duration-300 hover:border-cyan-400/40 hover:shadow-[0_20px_60px_rgba(0,0,0,0.8),0_0_45px_rgba(0,240,255,0.12)] overflow-hidden"
      >
        {/* Top Glass Edge Specular Reflection */}
        <div className="pointer-events-none absolute inset-x-0 top-0 h-[1px] bg-gradient-to-r from-transparent via-cyan-300/50 to-transparent" />
        
        {/* Top Ambient Glow Bulb */}
        <div className="pointer-events-none absolute -top-20 left-1/2 -translate-x-1/2 h-32 w-64 rounded-full bg-cyan-400/10 blur-3xl" />

        {/* Thin Inner Highlight Border */}
        <div className="pointer-events-none absolute inset-0 rounded-2xl border border-white/[0.07]" />

        {/* Top Brand Block */}
        <div className="mb-6 flex flex-col items-center text-center">
          <Link
            href="/"
            className="group/brand flex flex-col items-center gap-3 focus-visible:outline-none"
            tabIndex={0}
            aria-label="INVEST IQ Home"
          >
            {/* 3D INVEST IQ Logo Icon */}
            <div className="relative flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-400/35 bg-[#030d17]/85 p-2 shadow-[0_0_25px_rgba(0,240,255,0.25)] transition-all duration-300 group-hover/brand:border-cyan-300 group-hover/brand:shadow-[0_0_35px_rgba(0,240,255,0.45)] group-hover/brand:scale-105">
              <Image
                src="/invest-iq-logo.png"
                alt="INVEST IQ Logo"
                width={48}
                height={48}
                className="object-contain"
                priority
              />
            </div>

            {/* Brand Title & Tagline */}
            <div className="flex flex-col items-center gap-1">
              <span className="text-xl font-extrabold tracking-wider text-white">
                INVEST <span className="text-cyan-400 drop-shadow-[0_0_12px_rgba(0,240,255,0.5)] font-black">IQ</span>
              </span>
              <span className="text-[10px] font-mono tracking-[0.25em] text-cyan-300/75 uppercase">
                Smart Insights — Brighter Investments
              </span>
            </div>
          </Link>
        </div>

        {/* Auth Page Content Slot */}
        <div className="relative z-10 w-full">{children}</div>
      </div>
    </div>
  );
}
