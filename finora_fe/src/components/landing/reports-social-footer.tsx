"use client";

import Image from "next/image";
import { useState } from "react";
import LandingReveal from "./landing-reveal";
import { mascots } from "./mascot-data";
import {
  DASHBOARD_PERIODS,
  DASHBOARD_SHARE_COLORS,
  DASHBOARD_SHARE_NAMES,
  REPORT_METRICS,
  SOCIAL_ITEMS,
  WEEKDAY_LABELS,
  type DashboardPeriodKey,
} from "./landing-data";
import { MascotPortrait, SectionHeading } from "./landing-primitives";
import styles from "./landing-sections.module.css";

const formatShort = (n: number) => String(Math.round(n * 10) / 10).replace(".", ",");
const sum = (values: readonly number[]) => values.reduce((acc, item) => acc + item, 0);

function buildPoints(values: readonly number[], width: number, height: number, maxVal: number, padLeft: number) {
  return values.map((val, idx) => [
    padLeft + (idx * (width - padLeft - 8)) / Math.max(1, values.length - 1),
    10 + (height - 30) * (1 - val / maxVal),
  ] as const);
}

function SvgGrid({
  width,
  height,
  maxVal,
  padLeft,
}: {
  width: number;
  height: number;
  maxVal: number;
  padLeft: number;
}) {
  return (
    <>
      {[0, 0.5, 1].map((tick) => {
        const y = 10 + (height - 30) * (1 - tick);
        return (
          <g key={tick}>
            <line x1={padLeft} x2={width - 6} y1={y} y2={y} stroke="#dbe7f1" />
            <text x={padLeft - 4} y={y + 3} textAnchor="end" fontSize={9} fill="#6b8296">
              {formatShort(maxVal * tick)}
            </text>
          </g>
        );
      })}
    </>
  );
}

export { ReportsSection, SocialSection, SettingsAndLineupSection, LandingFooter };

