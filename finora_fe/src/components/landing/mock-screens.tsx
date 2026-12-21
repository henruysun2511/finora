"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { MascotPortrait } from "./landing-primitives";
import styles from "./landing-sections.module.css";

function ScaledPhone({
  label,
  className,
  children,
}: {
  label: string;
  className?: string;
  children: ReactNode;
}) {
  const hostRef = useRef<HTMLDivElement>(null);
  const [scale, setScale] = useState(0.5);

  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;
    const update = () => {
      if (el.clientWidth > 0) setScale(el.clientWidth / 430);
    };
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  return (
    <div
      ref={hostRef}
      className={`${styles.mockPhone} ${className ?? ""}`}
      role="group"
      aria-label={label}
    >
      <div
        className={styles.mockScr}
        style={{ transform: `scale(${scale})` }}
      >
        {children}
      </div>
    </div>
  );
}

function RubyHeader() {
  return (
    <div className={styles.mHd}>
      <MascotPortrait id="ruby" alt="Ruby" size={36} />
      <div>
        <b>Ruby · AI Mascot</b>
        <small>● Ví Chi Tiêu Cá Nhân ⌄</small>
      </div>
    </div>
  );
}

function QuickSuggestions() {
  return (
    <>
      <div className={styles.mQs}>
        <span>🍜 Ăn tối 250k</span>
        <span>📊 Tiêu nhiều nhất ở đâu?</span>
        <span>💡 Mẹo tiết kiệm</span>
      </div>
      <div className={styles.mInp}>
        <i>🎙</i>
        <i>📷</i>
        <span>Nhắn cho Ruby: vd ăn trưa 45k...</span>
        <i className={styles.mSend}>➤</i>
      </div>
    </>
  );
}

export function MockHeroChatPhone({ className }: { className?: string }) {
  const [status, setStatus] = useState<"pending" | "confirmed" | "cancelled">("pending");

  return (
    <ScaledPhone label="AI xác nhận thao tác" className={className}>
      <RubyHeader />
      <div className={styles.mBd}>
        <div className={`${styles.mBub} ${styles.mBubMe}`}>
          Hôm nay ăn trưa 65000 đồng bằng Tiền Mặt Sẵn Có
        </div>
        <div className={styles.mRowAv}>
          <MascotPortrait id="ruby" alt="Ruby" size={34} />
          <div className={styles.mBub}>
            Cưng định ghi Ăn trưa bằng Tiền Sẵn Có 65.000 ₫ (Ăn uống &amp; Cà phê) đúng không? Xác nhận nhanh để Ruby lưu sổ nha! 💳
          </div>
        </div>

        <div className={styles.mConf}>
          <h6>XÁC NHẬN GIAO DỊCH TỰ ĐỘNG</h6>
          <div className={styles.mConfTitle}>
            <span>Ăn trưa bằng Tiền Sẵn Có</span>
            <span className={styles.minus}>-65.000 ₫</span>
          </div>
          <div className={styles.mConfRow}><span>Danh mục</span><b>Ăn uống &amp; Cà phê</b></div>
          <div className={styles.mConfRow}><span>Tài khoản</span><b>Tiền Mặt Sẵn Có</b></div>
          <div className={styles.mConfRow}><span>Ngày</span><b className={styles.mPlain}>2026-12-16</b></div>

          {status === "confirmed" ? (
            <div className={styles.mDone}>✓ Đã ghi sổ thành công</div>
          ) : status === "cancelled" ? (
            <div className={styles.mDone} style={{ background: "#fff0ef", color: "#b62935" }}>
              ✕ Đã hủy bản nháp
            </div>
          ) : (
            <div className={styles.mBtns}>
              <button type="button" className={styles.mBtnS} onClick={() => setStatus("pending")}>
                ✎ Sửa
              </button>
              <button type="button" className={styles.mBtnOk} onClick={() => setStatus("confirmed")}>
                ✓ Xác nhận ghi sổ
              </button>
              <button type="button" className={styles.mBtnX} onClick={() => setStatus("cancelled")}>
                ✕
              </button>
            </div>
          )}
        </div>
      </div>
      <QuickSuggestions />
    </ScaledPhone>
  );
}

