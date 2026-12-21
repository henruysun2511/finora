"use client";

import { useEffect, useState, type FormEvent } from "react";
import LandingReveal from "./landing-reveal";
import {
  ADVICE_SENSITIVITY_COPY,
  ADVICE_TONES,
  AI_QUERY_CASHFLOW,
  AI_QUERY_CATEGORIES,
  TEXT_EXAMPLES,
  type AdviceSensitivityKey,
  type AdviceToneKey,
} from "./landing-data";
import {
  CheckList,
  MascotPortrait,
  SectionHeading,
} from "./landing-primitives";
import {
  MockChartPhone,
  MockMascotSettingsPhone,
  MockOcrPhone,
  MockVoicePhone,
} from "./mock-screens";
import styles from "./landing-sections.module.css";
import AiIntroBanner from "./ai-intro-banner";

type PendingStatus = "pending" | "ok" | "cancel";

const WAVE_BARS = [
  22, 33, 21, 65, 87, 39, 56, 71, 25, 92, 68, 38, 17, 46, 84, 52, 35, 73, 96, 22,
  62, 44, 80, 29, 50, 68, 34, 72, 46, 23, 57, 35,
];

function parseVietnameseTransaction(raw: string):
  | {
      ok: true;
      amount: string;
      kind: "Chi tiêu" | "Thu nhập";
      category: string;
    }
  | { ok: false; error: string } {
  const msg = raw.trim();
  const exact = TEXT_EXAMPLES.find((item) => item.message === msg);
  if (exact) {
    return {
      ok: true,
      amount: exact.amount,
      kind: exact.kind,
      category: exact.category,
    };
  }

  const lower = msg.toLowerCase();
  const match = lower.match(
    /(\d+(?:[.,]\d+)*)\s*(triệu|nghìn|ngàn|k|đồng|vnd|₫|đ)?(?=\s|[.!?,]|$)/i,
  );
  if (!match) {
    return {
      ok: false,
      error: "Hãy nhập một số tiền trong câu, ví dụ: mua cà phê 45 nghìn.",
    };
  }

  const unit = (match[2] || "").toLowerCase();
  const value =
    unit === "triệu" || ["nghìn", "ngàn", "k"].includes(unit)
      ? Number(match[1].replace(",", ".")) * (unit === "triệu" ? 1_000_000 : 1_000)
      : Number(match[1].replace(/[.,]/g, ""));

  if (!Number.isFinite(value) || value <= 0 || value > 1e12) {
    return {
      ok: false,
      error: "Số tiền không phù hợp với demo. Vui lòng dùng một số tiền dương.",
    };
  }

  const kind: "Chi tiêu" | "Thu nhập" = /nhận|lương|thu nhập/.test(lower)
    ? "Thu nhập"
    : "Chi tiêu";

  const category =
    kind === "Thu nhập"
      ? /lương/.test(lower)
        ? "Lương"
        : "Khác"
      : /cà phê|ăn|uống|bánh|trà/.test(lower)
        ? "Ăn uống"
        : /xăng|xe|di chuyển/.test(lower)
          ? "Di chuyển"
          : /mua sắm|quần áo/.test(lower)
            ? "Mua sắm"
            : "Khác";

  return {
    ok: true,
    amount: `${new Intl.NumberFormat("vi-VN").format(Math.round(value))} ₫`,
    kind,
    category,
  };
}

export function AiSections() {
  return (
    <>
      <AiIntroBanner />
      <AiTextDemo />
      <AiOcrDemo />
      <AiVoiceDemo />
      <AiChartDemo />
      <AiAdviceDemo />
    </>
  );
}

