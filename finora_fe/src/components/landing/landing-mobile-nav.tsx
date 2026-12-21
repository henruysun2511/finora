"use client";

import Link from "next/link";
import { useState } from "react";
import styles from "./landing.module.css";

export default function LandingMobileNav() {
  const [open, setOpen] = useState(false);

  return (
    <div
      className={styles.mobileMenu}
      onKeyDown={(event) => {
        if (event.key === "Escape") setOpen(false);
      }}
    >
      <button
        type="button"
        aria-label={open ? "Đóng menu" : "Mở menu"}
        aria-expanded={open}
        aria-controls="landing-mobile-menu"
        onClick={() => setOpen(!open)}
      >
        <span />
        <span />
        <span />
      </button>
      {open && (
        <nav id="landing-mobile-menu" aria-label="Điều hướng di động">
          <a href="#ai" onClick={() => setOpen(false)}>Trợ lý AI</a>
          <a href="#finance" onClick={() => setOpen(false)}>Quản lý tiền</a>
          <a href="#split-loans" onClick={() => setOpen(false)}>Chia tiền</a>
          <a href="#mascots" onClick={() => setOpen(false)}>Linh vật</a>
          <a href="#reports" onClick={() => setOpen(false)}>Báo cáo</a>
          <a href="#social" onClick={() => setOpen(false)}>Cộng đồng</a>
          <Link href="/login" onClick={() => setOpen(false)}>Đăng nhập quản trị</Link>
        </nav>
      )}
    </div>
  );
}
