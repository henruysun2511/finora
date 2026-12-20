"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { animate, motionValue } from "framer-motion";
import { mascots } from "./mascot-data";

function updateAIContent(content: Document) {
  const sections = content.querySelectorAll("#text-ai, #image-ai, #voice-ai, #chart-ai, #advice");
  for (const section of sections) {
    const walker = content.createTreeWalker(section, content.defaultView?.NodeFilter.SHOW_TEXT ?? 4);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      node.nodeValue = node.nodeValue?.replace(/\bNora\b/g, "Ruby").replace(/\bNORA\b/g, "RUBY") ?? null;
    }

    for (const element of section.querySelectorAll("[aria-label], [alt], [title]")) {
      for (const attribute of ["aria-label", "alt", "title"]) {
        const value = element.getAttribute(attribute);
        if (value) element.setAttribute(attribute, value.replace(/\bNora\b/g, "Ruby").replace(/\bNORA\b/g, "RUBY"));
      }
    }
  }

  const avatars = content.querySelectorAll<SVGElement>(
    "#text-ai .avatar svg, #image-ai .u-av, #voice-ai .u-av, #chart-ai .u-av, #advice .mascot-stage svg, #advice .card svg",
  );
  for (const avatar of avatars) {
    const style = content.defaultView?.getComputedStyle(avatar);
    const image = content.createElement("img");
    image.src = "/landing/mascots/ruby.svg";
    image.alt = "Ruby, linh vật của Finora";
    image.className = avatar.getAttribute("class") ?? "ruby-avatar";
    if (style) {
      image.style.width = style.width;
      image.style.height = style.height;
      image.style.maxWidth = style.maxWidth;
      image.style.maxHeight = style.maxHeight;
      image.style.display = style.display;
      image.style.margin = style.margin;
      image.style.borderRadius = style.borderRadius;
    }
    image.style.objectFit = "contain";
    avatar.replaceWith(image);
  }
}

function updateMascotDetails(content: Document) {
  const detail = content.querySelector("#mascots .mascot-detail");
  const selected = content.querySelector<HTMLButtonElement>("#gallery [data-mascot][aria-pressed='true']");
  const mascot = mascots.find((item) => item.id === selected?.dataset.mascot);
  if (!detail || !mascot) return;

  const existing = detail.querySelector<HTMLElement>(".finora-mascot-details");
  if (existing?.dataset.mascotId === mascot.id) return;
  existing?.remove();

  const fields = content.createElement("div");
  fields.className = "finora-mascot-details";
  fields.dataset.mascotId = mascot.id;
  for (const [label, description] of [
    ["TÍNH CÁCH", mascot.personality],
    ["TRIẾT LÝ TÀI CHÍNH", mascot.finance],
    ["CÁCH ĐỒNG HÀNH", mascot.advice],
  ]) {
    const card = content.createElement("article");
    const heading = content.createElement("strong");
    const paragraph = content.createElement("p");
    heading.textContent = label;
    paragraph.textContent = description;
    card.append(heading, paragraph);
    fields.append(card);
  }

  const quote = content.createElement("blockquote");
  quote.className = "finora-mascot-quote";
  quote.textContent = `“${mascot.quote}”`;
  fields.append(quote);
  detail.append(fields);
}

