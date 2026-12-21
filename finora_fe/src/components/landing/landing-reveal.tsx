"use client";

import { motion, useReducedMotion } from "framer-motion";
import type { ReactNode } from "react";

export default function LandingReveal({ children, className, delay = 0, direction = "up" }: { children: ReactNode; className?: string; delay?: number; direction?: "up" | "left" | "right" }) {
  const reducedMotion = useReducedMotion();

  return <motion.div
    data-finora-reveal=""
    className={className}
    initial={reducedMotion ? false : { opacity: 0, x: direction === "left" ? -48 : direction === "right" ? 48 : 0, y: direction === "up" ? 48 : 18, scale: 0.96 }}
    animate={reducedMotion ? { opacity: 1, x: 0, y: 0, scale: 1 } : undefined}
    whileInView={{ opacity: 1, x: 0, y: 0, scale: 1 }}
    viewport={{ once: false, amount: 0.12 }}
    transition={reducedMotion ? { duration: 0 } : { duration: 0.85, delay, ease: [0.16, 1, 0.3, 1] }}
  >{children}</motion.div>;
}

export function LandingFloat({ children, className, delay = 0 }: { children: ReactNode; className?: string; delay?: number }) {
  const reducedMotion = useReducedMotion();

  return <motion.div className={className} animate={reducedMotion ? undefined : { y: [0, -10, 0] }} transition={{ duration: 4.2, repeat: Infinity, ease: "easeInOut", delay }}>{children}</motion.div>;
}
