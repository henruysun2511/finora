"use client";

import Image from "next/image";
import LandingReveal from "./landing-reveal";
import { REAL_SCREENS, SCREEN_COLUMNS } from "./landing-data";
import { SectionHeading, useLandingLightbox } from "./landing-primitives";
import styles from "./landing-sections.module.css";

export default function ScreensShowcaseSection() {
  const lightbox = useLandingLightbox();

  return (
    <section className={`${styles.sectionSoft} ${styles.screensSection}`} id="money-plans">
      <div className={styles.wrap}>
        <SectionHeading
          tag="FINORA · DÒNG TIỀN & KẾ HOẠCH"
          title="Tiền của bạn."
          accent="Kế hoạch của bạn."
          description="Khám phá cách Ruby tiếp nhận hóa đơn, trả lời bằng biểu đồ và hỗ trợ các hoạt động tài chính, bên cạnh những phân hệ cốt lõi."
          centered
        />

        <LandingReveal className={styles.screenGrid}>
          {SCREEN_COLUMNS.map((group, columnIndex) => (
            <div key={columnIndex} className={styles.screenColumn}>
              {group.map((imageName) => {
                const screen = REAL_SCREENS.find((item) => item.image === imageName);
                if (!screen) return null;
                const src = `/landing/${screen.image}`;

                return (
                  <article key={screen.image} className={styles.screenCard}>
                    <div className={styles.screenPreview}>
                      <button
                        type="button"
                        className={styles.screenPreviewBtn}
                        aria-label={`Xem ảnh gốc ${screen.title}`}
                        onClick={() =>
                          lightbox?.openLightbox({
                            src,
                            alt: `Màn hình Finora: ${screen.title}`,
                            caption: `${screen.category} — ${screen.title}`,
                          })
                        }
                      >
                        <Image
                          src={src}
                          alt={`Màn hình Finora: ${screen.title}`}
                          width={860}
                          height={1864}
                        />
                        <span>Xem ảnh gốc ↗</span>
                      </button>
                    </div>
                    <div className={styles.screenCaption}>
                      <small>{screen.category}</small>
                      <h3>{screen.title}</h3>
                      <p>{screen.description}</p>
                    </div>
                  </article>
                );
              })}
            </div>
          ))}
        </LandingReveal>
      </div>
    </section>
  );
}