function addSectionMotion(content: Document, frame: HTMLIFrameElement) {
  const sections = Array.from(content.querySelectorAll<HTMLElement>("main > section:not(.hero), footer"));
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return () => {};

  const visibility = new Map<HTMLElement, boolean>();
  const animations = new Map<HTMLElement, Array<{ stop: () => void }>>();
  for (const section of sections) {
    visibility.set(section, false);
    section.style.opacity = "0";
    section.style.transform = "translateY(28px)";
  }

  let animationFrame = 0;
  const updateVisibility = () => {
    if (animationFrame) cancelAnimationFrame(animationFrame);
    animationFrame = requestAnimationFrame(() => {
      animationFrame = 0;
      const frameTop = frame.getBoundingClientRect().top + window.scrollY;
      const viewportTop = window.scrollY + 80;
      const viewportBottom = window.scrollY + window.innerHeight - 80;

      for (const section of sections) {
        const bounds = section.getBoundingClientRect();
        const sectionTop = frameTop + bounds.top;
        const isVisible = sectionTop < viewportBottom && sectionTop + bounds.height > viewportTop;
        if (visibility.get(section) === isVisible) continue;

        visibility.set(section, isVisible);
        for (const animation of animations.get(section) ?? []) animation.stop();
        const currentOpacity = Number(content.defaultView?.getComputedStyle(section).opacity ?? (isVisible ? 0 : 1));
        const opacity = motionValue(currentOpacity);
        const y = motionValue(isVisible ? 28 : 0);
        const transition = { duration: 0.65, ease: [0.16, 1, 0.3, 1] as [number, number, number, number] };
        animations.set(section, [
          animate(opacity, isVisible ? 1 : 0, {
            ...transition,
            onUpdate: (value) => { section.style.opacity = String(value); },
          }),
          animate(y, isVisible ? 0 : 28, {
            ...transition,
            onUpdate: (value) => { section.style.transform = `translateY(${value}px)`; },
          }),
        ]);
      }
    });
  };

  window.addEventListener("scroll", updateVisibility, { passive: true });
  window.addEventListener("resize", updateVisibility);
  updateVisibility();

  return () => {
    window.removeEventListener("scroll", updateVisibility);
    window.removeEventListener("resize", updateVisibility);
    if (animationFrame) cancelAnimationFrame(animationFrame);
    for (const [section, sectionAnimations] of animations) {
      for (const animation of sectionAnimations) animation.stop();
      section.style.removeProperty("opacity");
      section.style.removeProperty("transform");
    }
  };
}

function addMascotDetailsStyles(content: Document) {
  if (content.getElementById("finora-mascot-details-style")) return;

  const style = content.createElement("style");
  style.id = "finora-mascot-details-style";
  style.textContent = `
    #gallery .mascot-card svg{height:145px;background:transparent}
    #mascot-art,#mascot-art svg{background:transparent}
    #mascot-art svg{width:100%;max-width:185px;height:200px}
    .finora-mascot-details{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;width:100%;margin-top:4px}
    .finora-mascot-details article{padding:14px 16px;border:1px solid #e1eaf1;border-radius:16px;background:#f7fafc}
    .finora-mascot-details strong{display:block;margin-bottom:7px;color:#527087;font-size:11px;font-weight:800;letter-spacing:.04em}
    .finora-mascot-details p{margin:0;color:#435c6f;font-size:13px;line-height:1.55}
    .finora-mascot-quote{grid-column:1/-1;margin:0;padding:13px 18px;border-left:3px solid #0072d5;border-radius:0 12px 12px 0;background:#eff6fc;color:#36566d;font-size:14px;font-style:italic;line-height:1.55}
    @media(max-width:900px){#gallery .mascot-card svg{height:120px}#mascot-art svg{height:160px}}
    @media(max-width:600px){#gallery .mascot-card svg{height:105px}#mascot-art svg{height:140px}}
    @media(max-width:700px){.finora-mascot-details{grid-template-columns:1fr}.finora-mascot-quote{grid-column:auto}}
  `;
  content.head.append(style);
}

