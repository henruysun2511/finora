"use client";

import Image from "next/image";
import { Camera, Mic, Type } from "lucide-react";
import { useState } from "react";
import LandingReveal from "./landing-reveal";
import styles from "./ai-intro-banner.module.css";

const inputs = [
  { title: "Văn bản", description: "“Hôm nay ăn trưa 65k tiền mặt”", href: "#text-ai", Icon: Type },
  { title: "Giọng nói", description: "Nói tự nhiên hoặc tải ghi âm", href: "#voice-ai", Icon: Mic },
  { title: "Ảnh hóa đơn", description: "Chụp là đọc, đính kèm luôn", href: "#image-ai", Icon: Camera },
];

export default function AiIntroBanner() {
  const [status, setStatus] = useState<"pending" | "confirmed" | "cancelled">("pending");
  const [editing, setEditing] = useState(false);
  const [transaction, setTransaction] = useState({ name: "Ăn trưa", amount: "65000", category: "Ăn uống & Cà phê", account: "Tiền mặt" });
  const [draft, setDraft] = useState(transaction);
  const [error, setError] = useState("");
  const reset = () => { setStatus("pending"); setEditing(false); setError(""); };
  const saveDraft = () => {
    if (!draft.name.trim() || !draft.category.trim() || !draft.account.trim() || !Number.isFinite(Number(draft.amount)) || Number(draft.amount) <= 0) {
      setError("Vui lòng điền đầy đủ thông tin và số tiền lớn hơn 0.");
      return;
    }
    setTransaction({ ...draft, name: draft.name.trim(), category: draft.category.trim(), account: draft.account.trim() });
    setError("");
    setEditing(false);
  };
  return (
    <section className={styles.section} id="ai">
      <div className={styles.band}>
        <div className={styles.wrap}>
          <LandingReveal>
            <span className={styles.eyebrow}>Trợ lý AI</span>
            <h2>Kể cho Nora nghe.<br />Phần còn lại để AI lo.</h2>
            <p className={styles.lead}>Gửi văn bản, giọng nói hay ảnh hóa đơn. Nora hiểu, phân loại rồi soạn sẵn một bản nháp giao dịch. Bạn xem lại và quyết định có ghi sổ hay không.</p>
          </LandingReveal>
          <LandingReveal className={styles.flow}>
            <div className={styles.inputs}>
              {inputs.map(({ title, description, href, Icon }) => (
                <a key={href} href={href} className={styles.input}>
                  <span className={styles.inputIcon}><Icon size={20} aria-hidden="true" /></span>
                  <span><strong>{title}</strong><small>{description}</small></span>
                </a>
              ))}
            </div>
            <div className={styles.connector} aria-hidden="true" />
            <div className={styles.nora}>
              <div className={styles.orb}><Image src="/landing/mascots/nora.svg" width={138} height={138} alt="Linh vật Nora" /></div>
              <b>Nora</b><small>Đọc · Hiểu · Phân loại</small>
            </div>
            <div className={styles.connector} aria-hidden="true" />
            <div className={styles.pending} aria-label="Minh họa giao dịch chờ xác nhận">
              <div className={styles.pendingHeader}><span>Xác nhận giao dịch tự động</span><span className={styles.badge}>{status === "pending" ? "Chờ xác nhận" : status === "confirmed" ? "Đã xác nhận" : "Đã hủy"}</span></div>
              {editing ? (
                <div className={styles.editor}>
                  <label>Tên giao dịch<input value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} /></label>
                  <label>Số tiền (₫)<input type="number" min="1" step="1" value={draft.amount} onChange={(event) => setDraft({ ...draft, amount: event.target.value })} /></label>
                  <label>Danh mục<input value={draft.category} onChange={(event) => setDraft({ ...draft, category: event.target.value })} /></label>
                  <label>Tài khoản<input value={draft.account} onChange={(event) => setDraft({ ...draft, account: event.target.value })} /></label>
                </div>
              ) : (
                <>
                  <div className={styles.pendingTitle}><strong>{transaction.name}</strong><strong>−{new Intl.NumberFormat("vi-VN").format(Number(transaction.amount))}₫</strong></div>
                  <div className={styles.row}><span>Danh mục</span><b className={styles.category}>{transaction.category}</b></div>
                  <div className={styles.row}><span>Tài khoản</span><b>{transaction.account}</b></div>
                </>
              )}
              <div className={styles.actions}>
                {editing ? <><button type="button" onClick={() => { setEditing(false); setError(""); }}>Đóng</button><button type="button" onClick={saveDraft}>Lưu thay đổi</button></> : status === "pending" ? <><button type="button" onClick={() => { setDraft(transaction); setEditing(true); }}>Sửa</button><button type="button" onClick={() => setStatus("confirmed")}>Xác nhận ghi sổ</button><button type="button" aria-label="Hủy giao dịch mẫu" onClick={() => setStatus("cancelled")}>×</button></> : <button type="button" onClick={reset}>Thử lại</button>}
              </div>
              <p className={styles.feedback} aria-live="polite">{error || (status === "confirmed" ? "Đã xác nhận giao dịch mẫu. Không có giao dịch thật được tạo." : status === "cancelled" ? "Đã hủy giao dịch mẫu. Không có dữ liệu được lưu." : "Đây là giao dịch minh họa, không ghi vào tài khoản của bạn.")}</p>
            </div>
          </LandingReveal>
        </div>
      </div>
    </section>
  );
}
