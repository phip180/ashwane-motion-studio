// Whiteboard ink helper, adapted from the registry block whiteboard-ink (measured dash draw-on,
// marker nib riding the ink front, lifted hop between strokes). Seek-safe: every visual is a
// function of timeline time. Usage inside a scene:
//   var ink = Ink(root, tl);           // root holds <svg class="board"> with a <g class="pen">
//   ink.draw("#coin path", 1.2, 0.9);  // strokes in document order, sequential, total 0.9 s
//   ink.write("#title", 2.0, 1.4);     // <text> revealed left→right under a clip, pen on the edge
//   ink.pop("#x", 3.1);                // instant-ish appear (fills, highlighter)
//   ink.lift(4.0);                     // pen leaves the board
(function () {
  "use strict";
  window.Ink = function (root, tl) {
    var svg = root.querySelector("svg.board");
    var pen = svg.querySelector(".pen");
    var NS = "http://www.w3.org/2000/svg";
    var penAt = null; // last pen pose, for hops
    gsap.set(pen, { opacity: 0, x: 960, y: 1200 });

    function els(sel) {
      return [].concat(sel).reduce(function (a, s) {
        return a.concat(typeof s === "string" ? Array.from(svg.querySelectorAll(s)) : [s]);
      }, []);
    }
    function place(p) { gsap.set(pen, { x: p.x, y: p.y }); }
    // Scenes off screen at build time are display:none: getCTM/getBBox give null/0 there.
    // Our boards keep a 1:1 viewBox with no group transforms, so identity is exact.
    function mat(el) { var m = el.getCTM(), s = svg.getCTM(); return m && s ? s.inverse().multiply(m) : new DOMMatrix(); }
    function bbox(el) {
      var b = el.getBBox();
      if (b && b.width > 0) return b;
      var cs = getComputedStyle(el), tmp = document.createElementNS(NS, "svg"), c = el.cloneNode(true);
      tmp.setAttribute("width", "1920"); tmp.setAttribute("height", "1080");
      tmp.style.cssText = "position:absolute;left:-10000px;top:0;visibility:hidden";
      c.removeAttribute("id"); c.removeAttribute("clip-path");
      c.style.fontFamily = cs.fontFamily; c.style.fontWeight = cs.fontWeight;
      tmp.appendChild(c); document.body.appendChild(tmp);
      b = c.getBBox(); b = { x: b.x, y: b.y, width: b.width, height: b.height };
      tmp.remove();
      return b;
    }

    // Hop from the last pose to `to`, arcing up; shows the pen if hidden.
    function hop(to, at) {
      var from = penAt || { x: to.x + 60, y: to.y + 160 };
      var st = { p: 0 };
      tl.set(pen, { opacity: 1 }, at - 0.16);
      tl.to(st, { p: 1, duration: 0.16, ease: "power2.out", onUpdate: function () {
        var q = st.p;
        place({ x: from.x + (to.x - from.x) * q, y: from.y + (to.y - from.y) * q - Math.sin(Math.PI * q) * 26 });
      } }, at - 0.16);
      penAt = to;
    }

    function draw(sel, at, dur) {
      var list = els(sel).map(function (path) {
        var len = path.getTotalLength(), m = mat(path);
        path.style.strokeDasharray = len + " " + len;
        path.style.strokeDashoffset = String(len);
        return { path: path, len: len, m: m };
      });
      if (!list.length) return at;
      var total = list.reduce(function (a, s) { return a + s.len; }, 0);
      var gaps = 0.08 * (list.length - 1), budget = Math.max(0.1, dur - gaps), t = at;
      list.forEach(function (s, i) {
        var d = budget * s.len / total;
        var pt = function (q) { return s.path.getPointAtLength(q * s.len).matrixTransform(s.m); };
        if (i === 0) hop(pt(0), t); else { var p0 = pt(0), st0 = { p: 0 }, from = penAt;
          tl.to(st0, { p: 1, duration: 0.08, ease: "power1.inOut", onUpdate: function () {
            var q = st0.p; place({ x: from.x + (p0.x - from.x) * q, y: from.y + (p0.y - from.y) * q - Math.sin(Math.PI * q) * 14 });
          } }, t - 0.08); }
        var st = { p: 0 };
        tl.to(st, { p: 1, duration: d, ease: "power1.inOut", onUpdate: function () {
          s.path.style.strokeDashoffset = String((1 - st.p) * s.len);
          place(pt(st.p));
        } }, t);
        t += d + (i < list.length - 1 ? 0.08 : 0);
        penAt = pt(1);
      });
      return t;
    }

    // Handwriting: a clip rect grows left→right over the text; pen rides the edge with a small
    // deterministic bob so it reads as writing.
    function write(sel, at, dur) {
      var t = at;
      els(sel).forEach(function (el) {
        var b = bbox(el), m = mat(el);
        window.__inkClipN = (window.__inkClipN || 0) + 1;
        var id = "inkclip" + window.__inkClipN; // global: every scene shares one document
        var cp = document.createElementNS(NS, "clipPath"); cp.setAttribute("id", id);
        var r = document.createElementNS(NS, "rect");
        r.setAttribute("x", b.x - 4); r.setAttribute("y", b.y - 20);
        r.setAttribute("width", 0); r.setAttribute("height", b.height + 40);
        cp.appendChild(r); el.parentNode.insertBefore(cp, el); el.setAttribute("clip-path", "url(#" + id + ")");
        var w = b.width + 8, d = dur * (b.width / Math.max(1, els(sel).reduce(function (a, e) { return a + bbox(e).width; }, 0)));
        var start = new DOMPoint(b.x, b.y + b.height * 0.62).matrixTransform(m);
        hop(start, t);
        var st = { p: 0 };
        tl.to(st, { p: 1, duration: d, ease: "none", onUpdate: function () {
          r.setAttribute("width", st.p * w);
          var x = b.x + st.p * b.width, y = b.y + b.height * (0.45 + 0.22 * Math.sin(st.p * b.width / 9));
          place(new DOMPoint(x, y).matrixTransform(m));
        } }, t);
        t += d;
        penAt = new DOMPoint(b.x + b.width, b.y + b.height * 0.6).matrixTransform(m);
      });
      return t;
    }

    function pop(sel, at, dur) {
      els(sel).forEach(function (el) {
        var o = parseFloat(el.getAttribute("opacity") || "1"); // keep authored opacity (tints)
        tl.fromTo(el, { opacity: 0 }, { opacity: o, duration: dur || 0.25, ease: "power1.out" }, at);
      });
      return at + (dur || 0.25);
    }
    // Highlighter swipe: a rect scaled from its left edge.
    function swipe(sel, at, dur) {
      els(sel).forEach(function (el) {
        tl.fromTo(el, { scaleX: 0, opacity: 0.9 }, { scaleX: 1, duration: dur || 0.4, ease: "power2.out", svgOrigin: el.getAttribute("x") + " " + el.getAttribute("y") }, at);
      });
      return at + (dur || 0.4);
    }
    function lift(at) {
      var from = penAt || { x: 960, y: 900 };
      tl.to(pen, { x: from.x + 140, y: from.y + 380, opacity: 0, duration: 0.45, ease: "power2.in" }, at);
      penAt = null;
    }
    // Board clears before the next scene: everything fades a touch upward.
    function clear(at) {
      tl.to(svg.querySelector(".art"), { opacity: 0, duration: 0.3, ease: "power1.in" }, at);
    }
    return { draw: draw, write: write, pop: pop, swipe: swipe, lift: lift, clear: clear, hop: hop };
  };
})();