function addMoneyPlanScreens(content: Document) {
  const settings = content.querySelector("#settings");
  if (!settings) {
    console.error("The Finora v3 page is missing its settings section.");
    return;
  }
  if (content.getElementById("money-plans")) return;

  const style = content.createElement("style");
  style.id = "finora-money-plans-style";
  style.textContent = `
    #money-plans .finora-screen-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;align-items:start}
    #money-plans .finora-screen-column{display:grid;gap:18px;min-width:0}
    #money-plans .finora-screen-column:nth-child(even){padding-top:80px}
    #money-plans .finora-screen-card{width:100%;min-width:0;overflow:hidden;border:1px solid #e1eaf1;border-radius:22px;background:#fff;box-shadow:0 16px 42px #082a3f12}
    #money-plans .finora-screen-preview{display:flex;justify-content:center;padding:18px 18px 0;background:linear-gradient(180deg,#edf6fc,#fff)}
    #money-plans .finora-screen-preview a{position:relative;display:block;width:100%;max-width:210px;line-height:0}
    #money-plans .finora-screen-preview a:focus-visible{outline:3px solid #f59e0b;outline-offset:3px}
    #money-plans .finora-screen-preview img{display:block;width:100%;height:auto;border:5px solid #fff;border-radius:18px 18px 0 0;box-shadow:0 12px 30px #193a5217}
    #money-plans .finora-screen-preview a span{position:absolute;right:12px;bottom:12px;padding:8px 10px;border-radius:9px;background:#082b43e8;color:#fff;font-size:11px;font-weight:700;line-height:1}
    #money-plans .finora-screen-caption{padding:16px 16px 18px}
    #money-plans .finora-screen-caption small{display:block;margin-bottom:7px;color:#0072d5;font-size:9px;font-weight:800;letter-spacing:.08em}
    #money-plans .finora-screen-caption h3{margin:0;color:#0a2540;font-size:16px;letter-spacing:-.03em}
    #money-plans .finora-screen-caption p{margin:8px 0 0;color:#6b8190;font-size:12px;line-height:1.55}
    @media(max-width:900px){#money-plans .finora-screen-grid{grid-template-columns:repeat(2,minmax(0,1fr))}#money-plans .finora-screen-column:nth-child(even){padding-top:48px}}
    @media(max-width:600px){#money-plans .finora-screen-grid,#money-plans .finora-screen-column{gap:12px}#money-plans .finora-screen-column:nth-child(even){padding-top:32px}#money-plans .finora-screen-preview{padding:10px 10px 0}#money-plans .finora-screen-caption{padding:13px 12px 15px}#money-plans .finora-screen-caption h3{font-size:14px}#money-plans .finora-screen-caption p{font-size:11px}}
  `;
  content.head.append(style);

  const section = content.createElement("section");
  section.id = "money-plans";
  section.className = "section soft";
  const wrapper = content.createElement("div");
  wrapper.className = "wrap";

  const heading = content.createElement("div");
  heading.className = "section-head";
  const tag = content.createElement("div");
  tag.className = "tag";
  tag.textContent = "FINORA · DÒNG TIỀN & KẾ HOẠCH";
  const title = content.createElement("h2");
  title.append("Tiền của bạn. ");
  const accent = content.createElement("span");
  accent.className = "accent";
  accent.textContent = "Kế hoạch của bạn.";
  title.append(accent);
  const intro = content.createElement("p");
  intro.textContent = "Khám phá cách Nora tiếp nhận hóa đơn, trả lời bằng biểu đồ và hỗ trợ các hoạt động tài chính, bên cạnh những phân hệ cốt lõi.";
  heading.append(tag, title, intro);

  const grid = content.createElement("div");
  grid.className = "finora-screen-grid";
  const screens = [
    {
      image: "home.png",
      category: "KHỞI ĐẦU",
      title: "Màn hình chính",
      description: "Tài sản, thao tác nhanh và gợi ý đồng hành cùng Nora AI.",
    },
    {
      image: "ai-pending-action.png",
      category: "TRỢ LÝ AI",
      title: "AI xác nhận giao dịch",
      description: "Ghi nhận câu lệnh tự nhiên và chờ bạn xác nhận trước khi lưu.",
    },
    {
      image: "ai-chart.png",
      category: "TRỢ LÝ AI",
      title: "AI trả lời bằng biểu đồ",
      description: "Hỏi về chi tiêu và xem ngay phân tích trực quan trong cuộc trò chuyện.",
    },
    {
      image: "ai-ocr.png",
      category: "TRỢ LÝ AI",
      title: "Gửi hóa đơn cho AI",
      description: "AI đọc hóa đơn, trích xuất thông tin và tạo giao dịch chờ xác nhận.",
    },
    {
      image: "messages.png",
      category: "TIN NHẮN",
      title: "Danh sách hội thoại",
      description: "Tìm, xem lịch sử và mở cuộc trò chuyện với bạn bè.",
    },
    {
      image: "chat-detail.png",
      category: "TIN NHẮN",
      title: "Trò chuyện trực tiếp",
      description: "Trao đổi cùng bạn bè trong cuộc trò chuyện riêng.",
    },
    {
      image: "dashboard.png",
      category: "TỔNG QUAN",
      title: "Dashboard tài chính",
      description: "Theo dõi thu nhập, chi tiêu, tỷ lệ tích lũy và dòng tiền.",
    },
    {
      image: "transactions.png",
      category: "THU CHI",
      title: "Sổ giao dịch",
      description: "Tra cứu và xem lại các khoản thu chi cùng thông tin chi tiết.",
    },
    {
      image: "wallet-detail.png",
      category: "VÍ & TÀI KHOẢN",
      title: "Ví và nguồn tiền",
      description: "Quản lý số dư, tài khoản ngân hàng và các nguồn tiền.",
    },
    {
      image: "budgets.png",
      category: "NGÂN SÁCH",
      title: "Ngân sách chủ động",
      description: "Theo dõi hạn mức theo danh mục để luôn chủ động với kế hoạch.",
    },
    {
      image: "loans.png",
      category: "VAY & CHO VAY",
      title: "Sổ ghi nợ",
      description: "Theo dõi khoản vay, khoản cho vay, lịch trả và nhắc nợ.",
    },
    {
      image: "split-create.png",
      category: "CHIA TIỀN",
      title: "Chia hóa đơn",
      description: "Chọn giao dịch và chia chi phí với bạn bè minh bạch.",
    },
    {
      image: "shared-wallet.png",
      category: "VÍ NHÓM",
      title: "Ví dùng chung",
      description: "Cùng quản lý số dư và hoạt động tài chính của nhóm.",
    },
    {
      image: "feed.png",
      category: "CỘNG ĐỒNG",
      title: "Bảng tin cộng đồng",
      description: "Chia sẻ hoạt động và kết nối với bạn bè trong Finora.",
    },
  ];

  const screenGroups = [
    ["home.png", "wallet-detail.png", "transactions.png", "dashboard.png"],
    ["ai-pending-action.png", "ai-ocr.png", "ai-chart.png"],
    ["budgets.png", "loans.png", "shared-wallet.png", "split-create.png"],
    ["feed.png", "messages.png", "chat-detail.png"],
  ];

  for (const group of screenGroups) {
    const column = content.createElement("div");
    column.className = "finora-screen-column";
    for (const imageName of group) {
      const screen = screens.find((item) => item.image === imageName);
      if (!screen) continue;
      const card = content.createElement("article");
      card.className = "finora-screen-card";
      const preview = content.createElement("div");
      preview.className = "finora-screen-preview";
      if (screen.image) {
        const image = content.createElement("img");
        image.src = `/landing/${screen.image}`;
        image.alt = `Màn hình Finora: ${screen.title}`;
        image.width = 860;
        image.height = 1864;
        image.loading = "lazy";
        image.decoding = "async";
        const imageLink = content.createElement("a");
        imageLink.href = image.src;
        imageLink.target = "_blank";
        imageLink.rel = "noopener noreferrer";
        imageLink.setAttribute("aria-label", `Xem ảnh gốc ${screen.title} (mở trong tab mới)`);
        const imageHint = content.createElement("span");
        imageHint.textContent = "Xem ảnh gốc ↗";
        imageLink.append(image, imageHint);
        preview.append(imageLink);
      }
  
      const caption = content.createElement("div");
      caption.className = "finora-screen-caption";
      const category = content.createElement("small");
      category.textContent = screen.category;
      const cardTitle = content.createElement("h3");
      cardTitle.textContent = screen.title;
      const description = content.createElement("p");
      description.textContent = screen.description;
      caption.append(category, cardTitle, description);
      card.append(preview, caption);
      column.append(card);
    }
    grid.append(column);
  }

  wrapper.append(heading, grid);
  section.append(wrapper);
  settings.before(section);
}

