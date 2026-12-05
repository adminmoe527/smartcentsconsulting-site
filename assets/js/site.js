/* Smart Cents Solutions — site behavior
   1. Mobile menu
   2. MK Files feed: renders data/mk-files.json (written by the posting agent) */
(function () {
  "use strict";

  // Language and base path. The Spanish page lives in /es/ and sets data-base="../".
  var root = document.documentElement;
  var ES = (root.lang || "").toLowerCase().indexOf("es") === 0;
  var BASE = root.getAttribute("data-base") || "";
  var T = ES ? {
    file: "Expediente", locale: "es-US",
    required: "Se requieren el nombre, un correo electrónico válido y un mensaje.",
    sending: "Enviando…",
    ok: "Recibido. Le responderemos directamente.",
    fail: function (to) { return "No se pudo enviar. Llame al 732.936.6277 o escriba a " + to + "."; },
    mail: "Su programa de correo debería abrirse con este mensaje ya escrito. Presione enviar allí para entregarlo."
  } : {
    file: "File", locale: "en-US",
    required: "Name, a valid email, and a message are required.",
    sending: "Sending…",
    ok: "Received. You will hear from us directly.",
    fail: function (to) { return "That did not go through. Call 732.936.6277 or email " + to + "."; },
    mail: "Your email program should open with this message filled in. Press send there to deliver it."
  };

  // 1. Mobile menu
  var btn = document.querySelector(".menu");
  var nav = document.getElementById("nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.tagName === "A") {
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
      }
    });
  }

  var yr = document.getElementById("yr");
  if (yr) yr.textContent = String(new Date().getFullYear());

  // 2. MK Files feed
  function safeUrl(u) {
    return typeof u === "string" && /^https:\/\//i.test(u) ? u : null;
  }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function fmtDate(iso) {
    var d = new Date(iso + "T12:00:00");
    if (isNaN(d)) return "";
    return d.toLocaleDateString(T.locale, { year: "numeric", month: "long", day: "numeric" });
  }

  var list = document.getElementById("mk-list");
  var chans = document.querySelectorAll("[data-channels]");

  fetch(BASE + "data/mk-files.json", { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      // Social channels: rendered everywhere a [data-channels] container exists
      chans.forEach(function (box) {
        (data.channels || []).forEach(function (c) {
          var href = safeUrl(c.url);
          if (!href || !c.name) return;
          var a = el("a", null, c.name);
          a.href = href; a.rel = "noopener";
          if (box.getAttribute("data-as") === "list") {
            var li = el("li"); li.appendChild(a); box.appendChild(li);
          } else {
            box.appendChild(a);
          }
        });
        if (box.children.length) box.hidden = false;
      });
      if (!list) return;

      // Files, newest first, capped
      var files = (data.files || []).filter(function (f) { return f && f.title; });
      files.sort(function (a, b) { return String(b.date || "").localeCompare(String(a.date || "")); });
      files = files.slice(0, data.show || 5);
      if (!files.length) return; // keep the default row

      list.textContent = "";
      files.forEach(function (f) {
        var li = el("li");
        var href = safeUrl(f.url);
        var row = el(href ? "a" : "div", href ? null : "row");
        if (href) { row.href = href; row.rel = "noopener"; }
        row.appendChild(el("span", "no", f.number ? T.file + " " + f.number : T.file));
        var t = el("span", "t", f.title);
        var sub = [fmtDate(f.date || ""), f.summary || ""].filter(Boolean).join(" · ");
        if (sub) t.appendChild(el("span", "d", sub));
        row.appendChild(t);
        li.appendChild(row);
        list.appendChild(li);
      });
    })
    .catch(function () { /* feed unavailable: default row stays */ });

  // 3. Contact form
  //    data-endpoint set  -> POST the fields as JSON to that URL (form service)
  //    data-endpoint empty -> open the visitor's email program with the message filled in
  var form = document.getElementById("contact-form");
  var note = document.getElementById("form-note");
  if (!form || !note) return;
  function say(text, cls) { note.textContent = text; note.className = "form-note" + (cls ? " " + cls : ""); }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = form.elements, ok = true;
    ["name", "email", "message"].forEach(function (n) {
      var bad = !f[n].value.trim() || (n === "email" && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f[n].value.trim()));
      f[n].classList.toggle("bad", bad);
      if (bad) ok = false;
    });
    if (!ok) { say(T.required, "err"); return; }
    if (f.website.value) return; // spam trap

    var data = {
      name: f.name.value.trim(), company: f.company.value.trim(), email: f.email.value.trim(),
      phone: f.phone.value.trim(), topic: f.topic.value, referred_by: f.referred_by.value.trim(),
      message: f.message.value.trim()
    };
    var endpoint = form.getAttribute("data-endpoint");

    // Fields the mailbox workflow reads: subject, body (HTML), email (reply-to)
    function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
    data.subject = "Website inquiry: " + data.topic + " (" + data.name + ")";
    data.body = [
      ["Name", data.name], ["Company", data.company], ["Email", data.email], ["Phone", data.phone],
      ["About", data.topic], ["Referred by", data.referred_by], ["Page language", ES ? "Spanish" : "English"]
    ].map(function (r) { return "<b>" + r[0] + ":</b> " + esc(r[1] || "-"); }).join("<br>") +
      "<br><br>" + esc(data.message).replace(/\n/g, "<br>") +
      "<br><br><i>Sent from the contact form at www.smartcentsconsulting.com</i>";

    if (endpoint) {
      say(T.sending);
      fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); form.reset(); say(T.ok, "ok"); })
        .catch(function () { say(T.fail(form.getAttribute("data-to")), "err"); });
      return;
    }

    var body = [
      "Name: " + data.name, "Company: " + data.company, "Email: " + data.email, "Phone: " + data.phone,
      "About: " + data.topic, "Referred by: " + data.referred_by, "", data.message
    ].join("\n");
    window.location.href = "mailto:" + form.getAttribute("data-to") +
      "?subject=" + encodeURIComponent("New inquiry: " + data.topic) + "&body=" + encodeURIComponent(body);
    say(T.mail, "ok");
  });
})();