export function MockHeroHomePhone({ className }: { className?: string }) {
  const [hideBalance, setHideBalance] = useState(false);

  const shortcuts = [
    ["Thu/Chi", "⊕", "#0072d5"],
    ["Chuyển tiền", "⇄", "#6b55df"],
    ["Sổ GD", "▤", "#f2762e"],
    ["Ngân sách", "▣", "#e8457c"],
    ["Chia tiền", "⑂", "#00a19b"],
    ["Sổ nợ", "◆", "#f5a623"],
    ["Định kỳ", "↻", "#00a86b"],
    ["Báo cáo", "◔", "#d63bb5"],
    ["Ví tiền", "▭", "#1b5fcc"],
    ["Quỹ nhóm", "☻", "#12806f"],
    ["Tin nhắn", "✉", "#0a82d9"],
    ["Danh mục", "✿", "#6aa81f"],
  ] as const;

  return (
    <ScaledPhone label="Trang chủ Finora" className={className}>
      <div className={styles.mHomeHd}>
        <div>
          <small>Chào buổi sáng</small>
          <b>
            Quản trị viên <span style={{ color: "#0072d5" }}>hệ thống</span>
          </b>
        </div>
        <i className={styles.mHomeBadge}>🔔</i>
        <i className={styles.mHomeBadge} style={{ background: "#0072d5", color: "#fff", fontWeight: 700 }}>
          Q
        </i>
      </div>

      <div className={styles.mBd}>
        <div className={styles.mWc}>
          <div className={styles.mWcRow}>
            <button
              type="button"
              onClick={() => setHideBalance((v) => !v)}
              style={{ border: 0, background: "transparent", padding: 0, color: "#d4e8fb", cursor: "pointer", font: "inherit" }}
              aria-label="Ẩn hoặc hiện số dư"
            >
              <small>TỔNG TÀI SẢN 👁</small>
            </button>
            <span className={styles.mPill}>👑 Nhà Tích Lũy Vàng</span>
          </div>
          <div className={styles.mWcBig}>
            {hideBalance ? "•••••••• ₫" : "170.000.500 ₫"}
          </div>
          <div className={styles.mTiles}>
            <div className={styles.mTile}>
              <small>Thu tháng này</small>
              <b className={styles.mTileUp}>+0 ₫</b>
            </div>
            <div className={styles.mTile}>
              <small>Chi tháng này</small>
              <b className={styles.mTileDn}>-0 ₫</b>
            </div>
          </div>
        </div>

        <div className={styles.mNoraCard}>
          <MascotPortrait id="nora" alt="Nora AI" size={36} />
          <div>
            <div className={styles.mNoraTop}>
              <b>Nora AI</b>
              <span>Bắt đầu ngay</span>
            </div>
            <p>
              Chào mừng bạn đến với Finora! Hãy thêm tài khoản và ghi nhận giao dịch đầu tiên để Nora đồng hành nhé.
            </p>
          </div>
        </div>

        <div className={styles.mGrid4}>
          {shortcuts.map(([label, icon, bg]) => (
            <button key={label} type="button">
              <em style={{ background: bg }}>{icon}</em>
              <span>{label}</span>
            </button>
          ))}
        </div>

        <div className={styles.mSec}>
          <span>Tài khoản &amp; Nguồn tiền</span>
          <span>Xem tất cả</span>
        </div>
        <div className={styles.mHomeAcc}>
          <div>
            <b>Tiền Mặt Sẵn Có</b>
            <small>{hideBalance ? "•••••• ₫" : "8.000.000 ₫"}</small>
          </div>
          <span style={{ color: "#0072d5", fontWeight: 700 }}>›</span>
        </div>
      </div>

      <div className={styles.mNav}>
        <span className={styles.mNavOn}><em>⌂</em>Trang chủ</span>
        <span><em>▦</em>Dashboard</span>
        <i className={styles.mFab}>+</i>
        <span><em>☺</em>Trợ lý Nora</span>
        <span><em>●</em>Tài khoản</span>
      </div>
    </ScaledPhone>
  );
}

