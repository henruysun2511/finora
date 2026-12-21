"use client";

import Image from "next/image";
import { Maximize2 } from "lucide-react";
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import LandingReveal from "./landing-reveal";
import styles from "./landing-sections.module.css";

interface LightboxState {
  src: string;
  alt: string;
  caption: string;
}

const LightboxContext = createContext<{
  openLightbox: (item: LightboxState) => void;
} | null>(null);

export function LandingLightboxProvider({ children }: { children: ReactNode }) {
  const [active, setActive] = useState<LightboxState | null>(null);

  const close = useCallback(() => setActive(null), []);

  useEffect(() => {
    if (!active) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") close();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [active, close]);

  return (
    <LightboxContext.Provider value={{ openLightbox: setActive }}>
      {children}
      {active && (
        <div
          className={styles.modalBackdrop}
          role="dialog"
          aria-modal="true"
          aria-label={active.caption}
          onClick={(event) => {
            if (event.target === event.currentTarget) close();
          }}
        >
          <div className={styles.modalCard}>
            <div className={styles.modalHead}>
              <span>{active.caption}</span>
              <button
                type="button"
                className={styles.modalClose}
                onClick={close}
                aria-label="Đóng ảnh"
              >
                Đóng ✕
              </button>
            </div>
            <div className={styles.modalImgWrap}>
              <img src={active.src} alt={active.alt} />
            </div>
          </div>
        </div>
      )}
    </LightboxContext.Provider>
  );
}

export function useLandingLightbox() {
  return useContext(LightboxContext);
}

export function SectionHeading({
  tag,
  title,
  accent,
  description,
  centered = false,
}: {
  tag: string;
  title: string;
  accent?: string;
  description?: string;
  centered?: boolean;
}) {
  return (
    <LandingReveal className={centered ? styles.sectionHeadCentered : styles.sectionHead}>
      <div className={styles.tag}>{tag}</div>
      <h2>
        {title}
        {accent && (
          <>
            {" "}
            <span className={styles.accent}>{accent}</span>
          </>
        )}
      </h2>
      {description && <p>{description}</p>}
    </LandingReveal>
  );
}

export function CheckList({ items }: { items: readonly string[] }) {
  return (
    <ul className={styles.checks}>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export function PhoneFrame({
  src,
  alt,
  caption,
  className,
  priority = false,
}: {
  src: string;
  alt: string;
  caption?: string;
  className?: string;
  priority?: boolean;
}) {
  const lightbox = useLandingLightbox();
  const label = caption ?? alt;

  return (
    <button
      type="button"
      className={`${styles.phone} ${className ?? ""}`}
      aria-label={`Xem ảnh phóng to: ${label}`}
      onClick={() => lightbox?.openLightbox({ src, alt, caption: label })}
    >
      <Image src={src} alt={alt} width={860} height={1864} priority={priority} />
      <span className={styles.zoomHint} aria-hidden="true">
        <Maximize2 size={11} /> Xem rõ
      </span>
    </button>
  );
}

export function MascotPortrait({
  id = "ruby",
  alt = "Ruby, linh vật của Finora",
  size = 180,
  className,
}: {
  id?: "ash" | "penny" | "sage" | "nora" | "jade" | "ruby" | "bellingham";
  alt?: string;
  size?: number;
  className?: string;
}) {
  return (
    <Image
      src={`/landing/mascots/${id}.svg`}
      alt={alt}
      width={size}
      height={Math.round(size * 1.15)}
      className={className}
      style={{ objectFit: "contain" }}
    />
  );
}