function updateSettingsMascotLineup(content: Document) {
  const section = content.querySelector<HTMLElement>("#settings");
  if (!section) {
    console.error("The Finora v3 page is missing its settings section.");
    return;
  }

  const wrapper = content.createElement("div");
  wrapper.className = "wrap mascot-lineup-wrap";

  const heading = content.createElement("div");
  heading.className = "section-head mascot-lineup-heading";
  const tag = content.createElement("div");
  tag.className = "tag";
  tag.textContent = "FINORA · AI MASCOTS";
  const title = content.createElement("h2");
  title.append("Sẵn sàng để tiền bạc", content.createElement("br"));
  const titleAccent = content.createElement("span");
  titleAccent.className = "accent";
  titleAccent.textContent = "nhẹ nhàng hơn?";
  title.append(titleAccent);
  const intro = content.createElement("p");
  intro.textContent = "Bắt đầu cùng Finora hôm nay — ghi chép dễ dàng, theo dõi chủ động và an tâm với những kế hoạch phía trước.";
  heading.append(tag, title, intro);

  const lineup = content.createElement("div");
  lineup.className = "mascot-lineup";
  lineup.setAttribute("role", "list");
  lineup.setAttribute("aria-label", "Bảy linh vật AI của Finora");

  for (const mascot of mascots) {
    const character = content.createElement("div");
    character.className = "mascot-lineup-character";
    character.setAttribute("role", "listitem");
    character.setAttribute("aria-label", mascot.name);

    const avatar = content.createElement("div");
    avatar.className = "mascot-lineup-avatar";
    const image = content.createElement("img");
    image.src = `/landing/mascots/${mascot.id}.svg`;
    image.alt = `Linh vật ${mascot.name}`;
    image.loading = "lazy";
    avatar.append(image);

    const label = content.createElement("div");
    label.className = "mascot-lineup-label";
    const name = content.createElement("strong");
    name.textContent = mascot.name;
    label.append(name);
    character.append(avatar, label);
    lineup.append(character);
  }

  const cta = content.createElement("a");
  cta.className = "mascot-lineup-cta";
  cta.href = "#text-ai";
  cta.textContent = "Bắt đầu miễn phí";
  wrapper.append(heading, lineup, cta);
  section.replaceChildren(wrapper);
}

