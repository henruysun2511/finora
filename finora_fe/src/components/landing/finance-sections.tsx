"use client";

import { useState } from "react";
import LandingReveal from "./landing-reveal";
import {
  BUDGET_SUMMARY_LINES,
  USD_TO_VND_RATE,
} from "./landing-data";
import {
  CheckList,
  SectionHeading,
} from "./landing-primitives";
import styles from "./landing-sections.module.css";

const INITIAL_RECURRING = [
  { id: "salary", icon: "↑", bg: "#d9f2e4", name: "Lương công ty", amount: "+38tr", active: true },
  { id: "rent", icon: "↓", bg: "#ffe6e4", name: "Tiền thuê nhà", amount: "-8,5tr", active: true },
  { id: "netflix", icon: "↓", bg: "#ffe6e4", name: "Netflix", amount: "-260k", active: true },
];

const BUDGET_DONUT_ITEMS = [
  ["Ăn uống", 9.8, "#fc9f30"],
  ["Di chuyển", 2.8, "#00a19b"],
  ["Mua sắm", 6.9, "#df4b9d"],
  ["Hóa đơn", 13.5, "#6b55df"],
  ["Khác", 4.2, "#0072d5"],
] as const;

export function FinanceSections() {
  const [recurringList, setRecurringList] = useState(INITIAL_RECURRING);
  const [sharedEnabled, setSharedEnabled] = useState(true);
  const [usdInput, setUsdInput] = useState("100");
  const [loanPaid, setLoanPaid] = useState(false);
  const [lanAnhAgreed, setLanAnhAgreed] = useState(false);

  const parsedUsd = parseFloat(usdInput.replace(",", ".")) || 0;
  const convertedVnd = new Intl.NumberFormat("vi-VN").format(
    Math.round(parsedUsd * USD_TO_VND_RATE),
  );

  const toggleRecurring = (id: string) => {
    setRecurringList((prev) =>
      prev.map((item) => (item.id === id ? { ...item, active: !item.active } : item)),
    );
  };

  const totalBudget = BUDGET_DONUT_ITEMS.reduce((acc, item) => acc + item[1], 0);
  let angle = -Math.PI / 2;
  const ringSlices = BUDGET_DONUT_ITEMS.map(([name, val, color]) => {
    const start = angle;
    const end = start + (val / totalBudget) * 2 * Math.PI;
    angle = end;
    const pt = (a: number, r: number) => [60 + r * Math.cos(a), 60 + r * Math.sin(a)];
    const [x1, y1] = pt(start, 56);
    const [x2, y2] = pt(end, 56);
    const [x3, y3] = pt(end, 34);
    const [x4, y4] = pt(start, 34);
    const largeArc = val / totalBudget > 0.5 ? 1 : 0;
    const d = `M${x1} ${y1}A56 56 0 ${largeArc} 1 ${x2} ${y2}L${x3} ${y3}A34 34 0 ${largeArc} 0 ${x4} ${y4}z`;
    return { name, val, color, d };
  });

  return (
    <>
      <section className={styles.financeHead} id="finance">
        <div className={styles.wrap}>
          <LandingReveal className={styles.financeHeadInner}>
            <div>
              <div className={styles.tag}>Tài chính toàn diện</div>
              <h2>
                Không còn bỏ sót
                <br />
                <span className={styles.accent}>dòng tiền nào.</span>
              </h2>
            </div>
            <p>
              Finora kết nối các nghiệp vụ quản lý tài chính thành một trải
              nghiệm xuyên suốt, từ mỗi giao dịch hàng ngày tới kế hoạch dài hạn.
            </p>
          </LandingReveal>
        </div>
      </section>

      <section style={{ padding: "0 0 88px", background: "#fff" }} id="wallets">
        <div className={styles.wrap}>
          <LandingReveal className={styles.bento}>
            <article className={styles.bentoCard}>
              <div className={styles.miniLabel}>Ví cá nhân</div>
              <h3>Mọi nguồn tiền, một nơi.</h3>
              <p>
                Quản lý tiền mặt, tài khoản ngân hàng và các ví khác; theo dõi
                tổng số dư, chi tiết giao dịch và điều chỉnh số dư.
              </p>
              <div className={styles.walletsArt}>
                <div className={styles.walletStack}>
                  <div className={styles.walletWidget}>
                    <small>TỔNG TÀI SẢN · MẪU</small>
                    <b>24,58 triệu ₫</b>
                  </div>
                  <div className={`${styles.walletWidget} ${styles.walletWidgetWhite}`}>
                    <small>Ngân hàng</small>
                    <b>19.800.000 ₫</b>
                  </div>
                  <div className={`${styles.walletWidget} ${styles.walletWidgetWhite}`}>
                    <small>Tiền mặt</small>
                    <b>4.780.000 ₫</b>
                  </div>
                </div>

                {/* ill 7: Chi tiết ví cá nhân */}
                <div className={styles.ill} role="group" aria-label="Chi tiết ví cá nhân">
                  <div className={styles.illHeaderGrad}>
                    <small>Ví chi tiêu cá nhân</small>
                    <b>170.000.000 ₫</b>
                  </div>
                  {[
                    ["🏛", "#dfeaf8", "Vietcombank", "55.000.000 ₫"],
                    ["🏛", "#fde3e3", "Techcombank", "100.000.000 ₫"],
                    ["💵", "#d9f2e4", "Tiền mặt", "8.000.000 ₫"],
                    ["👛", "#fde3ef", "Ví MoMo", "7.000.000 ₫"],
                  ].map(([icon, bg, name, amt]) => (
                    <div key={name} className={styles.illRow}>
                      <i className={styles.illIcon} style={{ background: bg }}>{icon}</i>
                      <span className={styles.illRowText}>{name}</span>
                      <b style={{ fontSize: 12.5 }}>{amt}</b>
                    </div>
                  ))}
                </div>
              </div>
            </article>

            <article className={`${styles.bentoCard} ${styles.bentoCardDark}`}>
              <div className={styles.miniLabel}>Ví &amp; quỹ nhóm</div>
              <h3>Minh bạch cùng nhau.</h3>
              <p>
                Chia sẻ ví với nhóm, quản lý thành viên và theo dõi tài chính
                chung ở cùng một nơi.
              </p>
              <div className={styles.sharedArt}>
                {/* ill 8: Ví và thành viên nhóm */}
                <div className={styles.ill} role="group" aria-label="Ví và thành viên nhóm" style={{ maxWidth: 230 }}>
                  <div className={styles.illHeaderGrad}>
                    <small>Ví chung · Quỹ nhóm</small>
                    <b style={{ fontSize: 17 }}>Quỹ Đầu Tư &amp; Gia Đình</b>
                  </div>
                  <div className={styles.illAvatars}>
                    {[
                      ["QT", "#0072d5"],
                      ["HM", "#00a86b"],
                      ["NA", "#fc9f30"],
                      ["LB", "#6b55df"],
                    ].map(([initials, bg]) => (
                      <i key={initials} style={{ background: bg }}>{initials}</i>
                    ))}
                  </div>
                  <div className={styles.illRow} style={{ marginTop: 6 }}>
                    <span className={styles.illRowText}>
                      Chuyển thành ví chung
                      <small>{sharedEnabled ? "3 thành viên đang theo dõi" : "Đang ở chế độ cá nhân"}</small>
                    </span>
                    <button
                      type="button"
                      aria-label="Chuyển thành ví chung"
                      aria-pressed={sharedEnabled}
                      className={`${styles.switchBtn} ${sharedEnabled ? styles.switchBtnOn : ""}`}
                      onClick={() => setSharedEnabled((p) => !p)}
                    />
                  </div>
                </div>

                <div className={styles.members}>
                  <div className={styles.member}>
                    <i className={styles.memberDot} /> Chủ ví
                  </div>
                  <div className={styles.member}>
                    <i className={styles.memberDot} /> Thành viên
                  </div>
                  <div className={styles.member}>
                    <i className={styles.memberDot} /> Lịch sử chung
                  </div>
                </div>
              </div>
            </article>
          </LandingReveal>

          <LandingReveal className={styles.miniGrid}>
            <article className={styles.miniFeature}>
              <div className={styles.miniIcon}>₫</div>
              <h4>Quản lý tài khoản</h4>
              <p>Tách nguồn tiền để kiểm soát số dư từng ví và tài khoản.</p>
            </article>
            <article className={styles.miniFeature}>
              <div
                className={styles.miniIcon}
                style={{ background: "#ede9ff", color: "#6b55df" }}
              >
                ↔
              </div>
              <h4>Chuyển tiền nội bộ</h4>
              <p>Theo dõi dòng tiền chuyển giữa các tài khoản và lịch sử chuyển.</p>
            </article>
            <article className={styles.miniFeature}>
              <div
                className={styles.miniIcon}
                style={{ background: "#e6f7f4", color: "#00a19b" }}
              >
                ◎
              </div>
              <h4>Ví dùng chung</h4>
              <p>Quản lý thành viên, quyền và hoạt động tài chính của nhóm.</p>
            </article>
          </LandingReveal>
        </div>
      </section>

      <section className={styles.sectionSoft} id="transactions">
        <div className={`${styles.wrap} ${styles.split} ${styles.splitReverse}`}>
          <LandingReveal className={styles.copy} direction="right">
            <div className={styles.tag}>Sổ giao dịch</div>
            <h2>
              Mỗi khoản thu chi,
              <br />
              <span className={styles.accent}>đều rõ ràng.</span>
            </h2>
            <p>
              Ghi nhận, chỉnh sửa và tổ chức giao dịch theo danh mục, thời gian,
              ví. Nắm được tiền đã đi đâu và đến từ đâu, thay vì phải ghi nhớ
              mọi thứ.
            </p>
            <CheckList
              items={[
                "Tạo, sửa, xóa giao dịch thu nhập và chi tiêu",
                "Danh mục và bộ lọc theo nhu cầu",
                "Tra cứu chi tiết và lịch sử giao dịch",
              ]}
            />
          </LandingReveal>

          <LandingReveal className={`${styles.visual} ${styles.transactionArt}`} direction="left">
            {/* ill 9: Sổ giao dịch Finora */}
            <div className={styles.ill} role="group" aria-label="Sổ giao dịch Finora">
              <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 750, marginBottom: 8 }}>
                <span>‹</span>
                <span>Tháng 11, 2026</span>
                <span>›</span>
              </div>
              <small className={styles.muted}>Thặng dư ròng tháng</small>
              <b style={{ fontSize: 23, color: "#00935d", display: "block", marginBottom: 10 }}>
                +32.115.000 ₫
              </b>
              <small className={styles.muted}>Tổng thu · 46,5 triệu</small>
              <div className={styles.illHb}>
                <i style={{ width: "100%", background: "#00a86b" }} />
              </div>
              <small className={styles.muted}>Tổng chi · 14,4 triệu</small>
              <div className={styles.illHb}>
                <i style={{ width: "31%", background: "#fc9f30" }} />
              </div>
              <small className={styles.muted}>14 giao dịch trong tháng</small>
            </div>

            <div className={styles.ledger}>
              <h4>Giao dịch gần đây</h4>
              <p>Dữ liệu minh họa</p>
              {[
                { name: "Cà phê", amount: "−45.000 ₫", positive: false },
                { name: "Nhận lương", amount: "+15.000.000 ₫", positive: true },
                { name: "Di chuyển", amount: "−100.000 ₫", positive: false },
                { name: "Mua sắm", amount: "−350.000 ₫", positive: false },
              ].map((row) => (
                <div key={row.name} className={styles.ledgerRow}>
                  <span>{row.name}</span>
                  <b className={row.positive ? styles.plus : styles.minus}>
                    {row.amount}
                  </b>
                </div>
              ))}
            </div>
          </LandingReveal>
        </div>
      </section>

      <section className={styles.section}>
        <div className={styles.wrap}>
          <SectionHeading
            tag="Công cụ dòng tiền"
            title="Ít thao tác lặp lại."
            accent="Nhiều thời gian hơn."
            description="Từ chi phí định kỳ đến tiền tệ, các công cụ chuyên biệt hỗ trợ những nhu cầu quản lý hàng ngày."
          />

          <LandingReveal className={styles.toolsGrid}>
            <article className={styles.toolCard}>
              <div>
                <div
                  className={styles.miniIcon}
                  style={{ background: "#e5f8ef", color: "#008c5a" }}
                >
                  ↻
                </div>
                <h3>Giao dịch định kỳ</h3>
                <p>Thiết lập các khoản lặp lại, theo dõi lịch và quản lý chu kỳ.</p>
              </div>
              <div className={`${styles.toolArt} ${styles.toolArtGreen}`}>
                <div className={styles.ill}>
                  <small className={styles.muted}>Chi phí định kỳ ước tính / tháng</small>
                  <b style={{ fontSize: 20, display: "block", marginBottom: 8 }}>
                    8.760.000 ₫
                  </b>
                  {recurringList.map((item) => (
                    <div key={item.id} className={styles.illRow}>
                      <i className={styles.illIcon} style={{ background: item.bg }}>
                        {item.icon}
                      </i>
                      <span className={styles.illRowText}>
                        {item.name}
                        <small>{item.active ? "Đang chạy" : "Tạm dừng"}</small>
                      </span>
                      <b style={{ fontSize: 12 }}>{item.amount}</b>
                      <button
                        type="button"
                        aria-label={`Chuyển trạng thái ${item.name}`}
                        aria-pressed={item.active}
                        className={`${styles.switchBtn} ${item.active ? styles.switchBtnOn : ""}`}
                        onClick={() => toggleRecurring(item.id)}
                      />
                    </div>
                  ))}
                </div>
              </div>
            </article>

            <article className={styles.toolCard}>
              <div>
                <div
                  className={styles.miniIcon}
                  style={{ background: "#ede9ff", color: "#6b55df" }}
                >
                  ↔
                </div>
                <h3>Đa tiền tệ</h3>
                <p>
                  Hỗ trợ chuyển tiền giữa nguồn tiền khác đơn vị tiền tệ, tra cứu
                  tỷ giá.
                </p>
              </div>
              <div className={styles.toolArt}>
                <div className={styles.ill}>
                  <small className={styles.muted}>Bạn chuyển đổi</small>
                  <div className={styles.fxBox}>
                    <span>$</span>
                    <input
                      aria-label="Số tiền USD"
                      inputMode="decimal"
                      value={usdInput}
                      onChange={(event) => setUsdInput(event.target.value)}
                    />
                    <span style={{ fontSize: 12 }}>USD</span>
                  </div>
                  <small className={styles.muted}>Quy đổi thành</small>
                  <div className={styles.fxBox} style={{ background: "#e8f2ff" }}>
                    <span>₫</span>
                    <b style={{ flex: 1 }}>{convertedVnd}</b>
                    <span style={{ fontSize: 12 }}>VND</span>
                  </div>
                  <small className={styles.muted}>1 USD = 26.036,55 VND</small>
                </div>
              </div>
            </article>

            <article className={styles.toolCard}>
              <div>
                <div
                  className={styles.miniIcon}
                  style={{ background: "#fff0dc", color: "#a46000" }}
                >
                  ◎
                </div>
                <h3>Danh mục dễ quản lý</h3>
                <p>
                  Tổ chức nguồn thu và khoản chi theo nhóm, giúp bộ lọc và báo
                  cáo có ý nghĩa hơn.
                </p>
              </div>
              <div className={`${styles.toolArt} ${styles.toolArtOrange}`}>
                <div style={{ width: "100%", maxWidth: 200, display: "grid", gap: 9 }}>
                  <div className={styles.flowStep}>
                    <span>₫</span> Thu nhập
                  </div>
                  <div className={styles.flowStep}>
                    <span>⌂</span> Nhà ở
                  </div>
                  <div className={styles.flowStep}>
                    <span>●</span> Ăn uống
                  </div>
                  <div className={styles.flowStep}>
                    <span>↗</span> Di chuyển
                  </div>
                </div>
              </div>
            </article>
          </LandingReveal>
        </div>
      </section>

      <section className={styles.sectionSoft} id="planning">
        <div className={`${styles.wrap} ${styles.split}`}>
          <LandingReveal className={styles.copy} direction="left">
            <div className={styles.tag}>Ngân sách</div>
            <h2>
              Chi tiêu theo <span className={styles.accent}>kế hoạch.</span>
            </h2>
            <p>
              Đặt hạn mức cho từng danh mục, theo dõi mức sử dụng theo chu kỳ và
              nhận cảnh báo khi có dấu hiệu vượt ngân sách.
            </p>
            <CheckList
              items={[
                "Tạo ngân sách theo nhóm chi tiêu và khoảng thời gian",
                "Theo dõi hạn mức, chu kỳ và chuyển tiếp (rollover)",
                "Nhắc nhở khi ngân sách tiến gần giới hạn",
              ]}
            />
          </LandingReveal>

          <LandingReveal className={styles.budgetScene} direction="right">
            {/* ill 12: Ngân sách SVG donut */}
            <div className={styles.ill} role="group" aria-label="Ngân sách trong Finora">
              <svg className={styles.illBudgetRing} viewBox="0 0 120 120">
                {ringSlices.map((slice) => (
                  <path
                    key={slice.name}
                    d={slice.d}
                    fill={slice.color}
                    stroke="#fff"
                    strokeWidth={2}
                  >
                    <title>{`${slice.name}: ${slice.val} triệu`}</title>
                  </path>
                ))}
                <text x={60} y={58} textAnchor="middle" fontSize={9} fill="#6b8296">
                  Ngân sách
                </text>
                <text x={60} y={72} textAnchor="middle" fontSize={13} fontWeight={800} fill="#00243b">
                  37,2 tr
                </text>
              </svg>
              <div className={styles.illLegend}>
                {BUDGET_DONUT_ITEMS.map(([name, val, color]) => (
                  <span key={name}>
                    <i style={{ background: color }} />
                    {name} {val}tr
                  </span>
                ))}
              </div>
            </div>

            <div className={styles.budgetBox}>
              {BUDGET_SUMMARY_LINES.map((line) => (
                <div key={line.label} className={styles.budgetLine}>
                  <div className={styles.budgetRow}>
                    <span>{line.label}</span>
                    <span>{line.percent}%</span>
                  </div>
                  <small>{line.detail}</small>
                  <div
                    className={styles.progress}
                    style={{ "--w": `${line.percent}%`, "--c": line.color } as React.CSSProperties}
                  >
                    <span />
                  </div>
                </div>
              ))}
              <p className={`${styles.small} ${styles.muted}`}>Dữ liệu minh họa</p>
            </div>
          </LandingReveal>
        </div>
      </section>

      <section className={styles.section} id="split-loans">
        <div className={styles.wrap}>
          <SectionHeading
            tag="Nợ & chia tiền"
            title="Rành mạch mọi"
            accent="khoản phải trả."
            description="Theo dõi các khoản vay, khoản cho vay và việc chia chi phí nhiều người, không cần sổ giấy hay bảng tính rời."
          />

          <div className={styles.financeSplit}>
            <LandingReveal className={styles.largeCard} direction="left">
              <div className={styles.largeCardCopy}>
                <h3>Sổ nợ &amp; khoản vay</h3>
                <p>
                  Ghi nhận khoản vay hoặc cho vay; theo dõi số còn lại, khoản
                  thanh toán và tiến độ trả nợ theo từng lần.
                </p>
              </div>
              <div className={styles.phoneArea}>
                {/* ill 13: Sổ nợ */}
                <div className={styles.ill} role="group" aria-label="Quản lý khoản vay và sổ nợ">
                  <div className={styles.illRow} style={{ alignItems: "flex-start" }}>
                    <i className={styles.illIcon} style={{ background: "#ffe6e4" }}>⚠</i>
                    <span className={styles.illRowText}>
                      Techcombank
                      <small>
                        Đi vay · <span className={`${styles.illPill} ${styles.illPillDanger}`}>Quá hạn 1 ngày</span>
                      </small>
                      <div className={styles.illHb}>
                        <i style={{ width: loanPaid ? "75%" : "50%", background: loanPaid ? "#00a86b" : "#e0383e" }} />
                      </div>
                    </span>
                    <b style={{ fontSize: 12.5 }}>10.000.000 ₫</b>
                  </div>
                  <div style={{ textAlign: "right", marginBottom: 8 }}>
                    <button
                      type="button"
                      className={styles.illGoBtn}
                      style={{ background: loanPaid ? "#00a86b" : undefined }}
                      onClick={() => setLoanPaid((p) => !p)}
                    >
                      {loanPaid ? "✓ Đã ghi lần trả" : "＋ Trả nợ"}
                    </button>
                  </div>
                  <div className={styles.illRow}>
                    <i className={styles.illIcon} style={{ background: "#fff0d6" }}>↗</i>
                    <span className={styles.illRowText}>
                      Hoàng Văn Minh
                      <small>Cho vay · hạn 31/12/2026</small>
                      <div className={styles.illHb}>
                        <i style={{ width: "35%", background: "#0072d5" }} />
                      </div>
                    </span>
                    <b style={{ fontSize: 12.5 }}>8.000.000 ₫</b>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <span className={`${styles.illGoBtn} ${styles.illGoBtnMuted}`} style={{ display: "inline-block" }}>
                      ⏰ Nhắc nợ
                    </span>
                  </div>
                </div>

                <div className={styles.flow}>
                  <div className={styles.flowStep}>
                    <span>1</span> Tạo khoản nợ
                  </div>
                  <div className={styles.flowStep}>
                    <span>2</span> Ghi nhận lần trả
                  </div>
                  <div className={styles.flowStep}>
                    <span>3</span> Theo dõi số còn lại
                  </div>
                </div>
              </div>
            </LandingReveal>

            <LandingReveal className={styles.largeCard} direction="right">
              <div className={styles.largeCardCopy}>
                <h3>Chia tiền theo nhóm</h3>
                <p>
                  Tạo khoản chia, điều chỉnh phần của từng người, nhận phản hồi,
                  thương lượng và hoàn tất khi thống nhất.
                </p>
              </div>
              <div className={styles.phoneArea} style={{ background: "#e8f7f5" }}>
                {/* ill 14: Chia tiền nhóm */}
                <div className={styles.ill} role="group" aria-label="Chi tiết chia tiền">
                  <small className={styles.muted}>Tổng hóa đơn · Chia đều</small>
                  <b style={{ fontSize: 22, display: "block", marginBottom: 6 }}>
                    1.200.000 ₫
                  </b>
                  <small style={{ fontWeight: 700, color: "#0072d5", display: "block" }}>
                    {lanAnhAgreed
                      ? "2/2 bạn bè đã đồng ý. Có thể chốt phiên!"
                      : "1/2 bạn bè đã đồng ý"}
                  </small>
                  <div className={styles.illHb}>
                    <i style={{ width: lanAnhAgreed ? "100%" : "50%", background: "#0072d5" }} />
                  </div>
                  <div className={styles.illRow}>
                    <i className={styles.illIcon} style={{ background: "#0072d5", color: "#fff", fontSize: 11, fontWeight: 800 }}>QT</i>
                    <span className={styles.illRowText}>Quản trị viên<small>400.000 ₫</small></span>
                    <span className={styles.illPill}>Đã chi trả</span>
                  </div>
                  <div className={styles.illRow}>
                    <i className={styles.illIcon} style={{ background: "#00a86b", color: "#fff", fontSize: 11, fontWeight: 800 }}>HM</i>
                    <span className={styles.illRowText}>Hoàng Văn Minh<small>400.000 ₫</small></span>
                    <span className={styles.illPill}>Đã đồng ý</span>
                  </div>
                  <div className={styles.illRow}>
                    <i className={styles.illIcon} style={{ background: "#fc9f30", color: "#fff", fontSize: 11, fontWeight: 800 }}>NA</i>
                    <span className={styles.illRowText}>Lan Anh<small>400.000 ₫</small></span>
                    <button
                      type="button"
                      className={`${styles.illPill} ${lanAnhAgreed ? "" : styles.illPillWarn}`}
                      onClick={() => setLanAnhAgreed((p) => !p)}
                    >
                      {lanAnhAgreed ? "Đã đồng ý" : "Đang chờ"}
                    </button>
                  </div>
                  <small className={styles.muted} style={{ marginTop: 6, display: "block" }}>
                    Bấm “Đang chờ” để mô phỏng đồng ý.
                  </small>
                </div>

                <div className={styles.flow}>
                  <div className={styles.flowStep}>
                    <span>1</span> Phân bổ chi phí
                  </div>
                  <div className={styles.flowStep}>
                    <span>2</span> Phản hồi
                  </div>
                  <div className={styles.flowStep}>
                    <span>3</span> Thống nhất
                  </div>
                  <div className={styles.flowStep}>
                    <span>4</span> Hoàn tất
                  </div>
                </div>
              </div>
            </LandingReveal>
          </div>
        </div>
      </section>
    </>
  );
}