export function MockOcrPhone() {
  const [confirmed, setConfirmed] = useState(false);

  return (
    <ScaledPhone label="AI đọc hóa đơn bằng OCR">
      <RubyHeader />
      <div className={styles.mBd}>
        <div className={styles.mRcPhoto}>
          <b>🧾 Hóa đơn</b>
          <svg viewBox="0 0 230 130" width="230" height="130" style={{ position: "absolute", inset: 0 }}>
            <rect width="230" height="130" rx="10" fill="#fffdf5" />
            <g stroke="#cfc6b4" strokeWidth="5" strokeLinecap="round">
              <path d="M70 40h70M70 56h90M70 72h60M70 88h80" />
            </g>
            <path d="M170 40h30M170 56h30M170 72h30M170 88h30" stroke="#9aa9b8" strokeWidth="5" strokeLinecap="round" />
            <rect x="70" y="102" width="130" height="14" rx="5" fill="#0072d5" />
          </svg>
        </div>

        <div className={styles.mRowAv}>
          <MascotPortrait id="ruby" alt="Ruby" size={34} />
          <div className={styles.mBub}>
            Ruby soạn sẵn giao dịch Hóa đơn QUAN AN THIEN TAN – 537.000 ₫ cho cưng rồi nè, kiểm tra rồi bấm xác nhận nha! 💳
          </div>
        </div>

        <div className={styles.mConf}>
          <h6>XÁC NHẬN GIAO DỊCH TỰ ĐỘNG</h6>
          <div className={styles.mConfTitle}>
            <span>Hóa đơn QUAN AN THIEN TAN</span>
            <span className={styles.minus}>-537.000 ₫</span>
          </div>
          <div className={styles.mConfRow}><span>Danh mục</span><b>Ăn uống &amp; Cà phê</b></div>
          <div className={styles.mConfRow}><span>Tài khoản</span><b>Tiền Mặt Sẵn Có</b></div>
          <div className={styles.mConfRow}><span>Ngày</span><b className={styles.mPlain}>2011-11-20</b></div>
          <div className={styles.mConfRow}><span>Hóa đơn đính kèm</span><b>📎 Xem hóa đơn</b></div>

          {confirmed ? (
            <div className={styles.mDone}>✓ Đã ghi sổ thành công</div>
          ) : (
            <div className={styles.mBtns}>
              <button type="button" className={styles.mBtnS}>✎ Sửa</button>
              <button type="button" className={styles.mBtnOk} onClick={() => setConfirmed(true)}>
                ✓ Xác nhận ghi sổ
              </button>
              <button type="button" className={styles.mBtnX}>✕</button>
            </div>
          )}
        </div>
      </div>
      <QuickSuggestions />
    </ScaledPhone>
  );
}

