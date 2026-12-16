/* ============================================================
   Finora — js/mascots.js
   Pure data + utility (no DOM). 
   Exposes window.Finora with MASCOTS + getMascotByBalance()
   ============================================================ */
(function (global) {
  "use strict";

  var EXPRESSIONS = [
    "happy", "sad", "worried", "neutral", "excited",
    "confident", "surprised", "smug", "focused", "calm"
  ];

  var MASCOTS = {
    ash: {
      id: "ash", name: "Ash", tier: "Debt",
      state: "Số dư < 0",
      rangeLabel: "< 0 ₫",
      tagline: "Khó khăn nhưng sẽ hồi phục",
      quote: "Đang giai đoạn khó khăn, chúng ta sẽ cùng nhau gỡ dần nhé.",
      personality: "Nhút nhát, hài hước, đầy lạc quan dù túi rỗng.",
      skin: "#f6cba0", hair: "#6b4a2b", pupil: "#2b2220",
      primary: "#7e8a98", secondary: "#9c8b74", accent: "#c96f43",
      pants: "#7a6a58", shoe: "#4f5a64",
      hairStyle: "messy", outfit: "hoodie", expression: "worried",
      sweat: true, noHands: true,
      props: [{ t: "wallet", cls: "up", x: "4%", y: "42%" },
              { t: "coin", cls: "fall", x: "12%", y: "58%" },
              { t: "coin", cls: "fall delay", x: "7%", y: "52%" }],
      bubble: "Ai… ví rỗng mất rồi"
    },
    penny: {
      id: "penny", name: "Penny", tier: "Struggling",
      state: "0 – 999.999 ₫",
      rangeLabel: "0 – 999.999 ₫",
      tagline: "Kiên trì tiết kiệm",
      quote: "Mỗi đồng tiết kiệm được đều đáng quý.",
      personality: "Cẩn thận, tỉ mỉ, liên tục đếm từng đồng xu.",
      skin: "#f4cdA4", hair: "#8a5a2b", pupil: "#2b2220",
      primary: "#e8a24c", secondary: "#cfb89a", accent: "#c96f43",
      pants: "#8d7a63", shoe: "#b07a48",
      hairStyle: "pony", outfit: "sweater", expression: "focused",
      props: [{ t: "calc", x: "-2%", y: "40%" },
              { t: "piggy", x: "5%", y: "30%" },
              { t: "coinh", x: "20%", y: "44%" }],
      bubble: "Một đồng, hai đồng…"
    },
    sage: {
      id: "sage", name: "Sage", tier: "Getting By",
      state: "1.000.000 – 4.999.999 ₫",
      rangeLabel: "1M – 4,99M ₫",
      tagline: "Bắt đầu tăng trưởng",
      quote: "Chúng ta đang tiến bộ đều đặn.",
      personality: "Tích cực, chăm chỉ, luôn hướng về phía trước.",
      skin: "#f2c9a8", hair: "#3a2a1e", pupil: "#2b2220",
      primary: "#3fa66b", secondary: "#4c8a5f", accent: "#2e7d54",
      pants: "#5c4a3a", shoe: "#3c5a4a",
      hairStyle: "curly", outfit: "tee", expression: "happy",
      backpack: true, plantGrow: true,
      props: [{ t: "plant", cls: "grow", x: "5%", y: "26%" },
              { t: "notebook", x: "-1%", y: "50%" },
              { t: "coin", x: "24%", y: "40%" }],
      bubble: "Cây tiền đang lớn lên rồi!"
    },
    nora: {
      id: "nora", name: "Nora", tier: "Comfortable",
      state: "5.000.000 – 19.999.999 ₫",
      rangeLabel: "5M – 19,99M ₫",
      tagline: "Trợ lý AI chính của Finora",
      quote: "Bạn đang làm rất tốt.",
      personality: "Thân thiện, điềm tĩnh, tự tin, sẵn sàng hỗ trợ.",
      skin: "#f6cba0", hair: "#2e2a2e", pupil: "#2b2220",
      primary: "#6366f1", secondary: "#eef1ff", accent: "#f5c04a",
      pants: "#3c3f63", shoe: "#2f3060",
      hairStyle: "bob", outfit: "hoodie2", expression: "happy",
      pin: true,
      props: [{ t: "spark", x: "82%", y: "8%" },
              { t: "spark", cls: "gear", x: "4%", y: "26%" }],
      bubble: "Có tôi hỗ trợ bạn, yên tâm nhé ✦"
    },
    jade: {
      id: "jade", name: "Jade", tier: "Wealthy",
      state: "20.000.000 – 99.999.999 ₫",
      rangeLabel: "20M – 99M ₫",
      tagline: "Tiền bắt đầu làm việc cho bạn",
      quote: "Tài chính của bạn đang rất vững.",
      personality: "Tự tin, am hiểu, nhìn xa trông rộng.",
      skin: "#f0c39e", hair: "#2e2a1f", pupil: "#2b2220",
      primary: "#12876f", secondary: "#f2eee6", accent: "#d9b441",
      pants: "#22303c", shoe: "#1a232b",
      hairStyle: "neat", outfit: "blazer", expression: "confident",
      glasses: true,
      props: [{ t: "phone", x: "2%", y: "42%" },
              { t: "diamond", x: "84%", y: "24%" }],
      bubble: "Tiền nên tự sinh lời, đúng chứ?"
    },
    ruby: {
      id: "ruby", name: "Ruby", tier: "Rich",
      state: "100.000.000 – 499.999.999 ₫",
      rangeLabel: "100M – 499M ₫",
      tagline: "Xây dựng khối tài sản đáng kể",
      quote: "Bạn đang gây dựng sự giàu có nghiêm túc.",
      personality: "Điềm tĩnh, tinh tế, sang trọng.",
      skin: "#f2c9a8", hair: "#3a1a2e", pupil: "#2b2220",
      primary: "#7a1f3d", secondary: "#d9a441", accent: "#e8c15a",
      pants: "#5d1c35", shoe: "#8f5b2a",
      hairStyle: "updo", outfit: "dress", expression: "confident",
      crown: true,
      props: [{ t: "coins", x: "84%", y: "26%" },
              { t: "diamond", x: "6%", y: "38%" }],
      bubble: "Tiền không còn là nỗi lo nữa"
    },
    sterling: {
      id: "sterling", name: "Sterling", tier: "Tycoon",
      state: "≥ 500.000.000 ₫",
      rangeLabel: "≥ 500M ₫",
      tagline: "Đế chế tài chính",
      quote: "Nền tảng tài chính của bạn rất vững chắc.",
      personality: "Điềm tĩnh, cực tự tin, hơi kiêu nhưng vẫn thân thiện.",
      skin: "#f0c6a2", hair: "#b9c0ca", pupil: "#2b2220",
      primary: "#1c2438", secondary: "#11141f", accent: "#d9b45b",
      pants: "#1a2233", shoe: "#0f1420",
      hairStyle: "slick", outfit: "suit", expression: "smug",
      crown: true, noHands: true,
      props: [{ t: "chart", x: "78%", y: "20%" },
              { t: "particle", x: "20%", y: "52%" },
              { t: "particle", x: "64%", y: "66%" },
              { t: "particle", x: "40%", y: "44%" },
              { t: "skyline", x: "0", y: "0" }],
      bubble: "Tầm nhìn luôn dài hơi"
    }
  };

  /* Balance → mascot mapping. Isolated here, thresholds easy to tweak. */
  var THRESHOLDS = [
    { id: "ash",      min: -Infinity, max: 0 },
    { id: "penny",    min: 0,         max: 999999 },
    { id: "sage",     min: 1000000,   max: 4999999 },
    { id: "nora",     min: 5000000,   max: 19999999 },
    { id: "jade",     min: 20000000,  max: 99999999 },
    { id: "ruby",     min: 100000000, max: 499999999 },
    { id: "sterling", min: 500000000, max: Infinity }
  ];

  function getMascotByBalance(balance) {
    var n = typeof balance === "number" ? balance : Number(balance) || 0;
    for (var i = THRESHOLDS.length - 1; i >= 0; i--) {
      if (n >= THRESHOLDS[i].min) return { mascot: MASCOTS[THRESHOLDS[i].id], index: i };
    }
    return { mascot: MASCOTS.ash, index: 0 };
  }

  function getMascot(id) { return MASCOTS[id] || null; }

  global.Finora = { MASCOTS: MASCOTS, THRESHOLDS: THRESHOLDS, EXPRESSIONS: EXPRESSIONS, getMascotByBalance: getMascotByBalance, getMascot: getMascot };
})(typeof window !== "undefined" ? window : this);