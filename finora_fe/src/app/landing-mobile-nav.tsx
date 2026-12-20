"use client";

import { useState } from "react";
import styles from "./landing.module.css";

export default function LandingMobileNav() {
  const [open, setOpen] = useState(false);

  return <div className={styles.mobileMenu} onKeyDown={(event) => { if (event.key === "Escape") setOpen(false); }}>
    <button type="button" aria-label={open ? "Đóng menu" : "Mở menu"} aria-expanded={open} aria-controls="landing-mobile-menu" onClick={() => setOpen(!open)}>Menu</button>
    {open && <nav id="landing-mobile-menu" aria-label="Điều hướng chính"><a href="#ai" onClick={() => setOpen(false)}>Trợ lý AI</a><a href="#mascots" onClick={() => setOpen(false)}>Linh vật</a><a href="#finance" onClick={() => setOpen(false)}>Tài chính</a><a href="#reports" onClick={() => setOpen(false)}>Báo cáo</a><a href="#social" onClick={() => setOpen(false)}>Cộng đồng</a></nav>}
  </div>;
}
