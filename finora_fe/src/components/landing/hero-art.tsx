"use client";

import Image from "next/image";
import { Sparkles } from "lucide-react";
import { LandingFloat } from "./landing-reveal";
import heroStyles from "./landing.module.css";
import sectionStyles from "./landing-sections.module.css";
import { MockHeroChatPhone, MockHeroHomePhone } from "./mock-screens";

export default function HeroArt() {
  return (
    <>
      <div className={heroStyles.heroOrbit} aria-hidden="true" />

      <div className={heroStyles.heroBackPhone}>
        <MockHeroChatPhone className={sectionStyles.heroMockPhone} />
      </div>

      <div className={heroStyles.heroFrontPhone}>
        <MockHeroHomePhone className={sectionStyles.heroMockPhone} />
      </div>

      <LandingFloat className={heroStyles.heroMoneyFloat} delay={0.2}>
        <small>TỔNG TÀI SẢN · MẪU</small>
        <b>24.580.000 ₫</b>
      </LandingFloat>

      <LandingFloat className={heroStyles.heroAIFloat} delay={0.8}>
        <Image
          src="/landing/mascots/nora.svg"
          alt="Linh vật Nora AI"
          width={50}
          height={50}
        />
        <div>
          <b>Nora AI</b>
          <span>Bạn luôn là người bấm xác nhận.</span>
        </div>
        <Sparkles size={16} color="#f6a637" aria-hidden="true" />
      </LandingFloat>

    </>
  );
}