function AiTextDemo() {
  const [selectedExample, setSelectedExample] = useState<string>("coffee");
  const [input, setInput] = useState(TEXT_EXAMPLES[0].message);
  const [userMsg, setUserMsg] = useState(TEXT_EXAMPLES[0].message);
  const [aiMsg, setAiMsg] = useState(
    "Mình đã nhận diện một giao dịch chi tiêu. Bạn kiểm tra lại thông tin rồi xác nhận nhé!",
  );
  const [draft, setDraft] = useState({
    amount: TEXT_EXAMPLES[0].amount,
    kind: TEXT_EXAMPLES[0].kind,
    category: TEXT_EXAMPLES[0].category,
  });
  const [status, setStatus] = useState<PendingStatus>("pending");
  const [feedback, setFeedback] = useState("");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const parsed = parseVietnameseTransaction(input);
    if (!parsed.ok) {
      setFeedback(parsed.error);
      return;
    }
    setUserMsg(input.trim());
    setDraft({
      amount: parsed.amount,
      kind: parsed.kind,
      category: parsed.category,
    });
    setAiMsg(
      `Mình đã nhận diện một giao dịch ${parsed.kind === "Thu nhập" ? "thu nhập" : "chi tiêu"}. Bạn kiểm tra lại thông tin rồi xác nhận nhé!`,
    );
    setStatus("pending");
    setFeedback("Kiểm tra thông tin trước khi xác nhận.");
  };

  return (
    <section className={styles.section} id="text-ai">
      <div className={`${styles.wrap} ${styles.split}`}>
        <LandingReveal className={styles.copy} direction="left">
          <div className={styles.tag}>AI · Văn bản</div>
          <h2>
            Ghi giao dịch.
            <br />
            <span className={styles.accent}>Chỉ bằng một câu nói.</span>
          </h2>
          <p>
            “Sáng nay uống cà phê hết 45 nghìn.” Ruby hiểu số tiền, loại giao
            dịch và danh mục, tạo pending action để bạn kiểm tra trước khi lưu.
          </p>
          <CheckList
            items={[
              "Hiểu ngữ cảnh từ câu nói tự nhiên",
              "Đề xuất số tiền, danh mục, ví và nội dung",
              "Xác nhận hoặc hủy thao tác; bạn luôn kiểm soát dữ liệu",
            ]}
          />
          <p className={styles.demoNote}>
            Chọn một câu mẫu hoặc nhập nội dung có số tiền đơn giản, rồi thử xác
            nhận thao tác trong khung minh họa.
          </p>
        </LandingReveal>

        <LandingReveal className={styles.visual} direction="right">
          <div className={styles.panel}>
            <div className={styles.panelHead}>
              <div className={styles.person}>
                <span className={styles.avatar}>
                  <MascotPortrait id="ruby" alt="Ruby" size={38} />
                </span>
                <div>
                  <strong>Trợ lý Ruby</strong>
                  <small>AI Assistant</small>
                </div>
              </div>
              <span className={styles.demoPill}>DEMO TƯƠNG TÁC</span>
            </div>

            <div className={styles.chatBody}>
              <div className={`${styles.chatBubble} ${styles.chatBubbleMe}`}>
                {userMsg}
              </div>
              <div className={styles.chatBubble}>{aiMsg}</div>

              <div className={styles.pending}>
                <div className={styles.pendingHeading}>
                  <span>◈ Thao tác chờ xác nhận</span>
                  <span
                    className={`${styles.state} ${
                      status === "ok"
                        ? styles.stateOk
                        : status === "cancel"
                          ? styles.stateCancel
                          : ""
                    }`}
                  >
                    {status === "ok"
                      ? "Đã xác nhận"
                      : status === "cancel"
                        ? "Đã hủy"
                        : "Pending"}
                  </span>
                </div>

                <div className={styles.dataGrid}>
                  <div>
                    <small>Số tiền</small>
                    <strong>{draft.amount}</strong>
                  </div>
                  <div>
                    <small>Loại</small>
                    <strong>{draft.kind}</strong>
                  </div>
                  <div>
                    <small>Danh mục</small>
                    <strong>{draft.category}</strong>
                  </div>
                  <div>
                    <small>Ví</small>
                    <strong>Tiền mặt</strong>
                  </div>
                </div>

                <div className={styles.actions}>
                  <button
                    type="button"
                    className={`${styles.btn} ${styles.btnSm}`}
                    disabled={status !== "pending"}
                    onClick={() => {
                      setStatus("ok");
                      setFeedback("✓ Đã xác nhận giao dịch mẫu. Không phát sinh giao dịch thật.");
                    }}
                  >
                    Xác nhận
                  </button>
                  <button
                    type="button"
                    className={`${styles.btn} ${styles.btnSm} ${styles.btnDanger}`}
                    disabled={status !== "pending"}
                    onClick={() => {
                      setStatus("cancel");
                      setFeedback("Đã hủy thao tác mẫu. Không có dữ liệu nào được lưu.");
                    }}
                  >
                    Hủy
                  </button>
                </div>
              </div>

              {feedback && (
                <div className={styles.small} aria-live="polite">
                  {feedback}
                </div>
              )}
            </div>

            <form className={styles.demoControls} onSubmit={handleSubmit}>
              <label htmlFor="text-example">Câu mẫu</label>
              <select
                id="text-example"
                className={styles.select}
                value={selectedExample}
                onChange={(event) => {
                  const id = event.target.value;
                  setSelectedExample(id);
                  const found = TEXT_EXAMPLES.find((ex) => ex.id === id);
                  if (found) setInput(found.message);
                }}
              >
                {TEXT_EXAMPLES.map((example) => (
                  <option key={example.id} value={example.id}>
                    {example.label}
                  </option>
                ))}
              </select>

              <div className={styles.composeRow}>
                <input
                  className={styles.chatInput}
                  aria-label="Nội dung giao dịch demo"
                  placeholder="Nhập giao dịch của bạn…"
                  value={input}
                  maxLength={160}
                  onChange={(event) => setInput(event.target.value)}
                />
                <button type="submit" className={`${styles.btn} ${styles.btnSm}`}>
                  Gửi ↑
                </button>
              </div>
            </form>
          </div>

          <p className={styles.demoNote}>
            Demo xử lý mẫu bằng quy tắc đơn giản trên trang, không gọi API AI và
            không ghi giao dịch thật.
          </p>
        </LandingReveal>
      </div>
    </section>
  );
}

