"use client";

import Image from "next/image";
import { useState, type CSSProperties } from "react";
import LandingReveal from "./landing-reveal";
import { mascots } from "./mascot-data";
import { MASCOT_SAMPLE_BALANCES } from "./landing-data";
import { SectionHeading } from "./landing-primitives";
import styles from "./landing-sections.module.css";
import mascotStyles from "./mascot-evolution.module.css";

const descriptions = [
  "Thận trọng, chú ý đến các khoản phải trả và giúp bạn theo dõi chi tiêu cần thiết.",
  "Chu đáo, thích tìm giá trị trong từng khoản chi và ghi nhận các bước tiến nhỏ.",
  "Kiên trì, hướng tới xây dựng thói quen và theo dõi mục tiêu dài hạn.",
  "Cân bằng, thân thiện, giúp bạn nhìn lại thói quen tài chính bằng dữ liệu.",
  "Điềm tĩnh, có tư duy chiến lược và chú trọng kế hoạch tài chính.",
  "Tự tin, cá tính, khuyến khích cân bằng giữa tận hưởng và lập kế hoạch.",
  "Quyết đoán, hướng đến bức tranh tổng thể và quản lý tài sản rõ ràng.",
];

export default function MascotsSection() {
  const [tierIndex, setTierIndex] = useState(3);
  const active = mascots[tierIndex];
  const balance = new Intl.NumberFormat("vi-VN").format(MASCOT_SAMPLE_BALANCES[tierIndex]);

  return (
    <section className={styles.mascotSection} id="mascots">
      <div className={styles.wrap}>
        <SectionHeading tag="AI Mascot · Tiến hóa" title="7 người bạn," accent="7 cá tính." description="Mỗi linh vật đại diện cho một giai đoạn tài chính. Khám phá tính cách và quá trình tiến hóa dựa trên tài sản ròng." />
        <LandingReveal>
          <div className={mascotStyles.gallery} aria-label="Chọn linh vật Finora">
            {mascots.map((mascot, index) => (
              <button key={mascot.id} type="button" className={`${mascotStyles.card} ${index === tierIndex ? mascotStyles.active : ""}`} style={{ "--mascot-color": mascot.color } as CSSProperties} aria-pressed={index === tierIndex} onClick={() => setTierIndex(index)}>
                <Image src={`/landing/mascots/${mascot.id}.svg`} alt="" width={145} height={145} />
                <strong>{mascot.name}</strong><small>{mascot.range}</small>
              </button>
            ))}
          </div>
          <div className={mascotStyles.detail} aria-live="polite">
            <Image className={mascotStyles.portrait} src={`/landing/mascots/${active.id}.svg`} alt={`Linh vật ${active.name}`} width={170} height={200} />
            <div className={mascotStyles.intro}>
              <h3>{active.name} · {active.role}</h3>
              <p>{descriptions[tierIndex]}</p>
              <span className={mascotStyles.tier}>{active.range}</span>
            </div>
            <div className={mascotStyles.evolution}>
              <label htmlFor="tier-slider">Mô phỏng tiến hóa theo tài sản ròng</label>
              <output htmlFor="tier-slider">{balance} ₫</output>
              <input id="tier-slider" type="range" min={0} max={mascots.length - 1} step={1} value={tierIndex} onChange={(event) => setTierIndex(Number(event.target.value))} />
              <p>Chọn mốc tài sản mẫu hoặc bấm vào mascot để xem thông tin.</p>
            </div>
            <div className={mascotStyles.traits}>
              {[["TÍNH CÁCH", active.personality], ["TRIẾT LÝ TÀI CHÍNH", active.finance], ["CÁCH ĐỒNG HÀNH", active.advice]].map(([label, description]) => <article key={label}><strong>{label}</strong><p>{description}</p></article>)}
              <blockquote>“{active.quote}”</blockquote>
            </div>
          </div>
        </LandingReveal>
      </div>
    </section>
  );
}
