/* ============================================================
   Finora — js/app.js (SVG Renderer Version)
   Renderer, <finora-mascot> web component, gallery & balance demo.
   Depends on js/mascots.js (window.Finora data).
   ============================================================ */
(function (global) {
  "use strict";
  var F = global.Finora;
  var D = global.document;
  if (!F || !D) return;

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function formatVND(n) {
    var sign = n < 0 ? "-" : "";
    return sign + Math.abs(Math.round(Number(n) || 0)).toLocaleString("vi-VN") + " ₫";
  }

  /* ---------- SVG Helpers ---------- */
  
  function renderHairBack(style) {
    switch (style) {
      case 'pony': return `<path d="M 120 40 Q 150 40 160 80 Q 140 100 120 70 Z" fill="var(--hair)" />
                           <rect x="125" y="45" width="10" height="20" rx="3" fill="var(--accent)" transform="rotate(-30 125 45)" />`;
      case 'curly': return `<circle cx="50" cy="80" r="25" fill="var(--hair)" />
                            <circle cx="150" cy="80" r="25" fill="var(--hair)" />`;
      case 'bob': return `<path d="M 30 50 Q 30 110 50 110 Q 50 60 100 60 Q 150 60 150 110 Q 170 110 170 50 Z" fill="var(--hair)" />`;
      case 'updo': return `<circle cx="100" cy="20" r="25" fill="var(--hair)" />`;
    }
    return '';
  }

  function renderHairFront(style) {
    let baseCap = `<path d="M 40 60 C 40 10, 160 10, 160 60 C 160 65, 150 75, 140 65 C 120 40, 80 40, 60 65 C 50 75, 40 65, 40 60 Z" fill="var(--hair)" />`;
    switch (style) {
      case 'messy': 
        return baseCap + `<path d="M 80 20 L 70 -5 L 90 10 L 105 -10 L 115 15 L 135 0 L 130 25" fill="var(--hair)" />
                <path d="M 40 50 L 20 60 L 35 70" fill="var(--hair)" />
                <path d="M 160 50 L 180 60 L 165 70" fill="var(--hair)" />`;
      case 'slick': 
        return `<path d="M 40 60 C 40 15, 160 15, 160 60 C 160 65, 140 50, 100 50 C 60 50, 40 65, 40 60 Z" fill="var(--hair)" />
                <path d="M 60 30 Q 100 15 140 30" fill="none" stroke="rgba(255,255,255,0.2)" stroke-width="4" stroke-linecap="round" />`;
      case 'neat': 
        return `<path d="M 40 60 C 40 15, 160 15, 160 60 C 160 65, 150 70, 140 60 C 110 30, 80 50, 50 70 C 45 75, 40 65, 40 60 Z" fill="var(--hair)" />`;
      case 'pony': 
      case 'bob':
      case 'updo':
      case 'curly':
        return baseCap;
    }
    return baseCap;
  }

  function renderOutfit(cfg) {
    let base = `<path class="outfit-body" d="M 50 140 Q 50 120 100 120 Q 150 120 150 140 L 160 220 C 160 230 150 240 140 240 L 60 240 C 50 240 40 230 40 220 Z" fill="var(--primary)" />`;
    
    switch (cfg.outfit) {
      case 'hoodie':
      case 'hoodie2':
        return base + `
          <!-- Hood back layer drawn in background if needed -->
          <path d="M 60 120 Q 100 150 140 120 L 150 140 Q 100 170 50 140 Z" fill="rgba(0,0,0,0.15)" />
          <path d="M 85 140 L 85 180 M 115 140 L 115 180" stroke="var(--secondary)" stroke-width="3" stroke-linecap="round" />
          <path d="M 60 200 Q 100 180 140 200 L 140 220 Q 100 230 60 220 Z" fill="rgba(0,0,0,0.05)" />
          ${cfg.outfit === 'hoodie2' ? '<path d="M 100 160 L 105 170 L 115 175 L 105 180 L 100 190 L 95 180 L 85 175 L 95 170 Z" fill="var(--accent)" />' : ''}
        `;
      case 'sweater':
        return base + `
          <!-- Collar -->
          <path d="M 70 120 Q 100 145 130 120 L 125 130 Q 100 155 75 130 Z" fill="var(--secondary)" />
          <!-- Ribbing -->
          <path d="M 45 220 L 155 220 L 155 240 L 45 240 Z" fill="rgba(0,0,0,0.08)" />
        `;
      case 'tee':
        return base + `
          <path d="M 75 120 Q 100 140 125 120" fill="none" stroke="var(--secondary)" stroke-width="6" stroke-linecap="round" />
        `;
      case 'blazer':
        return `<path d="M 50 140 Q 50 120 100 120 Q 150 120 150 140 L 160 220 C 160 230 150 240 140 240 L 60 240 C 50 240 40 230 40 220 Z" fill="var(--secondary)" />` +
               `<path d="M 50 140 Q 50 120 100 120 L 100 240 L 60 240 C 50 240 40 230 40 220 Z" fill="var(--primary)" />` +
               `<path d="M 150 140 Q 150 120 100 120 L 100 240 L 140 240 C 150 240 160 230 160 220 Z" fill="var(--primary)" />` +
               `<path d="M 60 120 L 100 180 L 80 120 Z" fill="rgba(0,0,0,0.15)" />` +
               `<path d="M 140 120 L 100 180 L 120 120 Z" fill="rgba(0,0,0,0.15)" />` +
               `<circle cx="100" cy="190" r="3" fill="var(--accent)" />` +
               `<circle cx="100" cy="210" r="3" fill="var(--accent)" />`;
      case 'suit':
        return `<path d="M 50 140 Q 50 120 100 120 Q 150 120 150 140 L 160 220 C 160 230 150 240 140 240 L 60 240 C 50 240 40 230 40 220 Z" fill="#FFF" />` +
               `<path d="M 50 140 Q 50 120 100 120 L 100 240 L 60 240 C 50 240 40 230 40 220 Z" fill="var(--primary)" />` +
               `<path d="M 150 140 Q 150 120 100 120 L 100 240 L 140 240 C 150 240 160 230 160 220 Z" fill="var(--primary)" />` +
               `<path d="M 100 130 L 105 140 L 100 180 L 95 140 Z" fill="var(--accent)" />` + // Tie
               `<path d="M 65 120 L 95 160 L 80 120 Z" fill="rgba(0,0,0,0.3)" />` +
               `<path d="M 135 120 L 105 160 L 120 120 Z" fill="rgba(0,0,0,0.3)" />`;
      case 'dress':
        return `<path d="M 60 140 Q 60 120 100 120 Q 140 120 140 140 L 165 240 L 35 240 Z" fill="var(--primary)" />
                <path d="M 60 140 Q 100 180 140 140 L 165 240 L 35 240 Z" fill="var(--secondary)" opacity="0.1" />
                <!-- Necklace -->
                <path d="M 75 125 Q 100 145 125 125" fill="none" stroke="var(--accent)" stroke-width="2" />
                <circle cx="100" cy="135" r="4" fill="var(--accent)" />`;
    }
    return base;
  }

  function renderArms(cfg) {
    if (cfg.noHands) {
      return `<path d="M 50 140 Q 30 160 40 200" fill="none" stroke="var(--primary)" stroke-width="16" stroke-linecap="round" />
              <path d="M 150 140 Q 170 160 160 200" fill="none" stroke="var(--primary)" stroke-width="16" stroke-linecap="round" />`;
    }
    return `<path d="M 50 140 Q 20 160 30 190" fill="none" stroke="var(--primary)" stroke-width="16" stroke-linecap="round" />
            <circle cx="30" cy="190" r="8" fill="var(--skin)" />
            <path d="M 150 140 Q 180 160 170 190" fill="none" stroke="var(--primary)" stroke-width="16" stroke-linecap="round" />
            <circle cx="170" cy="190" r="8" fill="var(--skin)" />`;
  }

  function renderMouth(expr) {
    switch (expr) {
      case 'happy': return `<path d="M 85 95 Q 100 115 115 95" fill="none" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
      case 'sad': return `<path d="M 85 105 Q 100 90 115 105" fill="none" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
      case 'worried': return `<path d="M 90 102 Q 100 96 110 102" fill="none" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
      case 'neutral': return `<line x1="90" y1="100" x2="110" y2="100" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
      case 'excited': return `
        <path d="M 85 95 Q 100 95 115 95 A 15 15 0 0 1 85 95 Z" fill="#7c3a2e" />
        <path d="M 90 102 Q 100 98 110 102 A 10 10 0 0 1 90 102 Z" fill="#e36a6a" />`;
      case 'confident': return `<path d="M 90 95 Q 100 102 115 90" fill="none" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
      case 'smug': return `<path d="M 85 95 Q 100 102 115 90" fill="none" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
      case 'surprised': return `<circle cx="100" cy="100" r="6" fill="#2b2220" />`;
      case 'focused': return `<circle cx="100" cy="100" r="3" fill="#2b2220" />`;
      case 'calm': return `<path d="M 90 95 Q 100 102 110 95" fill="none" stroke="#2b2220" stroke-width="3" stroke-linecap="round" />`;
      default: return `<path d="M 85 95 Q 100 115 115 95" fill="none" stroke="#2b2220" stroke-width="4" stroke-linecap="round" />`;
    }
  }

  function renderProps(cfg) {
    let propsHTML = '';
    (cfg.props || []).forEach(p => {
      // Very simplified prop rendering for SVG inside a <g> translated to position
      // Using generic coordinates mapped roughly from the old % values
      let x = parseFloat(p.x) * 2 || 0;
      let y = parseFloat(p.y) * 2.4 || 0;
      let g = `<g transform="translate(${x}, ${y})">`;
      
      switch (p.t) {
        case 'coin':
        case 'coinh':
          g += `<circle cx="0" cy="0" r="12" fill="var(--accent)" /><text x="0" y="4" font-family="Arial" font-weight="bold" font-size="12" fill="#fff" text-anchor="middle">₫</text>`;
          break;
        case 'coins':
          g += `<circle cx="0" cy="0" r="10" fill="var(--accent)" />
                <circle cx="8" cy="-5" r="10" fill="var(--accent)" />
                <circle cx="-5" cy="5" r="10" fill="var(--accent)" />`;
          break;
        case 'spark':
          g += `<path d="M 0 -15 Q 0 0 15 0 Q 0 0 0 15 Q 0 0 -15 0 Q 0 0 0 -15 Z" fill="var(--accent)" class="${p.cls || ''}" />`;
          break;
        case 'diamond':
          g += `<path d="M -10 0 L 10 0 L 0 15 Z" fill="#66c2ff" />
                <path d="M -10 0 L 10 0 L 0 -8 Z" fill="#b3e0ff" />`;
          break;
        case 'plant':
          g += `<path d="M -5 10 L 5 10 L 0 0 Z" fill="#3fa66b" class="${p.cls || ''}" />`;
          break;
        case 'wallet':
          g += `<rect x="-15" y="-10" width="30" height="20" rx="2" fill="#8d7a63" />`;
          break;
        case 'calc':
          g += `<rect x="-12" y="-15" width="24" height="30" rx="2" fill="#4f5a64" />
                <rect x="-8" y="-12" width="16" height="8" rx="1" fill="#fff" />`;
          break;
        case 'piggy':
          g += `<ellipse cx="0" cy="0" rx="18" ry="14" fill="#ffb597" />
                <circle cx="-15" cy="-2" r="5" fill="#ffb597" />`;
          break;
        case 'phone':
          g += `<rect x="-10" y="-15" width="20" height="30" rx="3" fill="#22303c" />`;
          break;
        case 'chart':
          g += `<rect x="-15" y="-15" width="30" height="30" rx="2" fill="#FFF" stroke="#e3e8f2" stroke-width="2" />
                <rect x="-10" y="5" width="4" height="10" fill="var(--accent)" />
                <rect x="-2" y="0" width="4" height="15" fill="var(--accent)" />
                <rect x="6" y="-10" width="4" height="25" fill="var(--primary)" />`;
          break;
        case 'particle':
          g += `<circle cx="0" cy="0" r="2" fill="var(--accent)" class="fm-anim-float" />`;
          break;
      }
      g += `</g>`;
      propsHTML += g;
    });

    if (cfg.sweat) {
      propsHTML += `<path d="M 140 40 Q 145 50 140 55 Q 135 50 140 40 Z" fill="#8fd3e8" class="fm-anim-sweat" />`;
    }
    if (cfg.glasses) {
      propsHTML += `<g transform="translate(60, 60)">
                      <rect x="0" y="0" width="35" height="25" rx="5" fill="none" stroke="#22272e" stroke-width="3" />
                      <rect x="45" y="0" width="35" height="25" rx="5" fill="none" stroke="#22272e" stroke-width="3" />
                      <line x1="35" y1="10" x2="45" y2="10" stroke="#22272e" stroke-width="3" />
                    </g>`;
    }
    if (cfg.crown) {
      propsHTML += `<path d="M 75 25 L 85 5 L 100 15 L 115 5 L 125 25 Z" fill="var(--accent)" class="fm-anim-glow" />`;
    }

    return propsHTML;
  }

  function renderEyebrows(expr) {
    // default
    let l_d = "M 65 60 Q 75 55 85 60";
    let r_d = "M 115 60 Q 125 55 135 60";
    
    if (expr === 'sad' || expr === 'worried') {
      l_d = "M 65 65 Q 75 55 85 55";
      r_d = "M 115 55 Q 125 55 135 65";
    } else if (expr === 'confident' || expr === 'smug') {
      l_d = "M 65 60 Q 75 58 85 62";
      r_d = "M 115 62 Q 125 58 135 55";
    } else if (expr === 'surprised') {
      l_d = "M 70 50 Q 75 45 80 50";
      r_d = "M 120 50 Q 125 45 130 50";
    }

    return `<path d="${l_d}" fill="none" stroke="var(--hair)" stroke-width="4" stroke-linecap="round" />
            <path d="${r_d}" fill="none" stroke="var(--hair)" stroke-width="4" stroke-linecap="round" />`;
  }

  /* ---------- main renderer ---------- */
  function render(cfg, expression, bubble) {
    var expr = expression || cfg.expression || "happy";
    var vars = "--skin:" + cfg.skin + ";--hair:" + cfg.hair + ";--primary:" + cfg.primary +
               ";--secondary:" + cfg.secondary + ";--accent:" + cfg.accent +
               ";--pants:" + cfg.pants + ";--shoe:" + cfg.shoe + ";--pupil:" + (cfg.pupil || "#2b2220") + ";";

    let svgStr = \`
      <svg class="fm-svg" viewBox="0 0 200 240" xmlns="http://www.w3.org/2000/svg" style="\${vars}">
        
        <!-- Shadow -->
        <ellipse cx="100" cy="235" rx="50" ry="5" fill="rgba(0,0,0,0.1)" class="fm-shadow" />
        
        <g class="fm-character">
          <!-- Background Elements (Backpack, Hair Back) -->
          \${cfg.backpack ? \`<path d="M 40 130 L 40 190 L 60 190 L 60 130 Z" fill="var(--secondary)" />\` : ''}
          \${renderHairBack(cfg.hairStyle)}

          <!-- Outfit Base -->
          \${renderOutfit(cfg)}

          <!-- Head -->
          <rect x="40" y="25" width="120" height="100" rx="50" ry="48" fill="var(--skin)" />

          <!-- Ears -->
          <circle cx="40" cy="75" r="10" fill="var(--skin)" />
          <circle cx="160" cy="75" r="10" fill="var(--skin)" />

          <!-- Face Group -->
          <g class="fm-face expr-\${expr}">
            <!-- Eyebrows -->
            \${renderEyebrows(expr)}

            <!-- Eyes -->
            <g class="fm-eye fm-eye-l">
              <circle cx="75" cy="75" r="12" fill="#fff" />
              <circle cx="75" cy="75" r="5" fill="var(--pupil)" class="fm-pupil" />
              <!-- Specular highlight -->
              <circle cx="73" cy="73" r="1.5" fill="#fff" class="fm-specular" />
            </g>
            <g class="fm-eye fm-eye-r">
              <circle cx="125" cy="75" r="12" fill="#fff" />
              <circle cx="125" cy="75" r="5" fill="var(--pupil)" class="fm-pupil" />
              <!-- Specular highlight -->
              <circle cx="123" cy="73" r="1.5" fill="#fff" class="fm-specular" />
            </g>

            <!-- Blushes -->
            <ellipse cx="55" cy="90" rx="10" ry="5" fill="#ffb597" opacity="0.5" />
            <ellipse cx="145" cy="90" rx="10" ry="5" fill="#ffb597" opacity="0.5" />

            <!-- Nose -->
            <circle cx="100" cy="85" r="4" fill="var(--skin)" opacity="0.8" style="mix-blend-mode: multiply" />

            <!-- Mouth -->
            \${renderMouth(expr)}
          </g>

          <!-- Hair Front -->
          \${renderHairFront(cfg.hairStyle)}

          <!-- Arms -->
          \${renderArms(cfg)}

          <!-- Props & Accessories -->
          \${renderProps(cfg)}
        </g>
      </svg>
    \`;

    return (
      '<span class="fm-scene">' +
        svgStr +
        (bubble ? '<span class="fm-bubble">' + esc(bubble) + "</span>" : "") +
      "</span>"
    );
  }

  /* ---------- <finora-mascot> web component ---------- */
  var PROTO = {
    connectedCallback: function () { this.render(); },
    attributeChangedCallback: function () { this.render(); },
    render: function () {
      var id = this.getAttribute("character") || "nora";
      var cfg = F.getMascot(id) || F.MASCOTS.nora;
      var expr = this.getAttribute("expression") || cfg.expression || "happy";
      var bubble = null;
      if (this.hasAttribute("bubble")) {
        var b = this.getAttribute("bubble");
        bubble = b === null || b === "" ? cfg.bubble : b;
      }
      this.innerHTML = render(cfg, expr, bubble);
    }
  };
  if (!global.customElements.get("finora-mascot")) {
    var FM = function FM() { return Reflect.construct(HTMLElement, [], FM); };
    FM.observedAttributes = ["character", "expression", "size", "bubble"];
    Object.assign(FM.prototype, PROTO);
    Object.setPrototypeOf(FM.prototype, HTMLElement.prototype);
    global.customElements.define("finora-mascot", FM);
  }

  /* ---------- gallery (builds cards for all 7) ---------- */
  function buildGallery(root) {
    F.THRESHOLDS.forEach(function (t) {
      var c = F.MASCOTS[t.id];
      var card = D.createElement("div");
      card.className = "fm-card";
      card.innerHTML =
        '<finora-mascot character="' + c.id + '" size="sm" bubble></finora-mascot>' +
        '<h3 class="fm-name">' + c.name + ' <span class="fm-tier">· ' + c.tier + "</span></h3>" +
        '<p class="fm-state">' + c.state + "</p>" +
        '<p class="fm-tagline">' + c.tagline + "</p>";
      root.appendChild(card);
    });
  }

  /* ---------- balance demo ---------- */
  function initDemo(el) {
    var range = el.querySelector("input[type=range]");
    var num = el.querySelector("input[type=number]");
    var mascotEl = el.querySelector("finora-mascot");
    var nameEl = el.querySelector("[data-fm-name]");
    var tierEl = el.querySelector("[data-fm-tier]");
    var stateEl = el.querySelector("[data-fm-state]");
    var quoteEl = el.querySelector("[data-fm-quote]");
    var dotsEl = el.querySelector("[data-fm-dots]");
    var expBox = el.querySelector("[data-fm-expressions]");
    var moneyEl = el.querySelector("[data-fm-money]");

    function valueNow() {
      var v = Number(num && num.value !== "" ? num.value : range.value) || 0;
      return v;
    }
    function sync() {
      var v = valueNow();
      if (range) range.value = Math.max(Number(range.min || 0), v);
      if (num && num.value !== String(v)) num.value = v;
      var r = F.getMascotByBalance(v);
      var c = r.mascot;
      if (mascotEl) { mascotEl.setAttribute("character", c.id); mascotEl.setAttribute("expression", c.expression); }
      if (nameEl) nameEl.textContent = c.name;
      if (tierEl) tierEl.textContent = c.tier;
      if (stateEl) stateEl.textContent = c.state;
      if (quoteEl) quoteEl.textContent = "“" + c.quote + "”";
      if (moneyEl) moneyEl.textContent = formatVND(v);
      if (range) {
        var lo = Number(range.min) || 0, hi = (Number(range.max) || 1) - lo;
        range.style.backgroundSize = (((v - lo) / hi) * 100) + "% 100%";
      }
      if (dotsEl) {
        for (var i = 0; i < dotsEl.children.length; i++) dotsEl.children[i].classList.toggle("on", i === r.index);
      }
    }
    if (range) range.addEventListener("input", sync);
    if (num) {
      num.addEventListener("input", sync);
      num.addEventListener("blur", function () { if (num.value === "") { num.value = range.value; sync(); } });
    }
    if (expBox && mascotEl) {
      F.EXPRESSIONS.forEach(function (e) {
        var b = D.createElement("button");
        b.type = "button";
        b.className = "fm-expr" + (e === "happy" ? " on" : "");
        b.textContent = e;
        b.addEventListener("click", function () {
          mascotEl.setAttribute("expression", e);
          Array.prototype.slice.call(expBox.children).forEach(function (x) { x.classList.remove("on"); });
          b.classList.add("on");
        });
        expBox.appendChild(b);
      });
    }
    if (dotsEl) dotsEl.innerHTML = F.THRESHOLDS.map(function (t, i) {
      return '<span class="fm-dot" data-i="' + i + '"></span>';
    }).join("");
    if (mascotEl) mascotEl.addEventListener("click", function () {
      var next = F.EXPRESSIONS[(F.EXPRESSIONS.indexOf(mascotEl.getAttribute("expression") || "happy") + 1) % F.EXPRESSIONS.length];
      mascotEl.setAttribute("expression", next);
    });
    sync();
  }

  /* ---------- public API ---------- */
  F.render = render;
  F.buildGallery = buildGallery;
  F.initDemo = initDemo;
  F.formatVND = formatVND;

  /* ---------- auto-init ---------- */
  function boot() {
    var g = D.querySelector("[data-fm-gallery]");
    if (g) buildGallery(g);
    var demos = D.querySelectorAll("[data-fm-demo]");
    for (var i = 0; i < demos.length; i++) initDemo(demos[i]);
  }
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", boot);
  else boot();
})(typeof window !== "undefined" ? window : this);