function AiOcrDemo() {
  const [phase, setPhase] = useState<"idle" | "scanned" | "confirmed" | "cancelled">("idle");

  return (
    <section className={styles.sectionSoft} id="image-ai">
      <div className={`${styles.wrap} ${styles.split} ${styles.splitReverse}`}>
        <LandingReveal className={styles.copy} direction="right">
          <div className={styles.tag}>AI · Hình ảnh</div>
          <h2>
            Chụp hóa đơn.
            <br />
            <span className={styles.accent}>Không cần nhập lại.</span>
          </h2>
          <p>
            Gửi ảnh chứng từ hoặc hóa đơn từ thư viện. Finora nhận diện thông tin
            bằng OCR, giúp việc ghi lại các khoản chi trở nên tự nhiên hơn.
          </p>
          <CheckList
            items={[
              "Trích xuất nội dung và tổng tiền từ ảnh",
              "Đưa dữ liệu về dạng giao dịch có thể kiểm tra",
              "Chỉ lưu sau khi bạn xác nhận pending action",
            ]}
          />
        </LandingReveal>

        <LandingReveal className={styles.visual} direction="left">
          <div className={styles.featureStage}>
            <div className={styles.stagePair}>
              <div className={styles.receipt} aria-label="Hóa đơn minh họa">
                <h4>FINORA CAFÉ</h4>
                <div style={{ textAlign: "center" }}>
                  HÓA ĐƠN MẪU
                  <br />
                  20/12 · 08:35
                </div>
                <div className={styles.dashed} />
                <div className={styles.rline}>
                  <span>Cà phê sữa</span>
                  <span>45.000</span>
                </div>
                <div className={styles.rline}>
                  <span>Bánh mì</span>
                  <span>30.000</span>
                </div>
                <div className={styles.dashed} />
                <div className={`${styles.rline} ${styles.rtotal}`}>
                  <span>TỔNG</span>
                  <span>75.000</span>
                </div>
                <div style={{ textAlign: "center", marginTop: 13 }}>
                  Cảm ơn quý khách!
                </div>
              </div>

              <MockOcrPhone />
            </div>

            <div className={styles.ocrOutput}>
              <b>Hóa đơn · 75.000 ₫</b>
              <p>
                {phase === "scanned"
                  ? "Pending action: Chi tiêu · Ăn uống · Tiền mặt · 75.000 ₫."
                  : phase === "confirmed" || phase === "cancelled"
                    ? "Không có giao dịch thật được tạo."
                    : "Bấm nhận diện để tạo đề xuất giao dịch từ hóa đơn mẫu."}
              </p>

              <div className={styles.actions}>
                {phase !== "scanned" ? (
                  <button
                    type="button"
                    className={`${styles.btn} ${styles.btnSm}`}
                    onClick={() => setPhase("scanned")}
                  >
                    {phase === "idle" ? "Nhận diện hóa đơn" : "Thử lại"}
                  </button>
                ) : (
                  <>
                    <button
                      type="button"
                      className={`${styles.btn} ${styles.btnSm}`}
                      onClick={() => setPhase("confirmed")}
                    >
                      Xác nhận
                    </button>
                    <button
                      type="button"
                      className={`${styles.btn} ${styles.btnSm} ${styles.btnDanger}`}
                      onClick={() => setPhase("cancelled")}
                    >
                      Hủy
                    </button>
                  </>
                )}
              </div>

              {phase !== "idle" && (
                <div className={styles.ocrLive} aria-live="polite">
                  {phase === "scanned"
                    ? "✓ Đã nhận diện dữ liệu mẫu. Chờ xác nhận."
                    : phase === "confirmed"
                      ? "✓ Đã xác nhận giao dịch mẫu."
                      : "Đã hủy thao tác mẫu."}
                </div>
              )}
            </div>
          </div>
          <p className={styles.demoNote}>
            Giao diện minh họa kết hợp hóa đơn mẫu và ảnh chụp màn hình thật từ ứng dụng.
          </p>
        </LandingReveal>
      </div>
    </section>
  );
}