export function MockVoicePhone() {
  const [recording, setRecording] = useState(false);
  const [statusText, setStatusText] = useState("Chạm để bắt đầu nói");

  return (
    <ScaledPhone label="Nhập liệu bằng giọng nói">
      <RubyHeader />
      <div className={styles.mBd}>
        <div className={`${styles.mBub} ${styles.mBubMe}`} style={{ opacity: 0.4 }}>
          Hôm nay ăn trưa 65000
        </div>
        <div className={styles.mTopc} style={{ opacity: 0.4 }}>
          <div className={styles.mTopcHead}>
            <span>📊 TOP DANH MỤC CHI TIÊU · Ví Chi Tiêu Cá Nhân</span>
          </div>
          {[
            ["Nhà cửa & Tiền thuê", 60, "8.500.000"],
            ["Mua sắm & Đồ dùng", 15, "2.140.000"],
          ].map(([name, w, amt]) => (
            <div key={String(name)} className={styles.mBi}>
              <div><span>{name}</span><span>{w}% · {amt} ₫</span></div>
              <i style={{ "--w": `${w}%` } as React.CSSProperties} />
            </div>
          ))}
        </div>
      </div>

      <div className={styles.mSheet}>
        <h5>Nhập liệu bằng giọng nói</h5>
        <p>Nói tự nhiên, ví dụ: “Ăn sáng phở bò 45k tiền mặt”</p>
        <button
          type="button"
          className={`${styles.mMic} ${recording ? styles.mMicRec : ""}`}
          onClick={() => {
            const next = !recording;
            setRecording(next);
            setStatusText(next ? "Đang nghe… chạm để dừng" : "Chạm để bắt đầu nói");
          }}
        >
          🎙
        </button>
        <small style={{ color: "#0072d5", fontWeight: 700 }}>{statusText}</small>
        <div className={styles.mSrow}>
          <i>📄</i>
          <div>
            <b>Tải tệp âm thanh từ thiết bị</b>
            <small>Hỗ trợ file MP3, M4A, WAV, WebM ghi âm sẵn</small>
          </div>
          <span>›</span>
        </div>
        <small style={{ fontWeight: 800, display: "block", marginBottom: 4 }}>
          HOẶC THỬ NHANH CÂU LỆNH MẪU
        </small>
        {[
          "🍜 Ăn sáng phở 65k tiền mặt",
          "⛽ Đổ xăng 80k thẻ Vietcombank",
          "☕ Mua cà phê Highland 55k",
        ].map((prompt) => (
          <button
            key={prompt}
            type="button"
            className={styles.mQp}
            onClick={() => setStatusText(`Đã nhận: ${prompt}`)}
          >
            {prompt}
          </button>
        ))}
      </div>
    </ScaledPhone>
  );
}

export function MockChartPhone() {
  const bars = [
    ["Nhà cửa & Tiền thuê", 60, "8.500.000"],
    ["Mua sắm & Đồ dùng", 15, "2.140.000"],
    ["Hóa đơn & Tiện ích", 11, "1.675.000"],
    ["Ăn uống & Cà phê", 11, "1.625.000"],
    ["Giải trí & Du lịch", 2, "260.000"],
  ] as const;

  return (
    <ScaledPhone label="Biểu đồ được tạo trong chat AI" className={styles.mockPhoneCompact}>
      <RubyHeader />
      <div className={styles.mBd}>
        <div className={`${styles.mBub} ${styles.mBubMe}`}>đi uống cafe 55k !!!</div>
        <div className={styles.mRowAv}>
          <MascotPortrait id="ruby" alt="Ruby" size={34} />
          <div className={styles.mBub}>
            Tôi đã tạo bản nháp giao dịch. Đi uống cafe -55.000 ₫ đã hủy.
          </div>
        </div>
        <div className={`${styles.mBub} ${styles.mBubMe}`}>
          Hôm nay ăn trưa 65000 đồng bằng Tiền Mặt Sẵn Có
        </div>
        <div className={styles.mTopc}>
          <div className={styles.mTopcHead}>
            <span>📊 TOP DANH MỤC CHI TIÊU · Ví Chi Tiêu Cá Nhân</span>
          </div>
          {bars.map(([name, w, amt]) => (
            <div key={name} className={styles.mBi}>
              <div>
                <span>{name}</span>
                <span>{w}% · {amt} ₫</span>
              </div>
              <i style={{ "--w": `${w}%` } as React.CSSProperties} />
            </div>
          ))}
        </div>
        <div className={styles.mRowAv}>
          <MascotPortrait id="ruby" alt="Ruby" size={34} />
          <div className={styles.mBub} style={{ fontSize: 13 }}>
            Nhà cửa &amp; Tiền thuê đang chiếm 60% tổng chi. Nếu cắt giảm được phần này, bạn sẽ tiết kiệm rõ rệt! ✨
          </div>
        </div>
      </div>
      <QuickSuggestions />
    </ScaledPhone>
  );
}

