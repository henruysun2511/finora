"use client";

import { useEffect, useRef, useState, type CSSProperties } from "react";
import Image from "next/image";
import { motion, useReducedMotion } from "framer-motion";
import { Brain, Compass, MessageCircle, Sparkles } from "lucide-react";
import styles from "./mascot-showcase.module.css";
import { mascots } from "./mascot-data";

export default function MascotShowcase({
  activeIndex: controlledIndex,
  onSelectIndex,
}: {
  activeIndex?: number;
  onSelectIndex?: (index: number) => void;
} = {}) {
  const [internalIndex, setInternalIndex] = useState(3);
  const activeIndex = controlledIndex ?? internalIndex;
  const setActiveIndex = (index: number) => {
    setInternalIndex(index);
    onSelectIndex?.(index);
  };
  const railRef = useRef<HTMLDivElement>(null);
  const selectedRef = useRef<HTMLButtonElement>(null);
  const reducedMotion = useReducedMotion();
  const active = mascots[activeIndex];

  useEffect(() => {
    const rail = railRef.current;
    const selected = selectedRef.current;
    if (!rail || !selected || rail.scrollWidth <= rail.clientWidth) return;
    rail.scrollTo({ left: selected.offsetLeft - (rail.clientWidth - selected.offsetWidth) / 2, behavior: reducedMotion ? "auto" : "smooth" });
  }, [activeIndex, reducedMotion]);

  return <div className={styles.showcase}>
    <div className={styles.showcaseHeader}><span><Sparkles size={15} /> BẢY NGƯỜI BẠN ĐỒNG HÀNH</span><p>Chọn một linh vật để khám phá cá tính riêng.</p></div>
    <div className={styles.rail} ref={railRef} aria-label="Chọn linh vật Finora">
      {mascots.map((mascot, index) => <button
        key={mascot.id}
        ref={index === activeIndex ? selectedRef : undefined}
        type="button"
        className={`${styles.step} ${index === activeIndex ? styles.selected : ""}`}
        style={{ "--step-height": `${180 + index * 25}px` } as CSSProperties}
        aria-pressed={index === activeIndex}
        aria-label={`${mascot.name}, ${mascot.range}`}
        onClick={() => setActiveIndex(index)}
      >
        <span className={styles.avatar}><Image src={`/landing/mascots/${mascot.id}.svg`} alt="" width={110} height={132} /></span>
        <strong>{mascot.name}</strong><small>{mascot.range}</small>
      </button>)}
    </div>
    <p className={styles.swipeHint}>Vuốt ngang để khám phá các linh vật</p>
    <motion.div key={active.id} data-finora-reveal="" className={styles.profile} aria-live="polite" initial={reducedMotion ? false : { opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: reducedMotion ? 0 : 0.32 }} style={{ "--mascot-color": active.color } as CSSProperties}>
      <div className={styles.profileHero}>
        <div className={styles.profileAvatar}><Image src={`/landing/mascots/${active.id}.svg`} alt={`Linh vật ${active.name}`} width={150} height={180} /></div>
        <div className={styles.profileIntro}><span className={styles.profileEyebrow}>GẶP GỠ LINH VẬT CỦA BẠN</span><h3>{active.name}</h3><div className={styles.roleRow}><span>{active.role}</span><small>Tài sản ròng: {active.range}</small></div></div>
        <div className={styles.profileSpark}><Sparkles size={20} /></div>
      </div>
      <div className={styles.traits}>
        <div><span><Brain size={17} /> TÍNH CÁCH</span><p>{active.personality}</p></div>
        <div><span><Compass size={17} /> TRIẾT LÝ TÀI CHÍNH</span><p>{active.finance}</p></div>
        <div><span><MessageCircle size={17} /> CÁCH ĐỒNG HÀNH</span><p>{active.advice}</p></div>
      </div>
      <blockquote><span>“</span><p>{active.quote}</p></blockquote>
    </motion.div>
  </div>;
}