function AiVoiceDemo() {
  const [simulating, setSimulating] = useState(false);
  const [tried, setTried] = useState(false);
  const [status, setStatus] = useState<PendingStatus>("pending");
  const [note, setNote] = useState(
    "Demo mô phỏng quá trình STT, không bật microphone hoặc ghi âm thật.",
  );

  useEffect(() => {
    if (!simulating) return;
    const timer = window.setTimeout(() => {
      setSimulating(false);
      setTried(true);
      setStatus("pending");
      setNote("Đã mô phỏng transcript và pending action.");
    }, 950);
    return () => window.clearTimeout(timer);
  }, [simulating]);

  return (
    <section className={styles.section} id="voice-ai">
      <div className={`${styles.wrap} ${styles.split}`}>
        <LandingReveal className={styles.copy} direction="left">
          <div className={styles.tag}>AI · Âm thanh</div>
          <h2>
            Bận rộn? <span className={styles.accent}>Cứ nói.</span>
          </h2>
          <p>
            Không cần gõ từng chữ. Ghi âm nội dung chi tiêu, để AI chuyển lời
            nói thành văn bản, nhận diện ý định và chuẩn bị giao dịch.
          </p>
          <CheckList
            items={[
              "Ghi âm và chuyển giọng nói thành văn bản (STT)",
              "Phân tích nội dung, số tiền và danh mục",
              "Xem transcript và xác nhận trước khi lưu",
            ]}
          />
        </LandingReveal>

        <LandingReveal className={styles.visual} direction="right">
          <div className={styles.audioPanel}>
            <div className={styles.audioWrap}>
              <MockVoicePhone />

              <div className={styles.waveCard}>
                <h4>Đoạn ghi âm mẫu</h4>
                <div
                  className={`${styles.wave} ${simulating ? styles.wavePlay : ""}`}
                  aria-hidden="true"
                >
                  {WAVE_BARS.map((height, index) => (
                    <i
                      key={index}
                      style={{ "--h": `${height}%`, "--i": index } as React.CSSProperties}
                    />
                  ))}
                </div>

                <div className={styles.waveFooter}>
                  <button
                    type="button"
                    className={`${styles.btn} ${styles.btnSm}`}
                    disabled={simulating}
                    onClick={() => {
                      setSimulating(true);
                      setNote("Đang mô phỏng chuyển giọng nói thành văn bản.");
                    }}
                  >
                    {simulating
                      ? "Đang mô phỏng…"
                      : tried
                        ? "↻ Thử lại"
                        : "▶ Mô phỏng STT"}
                  </button>
                  <small>{simulating ? "0:00" : "0:05"}</small>
                </div>

                <div className={styles.transcript}>
                  <strong>Transcript</strong>
                  <span>“Hôm nay đổ xăng hết 100 nghìn.”</span>
                </div>
              </div>
            </div>

            <div className={styles.pending}>
              <div className={styles.pendingHeading}>
                <span>◈ Thao tác chờ xác nhận</span>
                <span
                  className={`${styles.state} ${
                    status === "ok"
                      ? styles.stateOk
                      : status === "cancel"
                        ? styles.stateCancel
                        : ""
                  }`}
                >
                  {status === "ok"
                    ? "Đã xác nhận"
                    : status === "cancel"
                      ? "Đã hủy"
                      : "Pending"}
                </span>
              </div>
              <div className={styles.dataGrid}>
                <div>
                  <small>Số tiền</small>
                  <strong>100.000 ₫</strong>
                </div>
                <div>
                  <small>Loại</small>
                  <strong>Chi tiêu</strong>
                </div>
                <div>
                  <small>Danh mục</small>
                  <strong>Di chuyển</strong>
                </div>
                <div>
                  <small>Ví</small>
                  <strong>Tiền mặt</strong>
                </div>
              </div>
              <div className={styles.actions}>
                <button
                  type="button"
                  className={`${styles.btn} ${styles.btnSm}`}
                  disabled={status !== "pending"}
                  onClick={() => {
                    setStatus("ok");
                    setNote("✓ Đã xác nhận giao dịch mẫu. Không phát sinh giao dịch thật.");
                  }}
                >
                  Xác nhận
                </button>
                <button
                  type="button"
                  className={`${styles.btn} ${styles.btnSm} ${styles.btnDanger}`}
                  disabled={status !== "pending"}
                  onClick={() => {
                    setStatus("cancel");
                    setNote("Đã hủy thao tác mẫu. Không có dữ liệu nào được lưu.");
                  }}
                >
                  Hủy
                </button>
              </div>
            </div>

            <p className={styles.demoNote} aria-live="polite">
              {note}
            </p>
          </div>
        </LandingReveal>
      </div>
    </section>
  );
}