function addMascotLineupStyles(content: Document) {
  if (content.getElementById("finora-mascot-lineup-style")) return;

  const style = content.createElement("style");
  style.id = "finora-mascot-lineup-style";
  style.textContent = `
    #settings{background:linear-gradient(130deg,#0058a8,#0072d5 68%,#04a5df);color:#fff}
    #settings .mascot-lineup-wrap{display:flex;flex-direction:column;align-items:center}
    #settings .mascot-lineup-heading{display:flex;flex-direction:column;align-items:center;gap:18px;width:100%;max-width:900px;margin:0 auto 8px;text-align:center}
    #settings .mascot-lineup-heading h2{max-width:820px;text-align:center}
    #settings .mascot-lineup-heading p{max-width:680px;margin:0 auto;text-align:center}
    #settings .mascot-lineup-heading h2,#settings .mascot-lineup-heading .accent,#settings .mascot-lineup-heading p{color:#fff}
    #settings .mascot-lineup-heading .tag{justify-content:center;color:#fff}
    #settings .mascot-lineup{display:flex;align-items:flex-end;justify-content:center;width:100%;max-width:1200px;margin:0 auto;padding:24px 0 12px}
    #settings .mascot-lineup-character{position:relative;width:128px;min-width:0;margin:0 -30px;text-align:center;animation:finora-mascot-float 4s ease-in-out infinite}
    #settings .mascot-lineup-character:nth-child(1),#settings .mascot-lineup-character:nth-child(7){z-index:7}
    #settings .mascot-lineup-character:nth-child(2),#settings .mascot-lineup-character:nth-child(6){z-index:8}
    #settings .mascot-lineup-character:nth-child(3),#settings .mascot-lineup-character:nth-child(5){z-index:9}
    #settings .mascot-lineup-character:nth-child(4){z-index:10}
    #settings .mascot-lineup-character:nth-child(even){animation-delay:-2s}
    #settings .mascot-lineup-character:nth-child(3n){animation-delay:-1s}
    #settings .mascot-lineup-avatar{position:relative;width:128px;height:154px;margin:0 auto;display:flex;align-items:flex-end;justify-content:center}
    #settings .mascot-lineup-avatar:after{content:"";position:absolute;bottom:0;left:50%;width:86px;height:12px;transform:translateX(-50%);border-radius:50%;background:rgba(30,58,95,.18)}
    #settings .mascot-lineup-avatar img{position:relative;z-index:1;display:block;width:100%;height:100%;object-fit:contain;object-position:center bottom}
    #settings .mascot-lineup-label{position:relative;z-index:2;margin-top:6px}
    #settings .mascot-lineup-label strong{display:block;color:#fff;font-size:14px;font-weight:800}
    #settings .mascot-lineup-label small{display:block;margin-top:3px;color:#5b7189;font-size:10px;line-height:1.35}
    #settings .mascot-lineup-cta{display:inline-flex;align-items:center;justify-content:center;margin-top:22px;padding:13px 24px;border-radius:999px;background:#fff;color:#0058a8;font-size:14px;font-weight:750;text-decoration:none;box-shadow:0 10px 24px rgba(0,50,100,.2);transition:transform .2s,box-shadow .2s}
    #settings .mascot-lineup-cta:hover{transform:translateY(-2px);box-shadow:0 13px 28px rgba(0,107,208,.28)}
    #settings .mascot-lineup-cta:focus-visible{outline:3px solid #f59e0b;outline-offset:3px}
    @keyframes finora-mascot-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
    @media(max-width:900px){#settings .mascot-lineup{padding-top:18px}#settings .mascot-lineup-character{width:92px;margin:0 -20px}#settings .mascot-lineup-avatar{width:92px;height:112px}#settings .mascot-lineup-avatar:after{width:64px}}
    @media(max-width:600px){#settings .mascot-lineup-character{width:60px;margin:0 -9.5px}#settings .mascot-lineup-avatar{width:60px;height:86px}#settings .mascot-lineup-avatar:after{width:42px;height:8px}#settings .mascot-lineup-label strong{font-size:7px;letter-spacing:-.03em;white-space:nowrap}#settings .mascot-lineup-cta{margin-top:18px;font-size:12px}}
    @media(prefers-reduced-motion:reduce){#settings .mascot-lineup-character{animation:none}}
  `;
  content.head.append(style);
}

