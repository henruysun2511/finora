"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const ART_WIDTH = 660;
const ART_HEIGHT = 680;

export default function FinoraV3HeroArt() {
  const frameRef = useRef<HTMLIFrameElement>(null);
  const loadedDocumentRef = useRef<Document | null>(null);
  const [ready, setReady] = useState(false);
  const [loadError, setLoadError] = useState(false);

  const updateIllustrationScale = useCallback(() => {
    const frame = frameRef.current;
    const content = frame?.contentDocument;
    if (!frame || !content || frame.clientWidth === 0 || frame.clientHeight === 0) return;

    const scale = Math.min(frame.clientWidth / ART_WIDTH, frame.clientHeight / ART_HEIGHT);
    const offsetX = (frame.clientWidth - ART_WIDTH * scale) / 2;
    const offsetY = (frame.clientHeight - ART_HEIGHT * scale) / 2;
    content.documentElement.style.setProperty("--hero-art-scale", String(scale));
    content.documentElement.style.setProperty("--hero-art-x", `${offsetX}px`);
    content.documentElement.style.setProperty("--hero-art-y", `${offsetY}px`);
  }, []);

  const prepareIllustration = useCallback(() => {
    const frame = frameRef.current;
    const content = frame?.contentDocument;
    if (content && loadedDocumentRef.current === content) return;
    const header = content?.querySelector("body > header.nav");
    const hero = content?.querySelector("main > section.hero");
    const art = hero?.querySelector(".hero-art");
    const copy = hero?.querySelector(".hero-copy");
    if (!frame || !content || !header || !hero || !art || !copy) {
      console.error("The Finora v3 page is missing its expected hero artwork.");
      setLoadError(true);
      return;
    }

    for (const avatar of art.querySelectorAll<SVGElement>(".hero-phone-side .u-av")) {
      const avatarFrame = content.createElement("span");
      avatarFrame.className = "bellingham-avatar";
      avatarFrame.setAttribute("role", "img");
      avatarFrame.setAttribute("aria-label", "Bellingham");
      avatarFrame.style.position = "relative";
      avatarFrame.style.display = "block";
      avatarFrame.style.flex = "none";
      avatarFrame.style.width = "36px";
      avatarFrame.style.height = "36px";
      avatarFrame.style.overflow = "hidden";
      avatarFrame.style.borderRadius = "50%";
      avatarFrame.style.backgroundColor = "#fff4d6";

      const mascotImage = content.createElement("img");
      mascotImage.src = "/landing/mascots/bellingham.svg";
      mascotImage.alt = "";
      mascotImage.style.display = "block";
      mascotImage.style.width = "36px";
      mascotImage.style.height = "36px";
      mascotImage.style.maxWidth = "none";
      mascotImage.style.objectFit = "contain";
      mascotImage.style.objectPosition = "center";
      avatarFrame.append(mascotImage);
      avatar.replaceWith(avatarFrame);
    }

    const chat = art.querySelector(".hero-phone-side");
    if (chat) {
      const walker = content.createTreeWalker(
        chat,
        content.defaultView?.NodeFilter.SHOW_TEXT ?? 4,
      );
      while (walker.nextNode()) {
        const node = walker.currentNode;
        node.nodeValue = node.nodeValue?.replace(/\bRuby\b/g, "Bellingham") ?? null;
      }
    }

    header.remove();
    copy.remove();
    content.querySelector("footer")?.remove();
    content.querySelector(".quicknav")?.remove();
    for (const section of content.querySelectorAll("main > section:not(.hero)")) section.remove();

    const style = content.createElement("style");
    style.textContent = `
      html,body,main{width:100%;height:100%;margin:0!important;padding:0!important;overflow:hidden!important;background:transparent!important}
      .quicknav{display:none!important}
      body{position:relative!important}
      .hero{position:absolute!important;left:var(--hero-art-x,0px)!important;top:var(--hero-art-y,0px)!important;width:${ART_WIDTH}px!important;height:${ART_HEIGHT}px!important;margin:0!important;padding:0!important;overflow:visible!important;background:transparent!important;clip-path:none!important;transform:scale(var(--hero-art-scale,1));transform-origin:top left}
      .wrap.hero-grid,.hero-grid{display:block!important;width:${ART_WIDTH}px!important;height:${ART_HEIGHT}px!important;max-width:none!important;min-height:0!important;margin:0!important;padding:0!important}
      .hero-art{width:600px!important;height:600px!important;max-width:none!important;margin:0!important}
      .hero-phone{top:32px!important}
      .halo{left:52px!important;right:52px!important}
      .float-money{top:60px!important;right:-30px!important;box-shadow:0 10px 24px #003f6c22!important}
      .float-ai{right:-30px!important;bottom:-54px!important;box-shadow:0 12px 24px #00243b26!important}
      .float-ai strong{color:#006bd0!important}
    `;
    content.head.append(style);
    content.body.style.margin = "0";
    updateIllustrationScale();
    loadedDocumentRef.current = content;
    content.defaultView?.scrollTo(0, 0);
    setLoadError(false);
    setReady(true);
  }, [updateIllustrationScale]);

  useEffect(() => {
    const frame = frameRef.current;
    if (!frame) return;

    const resizeObserver = new ResizeObserver(updateIllustrationScale);
    resizeObserver.observe(frame);
    frame.addEventListener("load", prepareIllustration);
    if (frame.contentDocument?.readyState === "complete") prepareIllustration();
    return () => {
      resizeObserver.disconnect();
      frame.removeEventListener("load", prepareIllustration);
    };
  }, [prepareIllustration, updateIllustrationScale]);

  return (
    <>
      <iframe
        ref={frameRef}
        src="/finora-landing-v3.html"
        title="Minh họa giao diện Finora"
        style={{
          display: loadError ? "none" : "block",
          width: "100%",
          height: "100%",
          border: 0,
          background: "transparent",
          opacity: ready ? 1 : 0,
        }}
      />
      {loadError && <p role="alert">Không thể tải hình minh họa Finora v3.</p>}
    </>
  );
}
