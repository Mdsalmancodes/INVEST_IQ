"use client";

import { motion } from "motion/react";
import { Moon, Sun } from "lucide-react";
import React, { useEffect, useState } from "react";
import { useTheme } from "./ThemeContext";

export interface ThemeToggleProps {
  className?: string;
  size?: "sm" | "md";
}

export function ThemeToggle({ className = "", size = "md" }: ThemeToggleProps) {
  const { theme, isDark, toggleTheme, mounted } = useTheme();
  const [hasMounted, setHasMounted] = useState(false);

  useEffect(() => {
    setHasMounted(true);
  }, []);

  // Before hydration, default to dark to match the SSR server class
  const activeIsDark = hasMounted && mounted ? isDark : true;
  const currentTheme = activeIsDark ? "dark" : "light";
  const tooltipText = activeIsDark ? "Switch to Light Mode" : "Switch to Dark Mode";

  const sizeClasses =
    size === "sm" ? "h-8 w-8 rounded-lg" : "h-9 w-9 rounded-lg";

  return (
    <button
      type="button"
      id="theme-toggle-btn"
      onClick={toggleTheme}
      aria-label={tooltipText}
      title={tooltipText}
      className={`relative flex items-center justify-center transition-all duration-300 outline-none focus-visible:ring-2 focus-visible:ring-cyan-500/50 ${sizeClasses} ${
        activeIsDark
          ? "border border-cyan-500/20 bg-[#061521]/80 text-cyan-300 shadow-[0_0_12px_rgba(0,240,255,0.15)] hover:border-cyan-400 hover:bg-cyan-500/15 hover:shadow-[0_0_18px_rgba(0,240,255,0.35)]"
          : "border border-slate-200 bg-white/90 text-cyan-700 shadow-sm hover:border-cyan-500/40 hover:bg-cyan-50 hover:text-cyan-800 hover:shadow-md"
      } ${className}`}
    >
      <motion.div
        key={currentTheme}
        initial={{ rotate: -90, scale: 0.6, opacity: 0 }}
        animate={{ rotate: 0, scale: 1, opacity: 1 }}
        exit={{ rotate: 90, scale: 0.6, opacity: 0 }}
        transition={{ duration: 0.22, ease: "easeOut" }}
        className="flex items-center justify-center"
      >
        {activeIsDark ? (
          <Moon className="h-4 w-4 transition-transform hover:-rotate-12" />
        ) : (
          <Sun className="h-4 w-4 text-amber-500 transition-transform hover:rotate-45" />
        )}
      </motion.div>
    </button>
  );
}

