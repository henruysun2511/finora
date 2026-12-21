import type { Metadata } from "next";
import Image from "next/image";
import { ArrowRight, Sparkles } from "lucide-react";
import styles from "./landing.module.css";
import LandingMobileNav from "./landing-mobile-nav";
import LandingReveal from "./landing-reveal";
import FunctionPanels from "./function-panels";
import HeroArt from "@/components/landing/hero-art";
import { AiSections } from "@/components/landing/ai-sections";
import MascotsSection from "@/components/landing/mascots-section";
import { FinanceSections } from "@/components/landing/finance-sections";
import { LandingFooter, ReportsSection, SettingsAndLineupSection, SocialSection } from "@/components/landing/reports-social-footer";
import ScreensShowcaseSection from "@/components/landing/screens-showcase-section";
import { LandingLightboxProvider } from "@/components/landing/landing-primitives";
import sectionStyles from "@/components/landing/landing-sections.module.css";

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || "https://finora-snowy-seven.vercel.app"),
  title: "Finora — Tài chính rõ ràng, cuộc sống nhẹ nhàng",
  description: "Quản lý ví, thu chi, ngân sách, chia tiền và khám phá trợ lý AI đồng hành cùng tài chính của bạn với Finora.",
  applicationName: "Finora",
  icons: {
    icon: [{ url: "/landing/icon-512.png", sizes: "512x512", type: "image/png" }],
    apple: [{ url: "/apple-icon.png", sizes: "180x180", type: "image/png" }],
  },
  alternates: { canonical: "/" },
  openGraph: {
    type: "website",
    locale: "vi_VN",
    siteName: "Finora",
    title: "Finora — Tài chính rõ ràng, cuộc sống nhẹ nhàng",
    description: "Một không gian cho ví tiền, kế hoạch tài chính và trợ lý AI đồng hành cùng bạn.",
    images: [{ url: "/landing/social-card.png", width: 1200, height: 630, alt: "Finora — Hiểu đồng tiền. Yên tâm sống." }],
  },
  twitter: { card: "summary_large_image", title: "Finora — Tài chính rõ ràng, cuộc sống nhẹ nhàng", description: "Quản lý tài chính cá nhân cùng trợ lý AI Finora.", images: ["/landing/social-card.png"] },
};

function SectionHeading({ eyebrow, title, children }: { eyebrow: string; title: string; children?: React.ReactNode }) {
  return <LandingReveal className={styles.sectionHeading}><span className={styles.eyebrow}>{eyebrow}</span><h2>{title}</h2>{children && <p>{children}</p>}</LandingReveal>;
}

export default function LandingPage() {
  return <div className={styles.landing}>
    <noscript><style>{"[data-finora-reveal]{opacity:1!important;transform:none!important}"}</style></noscript>
    <a href="#noi-dung" className={styles.skip}>Đến nội dung chính</a>
    <header className={styles.header}>
      <div className={styles.headerInner}>
        <a href="#dau-trang" className={styles.brand} aria-label="Finora - về đầu trang"><Image src="/landing/icon-512.png" alt="" width={34} height={34} /><span>fin<span>ora</span></span></a>
        <nav aria-label="Điều hướng chính" className={styles.desktopNav}><a href="#ai">Trợ lý AI</a><a href="#mascots">Linh vật</a><a href="#finance">Tài chính</a><a href="#reports">Báo cáo</a><a href="#social">Cộng đồng</a></nav>
        <div className={styles.headerActions}><a href="#text-ai" className={styles.headerButton} aria-label="Dùng thử miễn phí"><span className={styles.headerButtonFull}>Dùng thử miễn phí</span><span className={styles.headerButtonCompact}>Miễn phí</span></a></div>
        <LandingMobileNav />
      </div>
    </header>

    <main id="noi-dung">
      <section className={styles.hero} id="dau-trang">
        <div className={styles.heroGlow} aria-hidden="true" />
        <div className={`${styles.wrap} ${styles.heroGrid}`}>
          <LandingReveal className={styles.heroCopy} direction="left">
            <div className={styles.heroTag}>Quản lý tài chính cá nhân có AI</div>
            <h1>Nói một câu,<br />tiền tự <em>vào sổ</em></h1>
            <p className={styles.heroLead}>Gõ, nói hoặc chụp hóa đơn. Finora hiểu bạn vừa tiêu gì, soạn sẵn giao dịch và chờ bạn xác nhận. Ví, ngân sách, sổ nợ và chia tiền nhóm nằm chung một chỗ.</p>
            <div className={styles.heroButtons}><a href="#text-ai" className={styles.buttonPrimary}>Khám phá Finora <ArrowRight size={18} /></a><a href="#ai" className={styles.buttonGhost}><Sparkles size={17} /> Gặp trợ lý AI</a></div>
          </LandingReveal>
          <LandingReveal className={styles.heroVisual} delay={0.12} direction="right">
            <HeroArt />
          </LandingReveal>
        </div>
      </section>

      <section className={`${styles.section} ${styles.overview}`} id="kham-pha">
        <div className={styles.wrap}>
          <div className={styles.introRow}>
            <SectionHeading eyebrow="MỌI THỨ Ở ĐÚNG CHỖ" title="Một ứng dụng. Nhiều điều nhẹ nhàng hơn.">
              Từ ghi chép mỗi ngày đến những kế hoạch chung, Finora kết nối mọi phần trong bức tranh tài chính của bạn.
            </SectionHeading>
          </div>
          <LandingReveal delay={0.08}><FunctionPanels /></LandingReveal>
        </div>
      </section>
      <LandingLightboxProvider>
        <div className={sectionStyles.sectionsRoot}>
          <AiSections />
          <MascotsSection />
          <FinanceSections />
          <ReportsSection />
          <SocialSection />
          <ScreensShowcaseSection />
          <SettingsAndLineupSection />
          <LandingFooter />
        </div>
      </LandingLightboxProvider>
    </main>
  </div>;
}