function AiChartDemo() {
  const [tab, setTab] = useState<"expense" | "cashflow">("expense");

  return (
    <section className={styles.chartSection} id="chart-ai">
      <div className={`${styles.wrap} ${styles.chartLayout}`}>
        <LandingReveal className={styles.copy} direction="left">
          <div className={styles.tag}>AI · Truy vấn dữ liệu</div>
          <h2>
            Hỏi về tiền.
            <br />
            <span className={styles.accent}>Nhận lại biểu đồ.</span>
          </h2>
          <p>
            Hỏi Ruby về lịch sử chi tiêu, thu nhập hoặc xu hướng tài chính của
            bạn. Câu trả lời đi kèm số liệu trực quan thay vì những dòng thống kê
            khó đọc.
          </p>
          <CheckList
            items={[
              "Truy vấn theo danh mục và thời gian",
              "Tổng hợp dữ liệu thu chi theo ngữ cảnh",
              "Trực quan hóa bằng biểu đồ",
            ]}
          />
          <div className={styles.queryPrompt}>
            Ví dụ: “Tôi đã chi tiêu nhiều nhất cho khoản nào tháng này?”
          </div>
        </LandingReveal>

        <LandingReveal className={styles.visual} direction="right">
          <div className={styles.chartCard}>
            <div className={styles.chartTop}>
              <strong>✦ Phân tích từ Ruby</strong>
              <div className={styles.chartTabs} role="group" aria-label="Chọn loại phân tích">
                <button
                  type="button"
                  className={tab === "expense" ? styles.active : ""}
                  aria-pressed={tab === "expense"}
                  onClick={() => setTab("expense")}
                >
                  Chi theo danh mục
                </button>
                <button
                  type="button"
                  className={tab === "cashflow" ? styles.active : ""}
                  aria-pressed={tab === "cashflow"}
                  onClick={() => setTab("cashflow")}
                >
                  Dòng tiền
                </button>
              </div>
            </div>

            <div className={styles.chartAnswer} aria-live="polite">
              {tab === "expense"
                ? "Ăn uống là nhóm chi lớn nhất trong dữ liệu mẫu tháng này, chiếm 42% tổng chi."
                : "Dòng tiền ròng trong tháng mẫu tăng dần; tuần 4 có chênh lệch thu chi cao nhất."}
            </div>

            <div className={styles.chartBody}>
              {tab === "expense" ? (
                <>
                  <div className={styles.donut}>
                    <div>
                      <small>Tổng chi</small>
                      <b>5,0 triệu</b>
                    </div>
                  </div>
                  <div className={styles.legend}>
                    {AI_QUERY_CATEGORIES.map((item) => (
                      <div key={item.label}>
                        <i style={{ background: item.color }} />
                        <span>{item.label}</span>
                        <b>{item.percent}%</b>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <div
                  className={styles.barChart}
                  role="img"
                  aria-label="Dòng tiền ròng theo tuần: 1,2; 1,8; 2,5; 4,5 triệu đồng"
                >
                  {AI_QUERY_CASHFLOW.map((bar) => (
                    <div key={bar.week} className={styles.barGroup}>
                      <b>{bar.valueLabel}</b>
                      <div
                        className={styles.bar}
                        style={{ "--h": `${bar.height}%` } as React.CSSProperties}
                      />
                      <small>{bar.week}</small>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <p className={styles.demoNote}>
            Biểu đồ minh họa phản hồi AI bằng dữ liệu mẫu; không truy cập dữ liệu người dùng.
          </p>

          <div className={styles.sourcePreview}>
            <MockChartPhone />
            <span>Giao diện AI tạo biểu đồ trong ứng dụng. Chạm để thử.</span>
          </div>
        </LandingReveal>
      </div>
    </section>
  );
}

function AiAdviceDemo() {
  const [tone, setTone] = useState<AdviceToneKey>("balanced");
  const [sensitivity, setSensitivity] = useState<AdviceSensitivityKey>("anomaly");

  return (
    <section className={styles.section} id="advice">
      <div className={styles.wrap}>
        <SectionHeading
          tag="AI · Lời khuyên theo ngữ cảnh"
          title="Đúng lúc."
          accent="Đúng phong cách."
          description="Mascot đồng hành cùng bạn, nhận xét thói quen chi tiêu và gửi lời nhắc theo giọng điệu bạn chọn."
          centered
        />

        <div className={styles.adviceGrid}>
          <LandingReveal className={styles.adviceScene} direction="left">
            <div className={styles.adviceRow}>
              <MascotPortrait id="ruby" alt="Ruby" size={120} />
              <div className={styles.speech} aria-live="polite">
                {ADVICE_TONES[tone].message}
              </div>
            </div>

            <div className={styles.contextCard}>
              <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 750 }}>
                <span>Ngân sách ăn uống</span>
                <span>80%</span>
              </div>
              <div className={styles.progress} style={{ "--w": "80%", "--c": "#fc9f30" } as React.CSSProperties}>
                <span />
              </div>
              <div className={`${styles.small} ${styles.muted}`} style={{ marginTop: 8 }}>
                1.600.000 ₫ / 2.000.000 ₫ · dữ liệu mẫu
              </div>
            </div>
          </LandingReveal>

          <LandingReveal className={styles.adviceControl} direction="right">
            <h3>Chọn cách Ruby trò chuyện</h3>
            <p>Cùng một tình huống, mỗi phong cách mang đến một cách phản hồi khác nhau.</p>

            <div className={styles.toneSwitch} role="group" aria-label="Phong cách AI">
              {(Object.keys(ADVICE_TONES) as AdviceToneKey[]).map((key) => (
                <button
                  key={key}
                  type="button"
                  className={tone === key ? styles.active : ""}
                  aria-pressed={tone === key}
                  onClick={() => setTone(key)}
                >
                  {ADVICE_TONES[key].label}
                </button>
              ))}
            </div>

            <label htmlFor="sensitivity-select">Độ nhạy của mascot</label>
            <select
              id="sensitivity-select"
              className={styles.select}
              value={sensitivity}
              onChange={(event) =>
                setSensitivity(event.target.value as AdviceSensitivityKey)
              }
            >
              {(Object.keys(ADVICE_SENSITIVITY_COPY) as AdviceSensitivityKey[]).map((key) => (
                <option key={key} value={key}>
                  {ADVICE_SENSITIVITY_COPY[key].label}
                </option>
              ))}
            </select>
            <p className={styles.small} style={{ marginTop: 10 }} aria-live="polite">
              {ADVICE_SENSITIVITY_COPY[sensitivity].info}
            </p>
            <div className={styles.sourcePreview}>
              <MockMascotSettingsPhone />
              <span>Giao diện cài đặt mascot trong ứng dụng. Chạm để thử.</span>
            </div>
          </LandingReveal>
        </div>
      </div>
    </section>
  );
}