export function MockMascotSettingsPhone() {
  const [toneIdx, setToneIdx] = useState(1);
  const [showMascot, setShowMascot] = useState(true);

  const toneOptions = [
    { icon: "🌸", title: "Dịu dàng", desc: "Thấu cảm, động viên nhẹ nhàng và khích lệ tích cực." },
    { icon: "⚖", title: "Cân bằng", desc: "Khách quan, thực tế, phân tích tài chính dựa trên dữ liệu logic." },
    { icon: "🔥", title: "Cà khịa", desc: "Thẳng thắn, hài hước, châm biếm chi tiêu hoang phí để cảnh tỉnh." },
  ];

  return (
    <ScaledPhone label="Cài đặt linh vật AI" className={styles.mockPhoneCompact}>
      <div className={styles.mHd}>
        <i className={styles.mBack}>‹</i>
        <div>
          <b>Linh vật &amp; Nhân cách AI</b>
          <small>Tùy chỉnh trợ lý tài chính đồng hành</small>
        </div>
      </div>
      <div className={styles.mBd}>
        <div className={styles.mCard} style={{ textAlign: "center" }}>
          <div style={{ display: "flex", justifyContent: "center" }}>
            <MascotPortrait id="ruby" alt="Ruby" size={76} />
          </div>
          <div style={{ margin: "4px 0" }}>
            <span className={styles.mPill} style={{ background: "#e4efff", color: "#0a62bd" }}>
              CẤP BẬC TÀI CHÍNH
            </span>
          </div>
          <b style={{ fontSize: 18 }}>Ruby · Quý Cô Hưởng Thụ</b>
          <br />
          <small>Tài sản ròng: 160.000.500 ₫</small>
          <div className={styles.mCard} style={{ margin: "10px 0", background: "#f2f6fb", textAlign: "left", fontSize: 12.5 }}>
            ⚖ Đừng mua cái túi fake đó nữa. Quẹt thẻ mua hẳn đồ Auth đi cưng, bạn sẽ mừng.
          </div>
          <button type="button" className={styles.mBtnOk} style={{ width: "100%", padding: 12 }}>
            ⟳ Kiểm tra &amp; Đồng bộ tiến hóa
          </button>
        </div>

        <div className={styles.mLab}>CÀI ĐẶT HIỂN THỊ</div>
        <div className={`${styles.mCard} ${styles.mRow2}`}>
          <div>
            <b>Hiển thị linh vật Finora</b>
            <small>Linh vật đồng hành và đưa ra lời khuyên</small>
          </div>
          <button
            type="button"
            aria-label="Hiển thị linh vật"
            className={`${styles.switchBtn} ${showMascot ? styles.switchBtnOn : ""}`}
            onClick={() => setShowMascot((p) => !p)}
          />
        </div>

        <div className={styles.mLab}>PHONG CÁCH PHẢN HỒI (TONE)</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {toneOptions.map((opt, idx) => (
            <button
              key={opt.title}
              type="button"
              className={`${styles.mOpt} ${toneIdx === idx ? styles.mOptOn : ""}`}
              onClick={() => setToneIdx(idx)}
            >
              <i>{opt.icon}</i>
              <div>
                <b>
                  {opt.title}
                  {toneIdx === idx && <span className={styles.mBadge}>ĐANG CHỌN</span>}
                </b>
                <small>{opt.desc}</small>
              </div>
            </button>
          ))}
        </div>
      </div>
    </ScaledPhone>
  );
}