export default function FinoraV3Sections() {
  const frameRef = useRef<HTMLIFrameElement>(null);
  const cleanupRef = useRef<(() => void) | null>(null);
  const loadedDocumentRef = useRef<Document | null>(null);
  const [frameHeight, setFrameHeight] = useState<number | null>(null);
  const [loadError, setLoadError] = useState(false);

  useEffect(() => {
    const previousScrollRestoration = window.history.scrollRestoration;
    window.history.scrollRestoration = "manual";
    if (window.location.hash) {
      window.history.replaceState(
        window.history.state,
        "",
        `${window.location.pathname}${window.location.search}`,
      );
    }
    window.scrollTo(0, 0);

    return () => {
      window.history.scrollRestoration = previousScrollRestoration;
    };
  }, []);

  const scrollToSection = useCallback((id: string) => {
    const frame = frameRef.current;
    const target = frame?.contentDocument?.getElementById(id);
    if (!frame || !target) return false;

    const frameTop = frame.getBoundingClientRect().top + window.scrollY;
    window.scrollTo({
      top: Math.max(0, frameTop + target.getBoundingClientRect().top - 75),
      behavior: "smooth",
    });
    return true;
  }, []);

  const handleLoad = useCallback(() => {
    const frame = frameRef.current;
    const content = frame?.contentDocument;
    if (content && loadedDocumentRef.current === content) return;
    cleanupRef.current?.();

    const referenceHeader = content?.querySelector("body > header.nav");
    const referenceHero = content?.querySelector("main > section.hero");
    if (!frame || !content || !referenceHeader || !referenceHero) {
      console.error("The Finora v3 page is missing its expected header or hero section.");
      setLoadError(true);
      return;
    }

    referenceHeader.remove();
    referenceHero.remove();
    content.querySelector(".quicknav")?.remove();
    loadedDocumentRef.current = content;
    content.body.style.setProperty("margin", "0");
    content.documentElement.style.setProperty("overflow", "hidden");
    updateAIContent(content);
    addMascotDetailsStyles(content);
    updateMascotDetails(content);
    addMascotLineupStyles(content);
    updateSettingsMascotLineup(content);
    addMoneyPlanScreens(content);
    const sectionMotionCleanup = addSectionMotion(content, frame);
    content.defaultView?.scrollTo(0, 0);

    const updateHeight = () => {
      setFrameHeight(Math.max(content.documentElement.scrollHeight, content.body.scrollHeight));
    };
    const resizeObserver = new ResizeObserver(updateHeight);
    resizeObserver.observe(content.documentElement);
    resizeObserver.observe(content.body);
    updateHeight();

    const aiObserver = new MutationObserver(() => updateAIContent(content));
    for (const section of content.querySelectorAll("#text-ai, #image-ai, #voice-ai, #chart-ai, #advice")) {
      aiObserver.observe(section, { childList: true, characterData: true, subtree: true });
    }

    const mascotSection = content.querySelector("#mascots");
    const mascotObserver = mascotSection ? new MutationObserver(() => updateMascotDetails(content)) : null;
    if (mascotSection && mascotObserver) {
      mascotObserver.observe(mascotSection, {
        attributes: true,
        attributeFilter: ["aria-pressed"],
        childList: true,
        characterData: true,
        subtree: true,
      });
    }

    const handleInternalNavigation = (event: MouseEvent) => {
      const link = (event.target as Element | null)?.closest<HTMLAnchorElement>('a[href^="#"]');
      const id = link?.getAttribute("href")?.slice(1);
      if (id === "top") {
        event.preventDefault();
        window.scrollTo({ top: 0, behavior: "smooth" });
        return;
      }
      if (id && content.getElementById(id)) {
        event.preventDefault();
        window.history.pushState(null, "", `#${id}`);
        scrollToSection(id);
      }
      updateMascotDetails(content);
    };
    const handleParentHashChange = () => {
      const id = window.location.hash.slice(1);
      if (id) scrollToSection(id);
    };

    content.addEventListener("click", handleInternalNavigation);
    window.addEventListener("hashchange", handleParentHashChange);
    cleanupRef.current = () => {
      resizeObserver.disconnect();
      aiObserver.disconnect();
      mascotObserver?.disconnect();
      sectionMotionCleanup();
      content.removeEventListener("click", handleInternalNavigation);
      window.removeEventListener("hashchange", handleParentHashChange);
    };

    setLoadError(false);
  }, [scrollToSection]);

  useEffect(() => {
    const frame = frameRef.current;
    if (!frame) return;

    frame.addEventListener("load", handleLoad);
    if (frame.contentDocument?.readyState === "complete") handleLoad();

    return () => {
      frame.removeEventListener("load", handleLoad);
      cleanupRef.current?.();
    };
  }, [handleLoad]);

  return (
    <div>
      <iframe
        ref={frameRef}
        src="/finora-landing-v3.html"
        title="Các tính năng Finora"
        style={{
          display: loadError ? "none" : "block",
          width: "100%",
          height: frameHeight ?? "100vh",
          border: 0,
          opacity: frameHeight === null ? 0 : 1,
        }}
      />
      {loadError && <p role="alert">Không thể tải các section của Finora v3.</p>}
    </div>
  );
}
