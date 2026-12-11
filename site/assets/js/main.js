/* Topography Consulting LLC: site interactions.
   No dependencies. Everything here is progressive: the pages are complete
   and readable without JavaScript, and motion is skipped for visitors who
   prefer reduced motion. */
(function () {
  "use strict";

  var doc = document.documentElement;
  var reduceMQ = window.matchMedia("(prefers-reduced-motion: reduce)");
  var reduce = reduceMQ.matches;
  var raf = window.requestAnimationFrame.bind(window);
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  /* ------------------------------------------------------------------
     Header: transparent over the dark hero, solid once the page scrolls
     ------------------------------------------------------------------ */
  var header = document.querySelector("[data-header]");
  function updateHeader() {
    if (header) header.classList.toggle("is-solid", window.scrollY > 24);
  }

  /* ------------------------------------------------------------------
     Mobile navigation
     ------------------------------------------------------------------ */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  function setNav(open, returnFocus) {
    document.body.classList.toggle("nav-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    ["main", "footer"].forEach(function (sel) {
      var el = document.querySelector(sel);
      if (el) el.inert = open;
    });
    if (open) {
      var first = nav.querySelector("a");
      if (first) first.focus();
    } else if (returnFocus) {
      toggle.focus();
    }
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      setNav(!document.body.classList.contains("nav-open"), true);
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) setNav(false, false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && document.body.classList.contains("nav-open")) setNav(false, true);
    });
    window.matchMedia("(min-width: 821px)").addEventListener("change", function (e) {
      if (e.matches && document.body.classList.contains("nav-open")) setNav(false, false);
    });
  }

  /* ------------------------------------------------------------------
     Scroll reveals
     ------------------------------------------------------------------ */
  var revealEls = document.querySelectorAll(".reveal, .rp, .draw");
  revealEls.forEach(function (el) {
    // gentle stagger among sibling reveals
    if (!el.classList.contains("reveal") || el.style.getPropertyValue("--d")) return;
    var sibs = Array.prototype.filter.call(el.parentElement.children, function (c) { return c.classList.contains("reveal"); });
    var i = sibs.indexOf(el);
    if (i > 0) el.style.setProperty("--d", Math.min(i, 3) * 80 + "ms");
  });
  if ("IntersectionObserver" in window && !reduce) {
    // Elements revealed with clip-path start fully clipped, which the observer
    // treats as invisible, so their parent is observed instead.
    var watched = new Map();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        (watched.get(en.target) || []).forEach(function (el) { el.classList.add("is-in"); });
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) {
      var target = el.classList.contains("reveal") ? el : el.parentElement;
      if (!watched.has(target)) watched.set(target, []);
      watched.get(target).push(el);
      io.observe(target);
    });
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ------------------------------------------------------------------
     Signature animation: the approved logo draws itself, opens a route
     through its contours, then closes into the exact approved mark.
     The animated copies are temporary; the original vector is restored
     untouched when the sequence ends.
     ------------------------------------------------------------------ */
  var NS = "http://www.w3.org/2000/svg";
  var mark = document.querySelector("[data-mark]");
  var hero = document.querySelector("[data-hero]");
  var rings = document.querySelector("[data-rings]");
  // The same ring field continued in the ivory introduction below the hero.
  var introRings = document.querySelector("[data-rings-intro]");
  var introField = introRings && introRings.parentNode;
  var intro = introField && introField.parentNode;
  // Emblem centre and outer radius in the logo's own coordinates.
  var EMBLEM = { x: 510, y: 426, r: 232 };
  var CUT = 512.5;            // vertical line through the north point
  var T = 1900;               // total sequence length (ms)
  var ringState = { plateau: 0, start: 0, end: 0, intro: 0, ready: false };

  function layoutRings() {
    if (!mark || !hero || !rings) return;
    var vb = mark.viewBox.baseVal;
    var m = mark.getBoundingClientRect(), h = hero.getBoundingClientRect();
    if (!m.width) return;
    var k = m.width / vb.width;
    var size = EMBLEM.r * k * (1600 / 150);       // field plateau is r=150 of 1600
    rings.style.setProperty("--cx", (m.left - h.left + (EMBLEM.x - vb.x) * k).toFixed(1) + "px");
    rings.style.setProperty("--cy", (m.top - h.top + (EMBLEM.y - vb.y) * k).toFixed(1) + "px");
    rings.style.setProperty("--size", size.toFixed(0) + "px");
    if (introRings) {
      // same centre in page coordinates: shift up by the distance between the two sections
      var it = intro.getBoundingClientRect();
      introRings.style.setProperty("--cx", (m.left - it.left + (EMBLEM.x - vb.x) * k).toFixed(1) + "px");
      introRings.style.setProperty("--cy", (m.top - it.top + (EMBLEM.y - vb.y) * k).toFixed(1) + "px");
      introRings.style.setProperty("--size", size.toFixed(0) + "px");
    }
    var step = size * 28 / 1600;
    ringState.plateau = size * 150 / 1600 - 2;
    ringState.start = ringState.plateau + step * 3.2;
    ringState.end = size * 0.72;
    ringState.ready = true;
  }

  function updateRings() {
    if (!ringState.ready || !rings) return;
    if (reduce) { rings.style.setProperty("--r", ringState.end + "px"); return; }   // intro field stays hidden
    var p = clamp(window.scrollY / Math.max(1, hero.offsetHeight * 0.85), 0, 1);
    var eased = 1 - Math.pow(1 - p, 2);
    var base = ringState.plateau + (ringState.start - ringState.plateau) * ringState.intro;
    var r = base + (ringState.end - ringState.start) * eased;
    rings.style.setProperty("--r", r.toFixed(1) + "px");
    if (introRings) {
      // Fades in as the visitor leaves the hero (10% to 50% of its height scrolled), holds briefly,
      // then fades out over the introduction, reaching zero before the next section arrives.
      var H = Math.max(1, hero.offsetHeight), y = window.scrollY, ih = intro.offsetHeight;
      var sm = function (a, b, v) { var t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
      var vis = sm(H * 0.1, H * 0.5, y) * (1 - sm(H * 0.7, H * 0.7 + ih * 0.75, y));
      introRings.style.setProperty("--r", r.toFixed(1) + "px");
      introField.style.setProperty("--ring-i", (0.117 * vis).toFixed(3));
    }
    // Ease the whole field out as the hero leaves the screen (smoothstep from
    // 35% to 100% of the hero's scroll range): no visibility switch, no jump.
    var q = clamp((window.scrollY / Math.max(1, hero.offsetHeight) - 0.35) / 0.65, 0, 1);
    rings.style.setProperty("--ring-o", (0.234 * (1 - q * q * (3 - 2 * q))).toFixed(3));
  }

  function tween(ms, fn, done) {
    var t0 = performance.now();
    (function step(now) {
      var t = clamp((now - t0) / ms, 0, 1);
      fn(1 - Math.pow(1 - t, 3));
      if (t < 1) raf(step); else if (done) done();
    })(t0);
  }

  function animateMark() {
    var art = mark.querySelector(".mark__art");
    var word = mark.querySelector(".mark__word");
    var route = mark.querySelector(".mark__route");
    var vb = mark.viewBox.baseVal;
    var k = mark.getBoundingClientRect().width / vb.width || 1;

    var defs = document.createElementNS(NS, "defs");
    defs.innerHTML =
      '<clipPath id="mk-l"><rect x="' + (vb.x - 60) + '" y="' + (vb.y - 60) + '" width="' + (CUT - vb.x + 60) + '" height="' + (vb.height + 120) + '"/></clipPath>' +
      '<clipPath id="mk-r"><rect x="' + CUT + '" y="' + (vb.y - 60) + '" width="' + (vb.x + vb.width - CUT + 60) + '" height="' + (vb.height + 120) + '"/></clipPath>';
    mark.appendChild(defs);

    var anims = [];
    var stroke = (1.15 / k).toFixed(2);
    var ease = "cubic-bezier(.65,0,.35,1)";
    var order = { waves: 0, mountains: 110, summit: 220, compass: 300, ring: 380 };

    var halves = ["l", "r"].map(function (side) {
      var wrap = document.createElementNS(NS, "g");
      wrap.setAttribute("clip-path", "url(#mk-" + side + ")");
      var copy = art.cloneNode(true);
      copy.removeAttribute("class");
      wrap.appendChild(copy);
      mark.insertBefore(wrap, route);
      // Stage 2: the halves part to open a route, then close again.
      var dx = side === "l" ? -16 : 16;
      anims.push(copy.animate({
        transform: ["translateX(0px)", "translateX(0px)", "translateX(" + dx + "px)", "translateX(" + dx + "px)", "translateX(0px)"],
        offset: [0, .2, .4, .6, .84],
        easing: ease
      }, { duration: T, fill: "both" }));
      // Stage 1: each contour draws on as an outline; Stage 3: it fills in.
      copy.querySelectorAll(".mark__g").forEach(function (g) {
        var base = order[g.getAttribute("data-g")] || 0;
        g.querySelectorAll("path").forEach(function (p, i) {
          var d0 = (base + i * 40) / T, d1 = Math.min(.62, d0 + 720 / T);
          p.setAttribute("pathLength", "1");
          p.setAttribute("stroke", "#FFFFFF");
          p.setAttribute("stroke-width", stroke);
          p.setAttribute("stroke-dasharray", "1 1");
          anims.push(p.animate({ strokeDashoffset: [1, 1, 0, 0], offset: [0, d0, d1, 1], easing: ease }, { duration: T, fill: "both" }));
          anims.push(p.animate({ fillOpacity: [0, 0, 1], offset: [0, .62, .86] }, { duration: T, fill: "both" }));
          anims.push(p.animate({ strokeOpacity: [1, 1, 0], offset: [0, .66, .88] }, { duration: T, fill: "both" }));
        });
      });
      return wrap;
    });
    art.style.visibility = "hidden";

    // The copper route traces the opening, then fades as the halves close.
    anims.push(route.animate({
      opacity: [0, 0, 1, 1, 0],
      strokeDashoffset: [1, 1, 1, 0, 0],
      offset: [0, .34, .35, .64, .9],
      easing: ease
    }, { duration: T, fill: "both" }));
    // Wordmark settles in last.
    anims.push(word.animate({
      opacity: [0, 0, 1],
      transform: ["translateY(14px)", "translateY(14px)", "translateY(0px)"],
      offset: [0, .66, 1],
      easing: "cubic-bezier(.16,1,.3,1)"
    }, { duration: T, fill: "both" }));

    mark.setAttribute("data-anim", "running");

    // Stage 4 begins as the mark completes: the first rings open out.
    setTimeout(function () {
      tween(900, function (t) { ringState.intro = t; updateRings(); });
    }, T * 0.7);

    Promise.all(anims.map(function (a) { return a.finished; })).then(function () {
      // Restore the untouched approved vector.
      halves.forEach(function (h) { h.remove(); });
      defs.remove();
      art.style.visibility = "";
      anims.forEach(function (a) { a.cancel(); });
      mark.setAttribute("data-anim", "done");
    }).catch(function () {});
  }

  if (mark) {
    // On narrow screens the header already shows the full lockup, so the hero
    // uses the approved emblem-only crop (same vectors, icon viewBox).
    var FULL_VB = mark.getAttribute("viewBox"), ICON_VB = "270.9 189.4 474.6 474.6";
    var small = window.matchMedia("(max-width: 899px)");
    var applyViewBox = function () { mark.setAttribute("viewBox", small.matches ? ICON_VB : FULL_VB); };
    applyViewBox();
    small.addEventListener("change", function () { applyViewBox(); layoutRings(); updateRings(); });
    var canAnimate = !reduce && typeof mark.animate === "function" && window.Animation && "finished" in window.Animation.prototype;
    layoutRings();
    if (canAnimate) {
      ringState.intro = 0;
      try { animateMark(); } catch (e) { mark.setAttribute("data-anim", "done"); ringState.intro = 1; }
    } else {
      mark.setAttribute("data-anim", "done");
      ringState.intro = 1;
    }
    updateRings();
    var rt;
    window.addEventListener("resize", function () {
      clearTimeout(rt);
      rt = setTimeout(function () { layoutRings(); updateRings(); }, 120);
    });
  }

  /* ------------------------------------------------------------------
     Scroll loop (header + hero rings)
     ------------------------------------------------------------------ */
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    raf(function () { ticking = false; updateHeader(); updateRings(); });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  updateHeader();

  /* ------------------------------------------------------------------
     Home: areas of expertise.
     The active item is whichever one's top has passed 55% of the viewport
     height, recomputed from scroll position every frame, so it is always
     right regardless of scroll speed or direction. On desktop the sticky
     frame crossfades between photos (see .exp__img in the CSS); on small
     screens each item carries its own photo and nothing needs to switch.
     ------------------------------------------------------------------ */
  var expRoot = document.querySelector("[data-exp-root]");
  if (expRoot) {
    var expItems = Array.prototype.slice.call(expRoot.querySelectorAll("[data-exp]"));
    var expImgs = Array.prototype.slice.call(expRoot.querySelectorAll("[data-exp-img]"));
    var expTicks = Array.prototype.slice.call(expRoot.querySelectorAll("[data-exp-tick]"));
    var expCredits = Array.prototype.slice.call(expRoot.querySelectorAll("[data-exp-credit]"));
    var expAside = expRoot.querySelector(".exp__aside");
    var expCurrent = 0, expClear = null;
    var fadeMs = function () {
      var v = parseFloat(getComputedStyle(expRoot.querySelector(".exp__media") || expRoot).getPropertyValue("--exp-fade"));
      return reduce ? 0 : (v || 520);
    };
    var setExp = function (idx) {
      if (idx === expCurrent) return;
      var prev = expImgs[expCurrent], next = expImgs[idx];
      // outgoing photo holds, fully opaque, underneath the incoming one
      prev.classList.remove("is-active");
      prev.classList.add("is-holding");
      if (next.classList.contains("is-cleared")) { next.classList.remove("is-cleared"); void next.offsetWidth; }
      next.classList.remove("is-holding");
      next.classList.add("is-active");
      expItems.forEach(function (it, i) { it.classList.toggle("is-active", i === idx); });
      expTicks.forEach(function (t, i) { t.classList.toggle("is-active", i === idx); });
      expCredits.forEach(function (c, i) { c.hidden = i !== idx; });
      expCurrent = idx;
      // once the incoming photo is fully visible, clear everything beneath it
      clearTimeout(expClear);
      expClear = setTimeout(function () {
        expImgs.forEach(function (im, i) {
          if (i === expCurrent) return;
          im.classList.add("is-cleared");
          im.classList.remove("is-holding");
        });
      }, fadeMs() + 60);
    };
    expImgs.forEach(function (im, i) { if (i !== 0) im.classList.add("is-cleared"); });
    expItems[0].classList.add("is-active");

    var expFrame = function () {
      if (!expAside || getComputedStyle(expAside).display === "none") return;
      var mid = window.innerHeight * 0.55, idx = 0;
      for (var i = 0; i < expItems.length; i++) {
        if (expItems[i].getBoundingClientRect().top <= mid) idx = i;
      }
      setExp(idx);
    };
    var expTick = false;
    window.addEventListener("scroll", function () {
      if (expTick) return; expTick = true;
      raf(function () { expTick = false; expFrame(); });
    }, { passive: true });
    window.addEventListener("resize", expFrame);
    expItems.forEach(function (it, i) { it.addEventListener("focusin", function () { setExp(i); }); });
    // make sure all four photos are decoded before they can be needed
    var decodeAll = function () { expImgs.forEach(function (im) { var img = im.querySelector("img"); if (img && img.decode) img.decode().catch(function () {}); }); };
    if ("IntersectionObserver" in window) {
      var expNear = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { decodeAll(); expNear.disconnect(); } }, { rootMargin: "150% 0px" });
      expNear.observe(expRoot);
    } else { decodeAll(); }
    expFrame();
  }

  /* ------------------------------------------------------------------
     Restrained parallax: the photograph inside a full-bleed band drifts
     by at most about 8% of the band's height. Skipped for reduced motion.
     ------------------------------------------------------------------ */
  var bands = reduce ? [] : Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  if (bands.length) {
    var bandTick = false;
    var updateBands = function () {
      bandTick = false;
      var vh = window.innerHeight;
      bands.forEach(function (band) {
        var r = band.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var p = (r.top + r.height / 2 - vh / 2) / (vh / 2 + r.height / 2); // -1 .. 1
        band.style.setProperty("--py", (p * -0.08 * r.height).toFixed(1) + "px");
      });
    };
    window.addEventListener("scroll", function () { if (!bandTick) { bandTick = true; raf(updateBands); } }, { passive: true });
    window.addEventListener("resize", updateBands);
    updateBands();
  }

  /* ------------------------------------------------------------------
     Home closing band: contour lines emerge with scroll.
     p runs from 0 (band just entering at the bottom of the screen) to 1
     (band fully in view). Each line draws in over its own slice of that
     range, innermost first, and the layer's opacity rises with p. The
     mapping is continuous both ways, so scrolling back up un-draws it.
     Without script or with reduced motion the lines are simply shown.
     ------------------------------------------------------------------ */
  var emergeRoot = document.querySelector("[data-emerge-root]");
  var emerge = emergeRoot && document.querySelector("[data-emerge]");
  if (emerge && !reduce) {
    var ePaths = Array.prototype.slice.call(emerge.querySelectorAll("path")).map(function (el) {
      return { el: el, o: parseFloat(el.style.getPropertyValue("--o")) || 0 };
    });
    var eLast = -1, eTick = false;
    var updateEmerge = function () {
      eTick = false;
      var r = emergeRoot.getBoundingClientRect(), vh = window.innerHeight;
      var p = clamp((vh - r.top) / Math.max(1, Math.min(r.height, vh)), 0, 1);
      if (Math.abs(p - eLast) < 0.002) return;
      eLast = p;
      var eased = p * p * (3 - 2 * p);
      emerge.style.setProperty("--e", eased.toFixed(3));
      ePaths.forEach(function (it) {
        var start = it.o * 0.5;                       // outer lines start later
        var local = clamp((p - start) / 0.5, 0, 1);
        it.el.style.strokeDashoffset = (1 - local * local * (3 - 2 * local)).toFixed(3);
      });
    };
    window.addEventListener("scroll", function () { if (!eTick) { eTick = true; raf(updateEmerge); } }, { passive: true });
    window.addEventListener("resize", updateEmerge);
    updateEmerge();
  }

  /* ------------------------------------------------------------------
     Home: the ring field carried down the page. Every [data-far] layer
     shows the same artwork, placed so its origin is the emblem's centre
     (--fx / --fy, in the layer's own coordinates). --fr is how far the
     field has spread: it grows with scroll so the leading edge stays in
     the lower part of the screen, directly below the emblem, and reaches
     the far side of each section a little later. Continuous both ways.
     Reduced motion: the layers are placed and the whole field is shown.
     ------------------------------------------------------------------ */
  var fars = Array.prototype.slice.call(document.querySelectorAll("[data-far]"));
  if (fars.length && hero) {
    var farC = { x: 0, y: 0 }, farLast = -1, farTick = false;
    var updateFar = function () {
      farTick = false;
      if (reduce) return;
      var vh = window.innerHeight, sy = window.scrollY;
      var r = Math.max(0, sy + vh * 0.88 - farC.y);
      if (Math.abs(r - farLast) < 0.5) return;
      farLast = r;
      // where a section pins a stage to the screen, its lines hold still with the stage
      var holds = fars.map(function (f) {
        if (!f._pin) return 0;
        var hd = f._pin.getBoundingClientRect().top - (f._top - sy) - f._base;
        return hd > 0.5 ? hd : 0;
      });
      fars.forEach(function (f, i) {
        if (f._top < sy + vh * 1.5 && f._top + f._h > sy - vh * 0.5) f.style.setProperty("--fr", r.toFixed(0) + "px");
        if (f._pin) f.style.setProperty("--hold", holds[i].toFixed(1) + "px");
      });
    };
    var layoutFar = function () {
      var sy = window.scrollY, h = hero.getBoundingClientRect(), m = mark && mark.getBoundingClientRect();
      if (m && m.width) {
        var vb = mark.viewBox.baseVal, k = m.width / vb.width;
        farC.x = m.left + (EMBLEM.x - vb.x) * k; farC.y = m.top + sy + (EMBLEM.y - vb.y) * k;
      } else {                                  // emblem hidden (short phones): where it would sit
        var narrow = h.width < 900;
        farC.x = h.left + h.width * (narrow ? 0.15 : 0.8); farC.y = h.top + sy + h.height * (narrow ? 0.32 : 0.45);
      }
      fars.forEach(function (f) {
        var r = f.getBoundingClientRect();
        f._top = r.top + sy; f._h = r.height;
        f.style.setProperty("--fx", (farC.x - r.left).toFixed(1) + "px");
        f.style.setProperty("--fy", (farC.y - f._top).toFixed(1) + "px");
        // a pinned (sticky) stage beside this layer, and where it sits in the section before it pins
        f._pin = null;
        Array.prototype.forEach.call(f.parentNode.children, function (k) {
          if (k === f || f._pin) return;
          [k].concat(Array.prototype.slice.call(k.children)).forEach(function (el) {
            if (!f._pin && getComputedStyle(el).position === "sticky" && el.offsetHeight > window.innerHeight * 0.6) f._pin = el;
          });
        });
        if (f._pin) {
          f._pin.style.position = "static";
          f._base = f._pin.getBoundingClientRect().top - r.top;
          f._pin.style.position = "";
        } else f.style.removeProperty("--hold");
      });
      farLast = -1; updateFar();
    };
    var farRt;
    window.addEventListener("scroll", function () { if (!farTick) { farTick = true; raf(updateFar); } }, { passive: true });
    window.addEventListener("resize", function () { clearTimeout(farRt); farRt = setTimeout(layoutFar, 140); });
    window.addEventListener("load", layoutFar);
    layoutFar();
  }

  /* ------------------------------------------------------------------
     Home footer: the rings close back into the logo.
     The page opens with the lines spreading out from the logo; it ends
     with them drawing inward around the logo above the closing
     invitation. --fr (the radius still showing) shrinks as the footer
     scrolls into view and reverses on the way back up. A fine copper
     ring settles round the emblem when the lines have closed.
     ------------------------------------------------------------------ */
  var endLayer = document.querySelector("[data-far-end]");
  var endMark = document.querySelector("[data-end-mark]");
  if (endLayer && endMark && !reduce) {
    var end = { s0: 0, s1: 1, big: 0 }, endTick = false, endLast = -1;
    var updateEnd = function () {
      endTick = false;
      var e = clamp((window.scrollY - end.s0) / Math.max(1, end.s1 - end.s0), 0, 1);
      if (Math.abs(e - endLast) < 0.0015) return;
      endLast = e;
      endLayer.style.setProperty("--fr", (190 + (end.big - 190) * Math.pow(1 - e, 1.35)).toFixed(0) + "px");
      endLayer.classList.toggle("is-arrived", e > 0.985);
    };
    var layoutEnd = function () {
      var sy = window.scrollY, vw = document.documentElement.clientWidth;
      var f = endLayer.getBoundingClientRect(), m = endMark.getBoundingClientRect();
      var x = m.left + m.width * 0.497 - f.left, y = m.top + m.height * 0.365 - f.top;   // the emblem's centre
      endLayer.style.setProperty("--fx", x.toFixed(1) + "px");
      endLayer.style.setProperty("--fy", y.toFixed(1) + "px");
      // from the footer entering at the bottom of the screen to the emblem reaching mid-screen
      // (or the end of the page, whichever comes first), so the lines close while the logo is in view
      var vh = window.innerHeight;
      end.s0 = f.top + sy - vh;
      end.s1 = Math.min(document.documentElement.scrollHeight - vh, f.top + sy + y - vh * 0.46);
      end.big = Math.hypot(Math.max(x, vw - x), Math.max(y, f.height - y)) + 330;
      endLast = -1; updateEnd();
    };
    var endRt;
    window.addEventListener("scroll", function () { if (!endTick) { endTick = true; raf(updateEnd); } }, { passive: true });
    window.addEventListener("resize", function () { clearTimeout(endRt); endRt = setTimeout(layoutEnd, 160); });
    window.addEventListener("load", layoutEnd);
    layoutEnd();
  }

  /* ------------------------------------------------------------------
     Contour lines fade away around the cursor.
     Each contour layer is followed by a soft round patch (.fade) in the
     section's background colour; it is moved to the cursor's place and
     shown while the cursor is over that section. Mouse only.
     ------------------------------------------------------------------ */
  var fades = Array.prototype.slice.call(document.querySelectorAll("[data-fade]"));
  if (fades.length && !reduce && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var fd = { x: 0, y: 0, on: false, tick: false };
    var updateFade = function () {
      fd.tick = false;
      var vh = window.innerHeight;
      fades.forEach(function (g) {
        var box = g.offsetParent; if (!box) return;
        var r = box.getBoundingClientRect();
        var near = fd.on && r.bottom > 0 && r.top < vh &&
                   fd.x > r.left - 280 && fd.x < r.right + 280 && fd.y > r.top - 280 && fd.y < r.bottom + 280;
        if (near) g.style.transform = "translate3d(" + (fd.x - r.left).toFixed(1) + "px," + (fd.y - r.top).toFixed(1) + "px,0)";
        if (g._on !== near) { g._on = near; g.classList.toggle("is-on", near); }
      });
    };
    var askFade = function () { if (!fd.tick) { fd.tick = true; raf(updateFade); } };
    window.addEventListener("pointermove", function (e) {
      if (e.pointerType && e.pointerType !== "mouse") return;
      fd.x = e.clientX; fd.y = e.clientY; fd.on = true; askFade();
    }, { passive: true });
    document.documentElement.addEventListener("mouseleave", function () { fd.on = false; askFade(); });
    window.addEventListener("scroll", askFade, { passive: true });
  }

  /* ------------------------------------------------------------------
     About: the story behind Topography, pinned and scroll-driven.
     At 900 px and wider (and when motion is allowed) the stage sticks
     under the header for about 2.2 screens. p runs 0..1 across the pin;
     the keyframes below map it to how much of the terrain line is drawn
     (d), with a hold at each of the three stops so it can be read. The
     mapping is continuous, so scrolling back up un-draws it exactly.
     Otherwise the section stays as the static drawing.
     ------------------------------------------------------------------ */
  var story = document.querySelector("[data-story]");
  var storyFig = story && story.querySelector(".profile");
  var storySvg = story && story.querySelector(".profile__svg--wide");
  if (story && storyFig && storySvg && !reduce) {
    var stTrack = story.querySelector("[data-story-track]");
    var stStage = story.querySelector("[data-story-stage]");
    var stLine = storySvg.querySelector("[data-story-line]");
    var stLead = storySvg.querySelector("[data-story-lead]");
    var stHead = storySvg.querySelector("[data-story-head]");
    var stSea = storySvg.querySelector(".profile__sea");
    var stEchoes = Array.prototype.slice.call(storySvg.querySelectorAll(".profile__echo"));
    var stMarks = Array.prototype.slice.call(storySvg.querySelectorAll("[data-story-mark]"));
    var stFeats = Array.prototype.slice.call(story.querySelectorAll("[data-story-feat]"));
    var stMQ = window.matchMedia("(min-width: 900px) and (min-height: 600px)");
    var stLen = stLine.getTotalLength();
    // where along the line (0..1) each stop sits, found by walking the path
    var stF = stMarks.map(function (m) {
      var x = parseFloat(m.getAttribute("data-x")), lo = 0, hi = stLen;
      for (var n = 0; n < 24; n++) {
        var mid = (lo + hi) / 2;
        if (stLine.getPointAtLength(mid).x < x) lo = mid; else hi = mid;
      }
      return lo / stLen;
    });
    // pin progress -> drawn fraction: draw, hold, draw, hold, draw, hold, finish
    var stP = [0, 0.07, 0.24, 0.40, 0.56, 0.72, 0.82, 0.88, 1];
    var stD = [0, stF[0], stF[0], stF[1], stF[1], stF[2], stF[2], 1, 1];
    var stOn = false, stTick = false, stLast = -1, stFocus = -2, stAll = null;
    var drawnAt = function (p) {
      for (var i = 1; i < stP.length; i++) {
        if (p <= stP[i]) {
          var t = (p - stP[i - 1]) / (stP[i] - stP[i - 1]);
          t = t * t * (3 - 2 * t);
          return stD[i - 1] + (stD[i] - stD[i - 1]) * t;
        }
      }
      return 1;
    };
    var stClear = function () {
      [stLine, stLead, stHead, stSea].concat(stEchoes).forEach(function (el) { el.removeAttribute("style"); });
      stHead.removeAttribute("transform");
      stMarks.concat(stFeats).forEach(function (el) { el.classList.remove("is-reached", "is-focus", "is-past"); });
      story.classList.remove("is-all");
      stLast = -1; stFocus = -2; stAll = null;
    };
    var stFrame = function () {
      stTick = false;
      if (!stOn) return;
      var r = stTrack.getBoundingClientRect();
      var top = parseFloat(getComputedStyle(stStage).top) || 0;
      var p = clamp((top - r.top) / Math.max(1, r.height - stStage.offsetHeight), 0, 1);
      if (Math.abs(p - stLast) < 0.0005) return;
      stLast = p;
      var d = drawnAt(p);
      stLine.style.strokeDashoffset = (1 - d).toFixed(4);
      stEchoes.forEach(function (el, i) { el.style.strokeDashoffset = (1 - clamp(d - 0.015 * (i + 1), 0, 1)).toFixed(4); });
      stSea.style.opacity = (0.45 * clamp((d - stF[1]) / 0.12, 0, 1)).toFixed(3);
      var moving = d > 0.002 && d < 0.998;
      stLead.style.strokeDashoffset = (-(d - 0.028)).toFixed(4);
      stLead.style.opacity = moving ? "1" : "0";
      var pt = stLine.getPointAtLength(d * stLen);
      stHead.setAttribute("transform", "translate(" + pt.x.toFixed(1) + " " + pt.y.toFixed(1) + ")");
      stHead.style.opacity = moving ? "1" : "0";
      var reached = -1;
      for (var i = 0; i < stF.length; i++) if (d >= stF[i] - 0.004) reached = i;
      var all = p >= stP[7];
      if (reached !== stFocus || all !== stAll) {
        stFocus = reached; stAll = all;
        stMarks.forEach(function (m, k) {
          m.classList.toggle("is-reached", k <= reached);
          m.classList.toggle("is-focus", k === reached && !all);
        });
        stFeats.forEach(function (f, k) {
          f.classList.toggle("is-focus", k === reached);
          f.classList.toggle("is-past", k < reached);
        });
        story.classList.toggle("is-all", all);
      }
    };
    var stAsk = function () { if (!stTick) { stTick = true; raf(stFrame); } };
    var stSet = function () {
      var on = stMQ.matches;
      if (on === stOn) { stAsk(); return; }
      stOn = on;
      story.classList.toggle("is-scrub", on);
      storyFig.classList.toggle("draw", !on);
      storyFig.classList.add("is-in");
      stClear();
      if (on) stFrame();
    };
    stMQ.addEventListener("change", stSet);
    window.addEventListener("scroll", stAsk, { passive: true });
    window.addEventListener("resize", stAsk);
    stSet();
  }

  /* ------------------------------------------------------------------
     Contact form
     mode "email":    no form service configured yet; composes an email
                      in the visitor's mail app and says so plainly.
     mode "endpoint": posts to the configured form service with loading,
                      success and error states.
     ------------------------------------------------------------------ */
  var form = document.querySelector("[data-form]");
  if (form) {
    var status = form.querySelector("[data-form-status]");
    var submit = form.querySelector("[type=submit]");
    var submitHTML = submit.innerHTML;
    var email = form.getAttribute("data-email");
    var rules = {
      name: function (v) { return v.trim() ? "" : "Please enter your name."; },
      email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? "" : "Please enter a valid email address."; },
      message: function (v) { return v.trim().length >= 10 ? "" : "Please add a short message (at least 10 characters)."; }
    };
    var showError = function (name, msg) {
      var input = form.elements[name];
      var err = document.getElementById(input.id + "-error");
      input.setAttribute("aria-invalid", msg ? "true" : "false");
      err.textContent = msg;
      err.hidden = !msg;
    };
    var setStatus = function (msg, kind) {
      status.textContent = msg;
      status.className = "form__status" + (kind ? " is-" + kind : "");
    };
    Object.keys(rules).forEach(function (name) {
      form.elements[name].addEventListener("input", function () {
        if (this.getAttribute("aria-invalid") === "true") showError(name, rules[name](this.value));
      });
      form.elements[name].addEventListener("blur", function () {
        if (this.value) showError(name, rules[name](this.value));
      });
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var firstBad = null;
      Object.keys(rules).forEach(function (name) {
        var msg = rules[name](form.elements[name].value);
        showError(name, msg);
        if (msg && !firstBad) firstBad = form.elements[name];
      });
      if (firstBad) { setStatus("Please check the highlighted fields.", "error"); firstBad.focus(); return; }
      if (form.elements._gotcha && form.elements._gotcha.value) return; // likely a bot

      var f = new FormData(form);
      if (form.getAttribute("data-mode") !== "endpoint") {
        var subject = "Website inquiry: " + (f.get("interest") || "General");
        var body = "Name: " + f.get("name") + "\nCompany: " + (f.get("company") || "") +
          "\nEmail: " + f.get("email") + "\nArea of interest: " + f.get("interest") + "\n\n" + f.get("message");
        window.location.href = "mailto:" + email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
        setStatus("Your email app should open with this message ready to send. If it does not, please write to " + email + ".", "");
        return;
      }

      submit.disabled = true;
      form.setAttribute("aria-busy", "true");
      submit.textContent = "Sending…";
      setStatus("", "");
      fetch(form.action, { method: "POST", body: f, headers: { Accept: "application/json" } })
        .then(function (res) {
          if (!res.ok) throw new Error("HTTP " + res.status);
          form.reset();
          setStatus("Thank you. Your message has been sent and Marcie will reply by email.", "success");
        })
        .catch(function () {
          setStatus("Sorry, the message could not be sent. Please email " + email + " directly.", "error");
        })
        .then(function () {
          submit.disabled = false;
          form.removeAttribute("aria-busy");
          submit.innerHTML = submitHTML;
        });
    });
  }

  /* ------------------------------------------------------------------
     Contact: typewriter heading. Plays once when the page is entered.
     Characters are already laid out (only their opacity changes), so the
     layout never shifts and the form is usable throughout. ~950 ms on an
     ease-in-out curve; a thin cursor follows the last character shown and
     fades out at the end. Reduced motion: the heading is shown at once.
     ------------------------------------------------------------------ */
  var tw = document.querySelector("[data-typewriter]");
  if (tw) {
    var twChars = Array.prototype.slice.call(tw.querySelectorAll(".tw__c"));
    var twCursor = tw.querySelector(".tw__cursor");
    if (reduce || !twChars.length) {
      tw.classList.add("tw--static");
    } else {
      var twPlace = function (i, before) {
        var hr = tw.getBoundingClientRect(), c = twChars[i].getBoundingClientRect();
        twCursor.style.setProperty("--tx", ((before ? c.left : c.right) - hr.left + 3).toFixed(1) + "px");
        twCursor.style.setProperty("--ty", (c.top - hr.top + c.height * 0.1).toFixed(1) + "px");
        twCursor.style.height = (c.height * 0.8).toFixed(1) + "px";
      };
      var TW_TOTAL = 950, TW_DELAY = 180, twShown = 0, twStart = null;
      twPlace(0, true);
      tw.classList.add("is-typing");
      var twStep = function (now) {
        if (twStart === null) twStart = now + TW_DELAY;
        var p = clamp((now - twStart) / TW_TOTAL, 0, 1);
        var e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
        var target = Math.round(e * twChars.length);
        while (twShown < target) { twChars[twShown].classList.add("on"); twShown++; }
        if (twShown) twPlace(twShown - 1, false);
        if (p < 1) raf(twStep);
        else { tw.classList.remove("is-typing"); tw.classList.add("is-done"); }
      };
      raf(twStep);
    }
  }

  /* Page entrances: replay the opening animation when a page is restored
     from the back/forward cache (a normal load runs it from CSS). */
  window.addEventListener("pageshow", function (e) {
    if (!e.persisted || reduce) return;
    doc.classList.remove("enter"); void doc.offsetWidth; doc.classList.add("enter");
  });

  /* Footer year */
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