function ReportsSection() {
  const [period, setPeriod] = useState<DashboardPeriodKey>("Tháng");
  const [selectedSlice, setSelectedSlice] = useState<number | null>(null);

  const data = DASHBOARD_PERIODS[period];
  const periodKeys = Object.keys(DASHBOARD_PERIODS) as DashboardPeriodKey[];
  const periodIdx = periodKeys.indexOf(period);

  // Line chart metrics
  const lineW = 620;
  const lineH = 150;
  const lineMax = Math.max(...data.income, ...data.expense) * 1.15 || 1;
  const incPts = buildPoints(data.income, lineW, lineH, lineMax, 24);
  const expPts = buildPoints(data.expense, lineW, lineH, lineMax, 24);
  const pathOf = (pts: readonly (readonly [number, number])[]) =>
    pts.map((p, idx) => `${idx ? "L" : "M"}${p[0]} ${p[1]}`).join("");

  // Donut chart slices
  const totalShare = sum(data.shares);
  let angle = -Math.PI / 2;
  const donutSlices = data.shares.map((val, idx) => {
    const start = angle;
    const end = start + (val / totalShare) * 2 * Math.PI;
    angle = end;
    const pt = (a: number, r: number) => [60 + r * Math.cos(a), 60 + r * Math.sin(a)];
    const [x1, y1] = pt(start, 56);
    const [x2, y2] = pt(end, 56);
    const [x3, y3] = pt(end, 34);
    const [x4, y4] = pt(start, 34);
    const largeArc = val / totalShare > 0.5 ? 1 : 0;
    const d = `M${x1} ${y1}A56 56 0 ${largeArc} 1 ${x2} ${y2}L${x3} ${y3}A34 34 0 ${largeArc} 0 ${x4} ${y4}z`;
    return { d, val, idx };
  });

  // Weekly bars
  const weekdayWeights = [0.6, 0.9, 0.7, 1.4, 1, 1.9, 1.5];
  const totalExpense = sum(data.expense);
  const weekdayValues = weekdayWeights.map((w) => (w * totalExpense) / sum(weekdayWeights));
  const weekdayMax = Math.max(...weekdayValues) * 1.15 || 1;

  // Savings gauge
  const totalIncome = sum(data.income) || 1;
  const savingRate = Math.max(0, Math.min(100, ((totalIncome - totalExpense) / totalIncome) * 100));
  const gaugePt = (ratio: number, r = 70) => [
    100 + r * Math.cos(Math.PI + ratio * Math.PI),
    95 + r * Math.sin(Math.PI + ratio * Math.PI),
  ];
  const [gx, gy] = gaugePt(savingRate / 100);
  const [tx1, ty1] = gaugePt(0.4, 70);
  const [tx2, ty2] = gaugePt(0.4, 84);

  // Net worth cumulative area
  const netWorthSeries = data.income.reduce<number[]>((acc, inc, i) => {
    const prev = i === 0 ? 14 : acc[i - 1];
    acc.push(prev + inc - data.expense[i]);
    return acc;
  }, []);
  const areaMax = Math.max(...netWorthSeries) * 1.1 || 1;
  const areaPts = buildPoints(netWorthSeries, 300, 140, areaMax, 24);

  // 50/30/20 rule stack
  const wantsPct = 30;
  const needsPct = Math.max(0, 100 - savingRate - wantsPct);

  // Heatmap deterministic opacity
  let seed = periodIdx * 7 + 3;
  const nextRand = () => {
    seed = (seed * 9301 + 49297) % 233280;
    return seed / 233280;
  };
  const heatmapCells = Array.from({ length: 5 }, (_, row) =>
    Array.from({ length: 7 }, (_, col) => {
      const val = nextRand() * (col > 4 ? 1.4 : 1);
      return { row, col, val };
    }),
  ).flat();

  return (
    <section className={styles.section} id="reports">
      <div className={styles.wrap}>
        <SectionHeading
          tag="Dashboard & báo cáo"
          title="Nhìn thấy bức tranh"
          accent="toàn cảnh."
          description="Hiểu tình hình tài chính thông qua dòng tiền, cơ cấu chi tiêu, sức khỏe ngân sách, nợ và tài sản ròng."
          centered
        />

        <LandingReveal className={styles.reportStage}>
          <div className={styles.reportTop}>
            <div>
              <h3>Những con số có ý nghĩa.</h3>
              <p>
                Số liệu mẫu mô phỏng các chỉ số chính trong Dashboard tài chính.
              </p>
            </div>
            <div className={styles.reportGrid}>
              {REPORT_METRICS.map((metric) => (
                <div key={metric.label} className={styles.reportMetric}>
                  <small>{metric.label}</small>
                  <b>{metric.value}</b>
                </div>
              ))}
            </div>
          </div>

          <div className={styles.dashboardCard}>
            <div className={styles.bdHead}>
              <b>Dashboard tài chính · dữ liệu mẫu</b>
              <div className={styles.chartTabs} role="group" aria-label="Chọn kỳ báo cáo">
                {periodKeys.map((key) => (
                  <button
                    key={key}
                    type="button"
                    className={period === key ? styles.active : ""}
                    onClick={() => {
                      setPeriod(key);
                      setSelectedSlice(null);
                    }}
                  >
                    {key}
                  </button>
                ))}
              </div>
            </div>

            <div className={styles.bdGrid}>
              <div className={`${styles.bdCell} ${styles.bdSpan2}`}>
                <h5>Dòng tiền thu – chi</h5>
                <small>Triệu ₫ theo từng mốc thời gian</small>
                <svg viewBox={`0 0 ${lineW} ${lineH}`}>
                  <SvgGrid width={lineW} height={lineH} maxVal={lineMax} padLeft={24} />
                  <path
                    d={`${pathOf(incPts)}L${incPts[incPts.length - 1][0]} ${lineH - 20}L${incPts[0][0]} ${lineH - 20}z`}
                    fill="#00a86b"
                    opacity={0.12}
                  />
                  <path d={pathOf(incPts)} fill="none" stroke="#00a86b" strokeWidth={2.5} strokeLinejoin="round" />
                  <path d={pathOf(expPts)} fill="none" stroke="#fc9f30" strokeWidth={2.5} strokeLinejoin="round" />
                  {incPts.map((pt, idx) => (
                    <circle key={`in-${idx}`} cx={pt[0]} cy={pt[1]} r={3.5} fill="#00a86b">
                      <title>{`${data.labels[idx]}: thu ${formatShort(data.income[idx])} tr`}</title>
                    </circle>
                  ))}
                  {expPts.map((pt, idx) => (
                    <circle key={`ex-${idx}`} cx={pt[0]} cy={pt[1]} r={3.5} fill="#fc9f30">
                      <title>{`${data.labels[idx]}: chi ${formatShort(data.expense[idx])} tr`}</title>
                    </circle>
                  ))}
                  {incPts.map((pt, idx) => (
                    <text key={`lbl-${idx}`} x={pt[0]} y={lineH - 6} textAnchor="middle" fontSize={9} fill="#6b8296">
                      {data.labels[idx]}
                    </text>
                  ))}
                </svg>
                <div className={styles.bdLegend}>
                  <span><i style={{ background: "#00a86b" }} />Thu nhập</span>
                  <span><i style={{ background: "#fc9f30" }} />Chi tiêu</span>
                </div>
              </div>

              <div className={styles.bdCell}>
                <h5>Cơ cấu chi tiêu</h5>
                <small>Bấm vào từng phần để xem chi tiết</small>
                <svg viewBox="0 0 120 120" style={{ maxWidth: 130, margin: "0 auto" }}>
                  {donutSlices.map((slice) => (
                    <path
                      key={slice.idx}
                      d={slice.d}
                      fill={DASHBOARD_SHARE_COLORS[slice.idx]}
                      stroke="#fff"
                      strokeWidth={2}
                      style={{ cursor: "pointer" }}
                      onClick={() => setSelectedSlice(slice.idx)}
                    >
                      <title>{`${DASHBOARD_SHARE_NAMES[slice.idx]} ${slice.val}%`}</title>
                    </path>
                  ))}
                  <text x={60} y={57} textAnchor="middle" fontSize={8.5} fill="#6b8296">
                    {selectedSlice !== null ? DASHBOARD_SHARE_NAMES[selectedSlice] : "Tổng chi"}
                  </text>
                  <text x={60} y={71} textAnchor="middle" fontSize={12} fontWeight={800} fill="#00243b">
                    {selectedSlice !== null ? `${data.shares[selectedSlice]}%` : `${formatShort(totalExpense)} tr`}
                  </text>
                </svg>
                <div className={styles.bdLegend} style={{ justifyContent: "center" }}>
                  {DASHBOARD_SHARE_NAMES.map((name, idx) => (
                    <span key={name}>
                      <i style={{ background: DASHBOARD_SHARE_COLORS[idx] }} />
                      {name} {data.shares[idx]}%
                    </span>
                  ))}
                </div>
              </div>

              <div className={styles.bdCell}>
                <h5>Chi theo ngày trong tuần</h5>
                <small>Cuối tuần chi nhiều hơn</small>
                <svg viewBox="0 0 300 140">
                  <SvgGrid width={300} height={140} maxVal={weekdayMax} padLeft={24} />
                  {weekdayValues.map((val, idx) => {
                    const x = 34 + idx * 38;
                    const h = (110 * val) / weekdayMax;
                    return (
                      <g key={WEEKDAY_LABELS[idx]}>
                        <rect
                          x={x}
                          y={120 - h}
                          width={26}
                          height={h}
                          rx={5}
                          fill={idx > 4 ? "#fc9f30" : "#0072d5"}
                        >
                          <title>{`${WEEKDAY_LABELS[idx]}: ${formatShort(val)} tr`}</title>
                        </rect>
                        <text x={x + 13} y={134} textAnchor="middle" fontSize={9} fill="#6b8296">
                          {WEEKDAY_LABELS[idx]}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              </div>

              <div className={styles.bdCell}>
                <h5>Tỷ lệ tích lũy</h5>
                <small>So với mục tiêu 40%</small>
                <svg viewBox="0 0 200 110">
                  <path
                    d="M30 95A70 70 0 0 1 170 95"
                    fill="none"
                    stroke="#dbe7f1"
                    strokeWidth={14}
                    strokeLinecap="round"
                  />
                  <path
                    d={`M30 95A70 70 0 0 1 ${gx} ${gy}`}
                    fill="none"
                    stroke={savingRate >= 40 ? "#00a86b" : "#fc9f30"}
                    strokeWidth={14}
                    strokeLinecap="round"
                  />
                  <line x1={tx1} y1={ty1} x2={tx2} y2={ty2} stroke="#00243b" strokeWidth={2} />
                  <text x={tx2} y={ty2 - 3} textAnchor="middle" fontSize={9} fill="#6b8296">
                    40%
                  </text>
                  <text x={100} y={90} textAnchor="middle" fontSize={24} fontWeight={800} fill="#00243b">
                    {formatShort(savingRate)}%
                  </text>
                  <text x={100} y={105} textAnchor="middle" fontSize={9} fill="#6b8296">
                    {savingRate >= 40 ? "Đạt mục tiêu" : "Chưa đạt mục tiêu 40%"}
                  </text>
                </svg>
              </div>

              <div className={styles.bdCell}>
                <h5>Tài sản ròng</h5>
                <small>Triệu ₫, tích lũy theo kỳ</small>
                <svg viewBox="0 0 300 140">
                  <defs>
                    <linearGradient id="finoraAreaGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#0072d5" stopOpacity={0.45} />
                      <stop offset="100%" stopColor="#0072d5" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <SvgGrid width={300} height={140} maxVal={areaMax} padLeft={24} />
                  <path
                    d={`${pathOf(areaPts)}L${areaPts[areaPts.length - 1][0]} 120L${areaPts[0][0]} 120z`}
                    fill="url(#finoraAreaGrad)"
                  />
                  <path d={pathOf(areaPts)} fill="none" stroke="#0072d5" strokeWidth={2.5} strokeLinejoin="round" />
                  {areaPts.map((pt, idx) => (
                    <circle key={idx} cx={pt[0]} cy={pt[1]} r={3} fill="#0072d5">
                      <title>{`${data.labels[idx]}: ${formatShort(netWorthSeries[idx])} tr`}</title>
                    </circle>
                  ))}
                  <text
                    x={areaPts[areaPts.length - 1][0]}
                    y={areaPts[areaPts.length - 1][1] - 8}
                    textAnchor="end"
                    fontSize={10}
                    fontWeight={800}
                    fill="#00243b"
                  >
                    {`${formatShort(netWorthSeries[netWorthSeries.length - 1])} tr`}
                  </text>
                </svg>
              </div>

              <div className={`${styles.bdCell} ${styles.bdSpan2}`}>
                <h5>Quy tắc 50/30/20</h5>
                <small>Thực tế so với mục tiêu</small>
                <svg viewBox="0 0 600 70">
                  {[
                    { y: 6, label: "Mục tiêu", values: [50, 30, 20] },
                    { y: 40, label: "Thực tế", values: [needsPct, wantsPct, savingRate] },
                  ].map((row) => {
                    let cursorX = 60;
                    const colors = ["#0072d5", "#fc9f30", "#00a86b"];
                    return (
                      <g key={row.label}>
                        <text x={0} y={row.y + 11} fontSize={9.5} fill="#6b8296">
                          {row.label}
                        </text>
                        {row.values.map((v, i) => {
                          const w = Math.max(0, v * 4.6);
                          const x = cursorX;
                          cursorX += w + 2;
                          return (
                            <g key={i}>
                              <rect x={x} y={row.y} width={w} height={16} rx={4} fill={colors[i]} />
                              {v > 8 && (
                                <text
                                  x={x + w / 2}
                                  y={row.y + 11}
                                  textAnchor="middle"
                                  fontSize={9}
                                  fontWeight={700}
                                  fill="#fff"
                                >
                                  {`${Math.round(v)}%`}
                                </text>
                              )}
                            </g>
                          );
                        })}
                      </g>
                    );
                  })}
                </svg>
                <div className={styles.bdLegend}>
                  <span><i style={{ background: "#0072d5" }} />Thiết yếu</span>
                  <span><i style={{ background: "#fc9f30" }} />Mong muốn</span>
                  <span><i style={{ background: "#00a86b" }} />Tiết kiệm</span>
                </div>
              </div>

              <div className={styles.bdCell}>
                <h5>Bản đồ nhiệt chi tiêu</h5>
                <small>Theo tuần và ngày</small>
                <svg viewBox="0 0 300 126">
                  {WEEKDAY_LABELS.map((lbl, idx) => (
                    <text
                      key={lbl}
                      x={34 + idx * 38 + 14}
                      y={10}
                      textAnchor="middle"
                      fontSize={9}
                      fill="#6b8296"
                    >
                      {lbl}
                    </text>
                  ))}
                  {[1, 2, 3, 4, 5].map((w, row) => (
                    <text key={w} x={20} y={29 + row * 21} textAnchor="end" fontSize={9} fill="#6b8296">
                      {`W${w}`}
                    </text>
                  ))}
                  {heatmapCells.map((cell) => (
                    <rect
                      key={`${cell.row}-${cell.col}`}
                      x={34 + cell.col * 38}
                      y={16 + cell.row * 21}
                      width={28}
                      height={17}
                      rx={4}
                      fill="#0072d5"
                      opacity={0.12 + Math.min(cell.val, 1) * 0.85}
                    >
                      <title>{`Tuần ${cell.row + 1}: ${formatShort(cell.val * 0.8)} tr`}</title>
                    </rect>
                  ))}
                </svg>
                <div className={styles.bdLegend}>
                  <span>Nhạt: chi ít</span>
                  <span>Đậm: chi nhiều</span>
                </div>
              </div>
            </div>
          </div>
        </LandingReveal>
      </div>
    </section>
  );
}

function SocialSection() {
  const [liked, setLiked] = useState(false);

  return (
    <section className={styles.sectionSoft} id="social">
      <div className={styles.wrap}>
        <SectionHeading
          tag="Cộng đồng Finora"
          title="Quản lý tiền,"
          accent="không đơn độc."
          description="Kết nối với bạn bè và nhóm, trao đổi về những khoản chi chung, cập nhật hoạt động liên quan ngay trong ứng dụng."
          centered
        />

        <div className={styles.socialLook}>
          <LandingReveal className={styles.socialShot} direction="left">
            {/* ill 16: Bảng tin cộng đồng */}
            <div className={styles.ill} role="group" aria-label="Bảng tin cộng đồng">
              <div className={styles.illPostCard}>
                <span>📍 Uniqlo Vincom</span>
                <svg viewBox="0 0 120 120">
                  <rect x="22" y="40" width="76" height="70" rx="8" fill="#ffffff55" />
                  <path d="M42 52v-10a18 18 0 0 1 36 0v10" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" />
                </svg>
                <b>Mua sắm thời trang mùa đông</b>
              </div>
              <small className={styles.muted}>+890.000 ₫ · Mua sắm &amp; Đồ dùng</small>
              <div className={styles.illHeartRow}>
                <button
                  type="button"
                  className={`${styles.illHeartBtn} ${liked ? styles.illHeartBtnOn : ""}`}
                  onClick={() => setLiked((p) => !p)}
                >
                  {liked ? "♥ Đã thả tim" : "♡ Thả tim"}
                </button>
                <span className={styles.illHeartBtn}>💬 Nhắn tin</span>
              </div>
            </div>

            {/* ill 17: Nhắn tin trong Finora */}
            <div className={styles.ill} role="group" aria-label="Nhắn tin trong Finora">
              <small className={styles.muted} style={{ textAlign: "center", display: "block" }}>
                Lan Anh · hôm nay
              </small>
              <div className={styles.illChatBubble}>
                Hôm tiệc BBQ vui quá, tối nay mình ck lại 400k nha!
              </div>
              <svg viewBox="0 0 250 120" style={{ width: "100%", borderRadius: 14, display: "block", margin: "8px 0" }}>
                <rect width="250" height="120" fill="#ffe9c9" />
                <circle cx="205" cy="30" r="20" fill="#ffc86b" />
                <path d="M95 36h60l-7 68q-1 6-7 6h-32q-6 0-7-6z" fill="#fff" stroke="#8a5a2b" strokeWidth="4" />
                <path d="M99 64h52l-4 40h-44z" fill="#c98a52" />
                <circle cx="116" cy="94" r="5" fill="#4a2f1a" />
                <circle cx="134" cy="98" r="5" fill="#4a2f1a" />
                <path d="M125 36l14-30" stroke="#e0383e" strokeWidth="6" strokeLinecap="round" />
              </svg>
              <div className={styles.illChatBubble}>Ly trà sữa trông ngon quá! 😋</div>
              <div className={`${styles.illChatBubble} ${styles.illChatBubbleMe}`}>
                Hôm nào mình ghé cùng nhé! 😊
              </div>
            </div>
          </LandingReveal>

          <LandingReveal className={styles.socialInfo} direction="right">
            {SOCIAL_ITEMS.map((item) => (
              <article key={item.title}>
                <div
                  className={styles.miniIcon}
                  style={{ background: item.bg, color: item.color }}
                >
                  {item.icon}
                </div>
                <div>
                  <h4>{item.title}</h4>
                  <p>{item.description}</p>
                </div>
              </article>
            ))}
          </LandingReveal>
        </div>
      </div>
    </section>
  );
}

function SettingsAndLineupSection() {
  return (
    <>
      <section className={styles.lineupSection}>
        <div className={`${styles.wrap} ${styles.lineupWrap}`}>
          <div className={styles.tag}>FINORA · AI MASCOTS</div>
          <h2>
            Sẵn sàng để tiền bạc
            <br />
            nhẹ nhàng hơn?
          </h2>
          <p>
            Bắt đầu cùng Finora hôm nay — ghi chép dễ dàng, theo dõi chủ động và
            an tâm với những kế hoạch phía trước.
          </p>

          <div className={styles.lineupRow} role="list" aria-label="Bảy linh vật AI của Finora">
            {mascots.map((mascot) => (
              <div
                key={mascot.id}
                className={styles.lineupItem}
                role="listitem"
                aria-label={mascot.name}
              >
                <div className={styles.lineupAvatar}>
                  <MascotPortrait
                    id={mascot.id}
                    alt={`Linh vật ${mascot.name}`}
                    size={128}
                  />
                </div>
                <strong>{mascot.name}</strong>
              </div>
            ))}
          </div>

          <a className={styles.lineupCta} href="#text-ai">
            Bắt đầu miễn phí
          </a>
        </div>
      </section>
    </>
  );
}

function LandingFooter() {
  return (
    <footer className={`${styles.footer} ${styles.sectionsRoot}`}>
      <div className={`${styles.wrap} ${styles.footerWrap}`}>
        <a href="#dau-trang" className={styles.footerBrand} aria-label="Finora">
          <Image src="/landing/icon-512.png" alt="" width={32} height={32} />
          <span>
            fin<em>ora</em>
          </span>
        </a>

        <nav className={styles.footerLinks} aria-label="Liên kết chân trang">
          <a href="#finance">Tính năng</a>
          <a href="#ai">Trợ lý AI</a>
          <a href="#money-plans">Màn hình</a>
          <a href="#reports">Báo cáo</a>
        </nav>

        <span>Made by Nhat Huy</span>
      </div>
    </footer>
  );
}
