/*
 * Ledger drills: learn by solving.
 *
 * 1. The drill page ([data-solve]) shows one question at a time: for a journal drill the
 *    debit account, then the credit account, then the amount of each transaction; for other
 *    drills one field at a time. Check sends that one answer to /drill/<id>/check, which
 *    marks it without saving anything, and a feedback sheet says why it is right or what the
 *    answer is. A checked answer is kept as given, so the final score is honest. After the
 *    last question the learner marks the whole form as before.
 * 2. The results page ([data-stepper]) shows one marked item at a time with Back and Next.
 *
 * Without JavaScript nothing is hidden, so both pages work as plain forms and lists.
 * The only network call is the same-site check; no storage, no global key handlers.
 */
(function () {
  "use strict";

  function setUp(root) {
    var steps = Array.prototype.slice.call(root.querySelectorAll("[data-step]"));
    if (steps.length < 2) return;
    var links = Array.prototype.slice.call(root.querySelectorAll("[data-step-to]"));
    var showAll = root.querySelector("[data-step-all]") || document.querySelector("[data-step-all]");
    var current = 0;
    var all = false;

    function answered(step) {
      var fields = step.querySelectorAll("select, input[type=text]");
      for (var i = 0; i < fields.length; i++) {
        if (!fields[i].value) return false;
      }
      return fields.length > 0;
    }

    function render(focus) {
      steps.forEach(function (step, i) {
        step.hidden = !all && i !== current;
        var buttons = step.querySelector("[data-step-buttons]");
        if (buttons) buttons.hidden = all;
      });
      links.forEach(function (link) {
        var i = Number(link.getAttribute("data-step-to"));
        if (!all && i === current) link.setAttribute("aria-current", "step");
        else link.removeAttribute("aria-current");
        if (steps[i] && steps[i].querySelector("select, input")) {
          link.classList.toggle("done", answered(steps[i]));
        }
      });
      if (showAll) {
        showAll.hidden = false;
        showAll.textContent = all ? showAll.getAttribute("data-label-one") : showAll.getAttribute("data-label-all");
      }
      if (focus && !all) {
        var target = steps[current].querySelector("select, input, h2, .step-text") || steps[current];
        if (!target.hasAttribute("tabindex") && !/^(SELECT|INPUT)$/.test(target.tagName)) target.setAttribute("tabindex", "-1");
        target.focus({ preventScroll: false });
      }
    }

    function go(i) {
      current = Math.max(0, Math.min(steps.length - 1, i));
      all = false;
      render(true);
    }

    root.classList.add("is-stepping");
    if (showAll) {
      showAll.setAttribute("data-label-all", showAll.textContent);
      showAll.setAttribute("data-label-one", "Show one at a time");
      showAll.addEventListener("click", function () { all = !all; render(false); });
    }
    links.forEach(function (link) {
      link.addEventListener("click", function () { go(Number(link.getAttribute("data-step-to"))); });
    });
    steps.forEach(function (step, i) {
      var next = step.querySelector("[data-step-next]");
      var prev = step.querySelector("[data-step-prev]");
      if (next) next.addEventListener("click", function () { go(i + 1); });
      if (prev) prev.addEventListener("click", function () { go(i - 1); });
      // Enter in a field moves to the next transaction instead of marking early.
      step.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !all && i < steps.length - 1 && e.target.tagName === "INPUT") {
          e.preventDefault();
          go(i + 1);
        }
      });
      step.addEventListener("change", function () { render(false); });
    });
    render(false);
  }

  document.addEventListener("DOMContentLoaded", function () {
    Array.prototype.forEach.call(document.querySelectorAll("[data-stepper]"), setUp);
  });
})();

(function () {
  "use strict";

  var CHEERS = ["Spot on!", "Correct!", "Nice work!", "Exactly right!", "You've got it!"];

  function setUp(root) {
    var form = root.querySelector("form");
    var parts = Array.prototype.slice.call(root.querySelectorAll(".part"));
    if (!form || !parts.length) return;
    var steps = Array.prototype.slice.call(root.querySelectorAll("[data-step]"));
    var checkBtn = root.querySelector("[data-check]");
    var finalBox = root.querySelector("[data-final]");
    var done = root.querySelector("[data-done]");
    var sheet = root.querySelector("[data-sheet]");
    var sheetTitle = sheet.querySelector("[data-sheet-title]");
    var sheetText = sheet.querySelector("[data-sheet-text]");
    var cont = sheet.querySelector("[data-continue]");
    var progress = root.querySelector("[data-progress]");
    var fill = root.querySelector("[data-progress-fill]");
    var count = root.querySelector("[data-progress-count]");
    var bar = progress ? progress.querySelector("[role=progressbar]") : null;
    var showAll = root.querySelector("[data-show-all]");
    var url = root.getAttribute("data-check-url");
    var kind = root.getAttribute("data-kind");
    var token = (form.querySelector("input[name=csrf_token]") || {}).value || "";
    var current = 0;
    var checked = 0;
    var cheer = 0;
    var solving = true;

    function inputs(part) { return part.querySelectorAll("input:not([type=hidden]), select"); }

    function valueOf(part) {
      var fields = inputs(part);
      for (var i = 0; i < fields.length; i++) {
        var f = fields[i];
        if (f.type === "radio") { if (f.checked) return f.value; }
        else if (f.value.trim()) return f.value.trim();
      }
      return "";
    }

    function stepOf(part) { return part.closest("[data-step]"); }

    function render(focus) {
      var part = parts[current];
      var step = part ? stepOf(part) : null;
      steps.forEach(function (s) { s.hidden = solving && s !== step; });
      parts.forEach(function (p) { p.hidden = solving && p !== part; });
      var finished = current >= parts.length;
      if (done) done.hidden = !(solving && finished);
      finalBox.hidden = solving && !finished;
      checkBtn.hidden = !solving || finished;
      checkBtn.disabled = !part || !valueOf(part);
      var pct = Math.round(100 * checked / parts.length);
      if (fill) fill.style.width = pct + "%";
      if (bar) bar.setAttribute("aria-valuenow", String(pct));
      if (count) count.textContent = Math.min(current + 1, parts.length) + " / " + parts.length;
      if (showAll) showAll.textContent = solving ? "Show every question on one page" : "Back to one question at a time";
      if (focus) {
        var target = finished ? done : part.querySelector(".part-q");
        if (target) {
          if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
          target.focus({ preventScroll: false });
        }
      }
    }

    function lock(part) {
      part.setAttribute("data-locked", valueOf(part));
      Array.prototype.forEach.call(inputs(part), function (f) {
        if (f.type === "text") f.readOnly = true;
      });
    }

    function keepLocked(part, e) {
      var kept = part.getAttribute("data-locked");
      if (kept === null) return false;
      var f = e.target;
      if (f.type === "radio") {
        Array.prototype.forEach.call(part.querySelectorAll("input[type=radio]"), function (r) { r.checked = r.value === kept; });
      } else if (f.tagName === "SELECT") {
        f.value = kept;
      }
      return true;
    }

    function markCards(part, ok, expected) {
      var mine = part.querySelector("input[type=radio]:checked");
      if (mine) mine.closest(".choice").classList.add(ok ? "is-right" : "is-wrong");
      if (!ok && expected) {
        Array.prototype.forEach.call(part.querySelectorAll(".choice"), function (c) {
          var name = c.querySelector(".choice-name");
          if (name && name.textContent.trim() === expected) c.classList.add("is-answer");
        });
      }
      part.classList.add(ok ? "was-right" : "was-wrong");
    }

    function fillT(part, expected) {
      var step = stepOf(part);
      var side = part.getAttribute("data-part");
      if (!step || !expected) return;
      if (side === "debit" || side === "credit") {
        var name = step.querySelector('[data-t-name="' + side + '"]');
        if (name) { name.textContent = expected; name.classList.add("known"); }
      } else if (side === "amount") {
        Array.prototype.forEach.call(step.querySelectorAll("[data-t-amount]"), function (a) { a.textContent = expected; });
      }
    }

    function showSheet(result) {
      var ok = result.ok;
      sheet.classList.remove("ok", "bad", "plain");
      if (ok === true) {
        sheet.classList.add("ok");
        sheetTitle.textContent = CHEERS[cheer++ % CHEERS.length];
        sheetText.textContent = result.why || "That's right.";
      } else if (ok === false) {
        sheet.classList.add("bad");
        sheetTitle.textContent = "Not quite";
        sheetText.textContent = result.why || ("The answer is " + result.expected + ".");
      } else {
        sheet.classList.add("plain");
        sheetTitle.textContent = "Answer saved";
        sheetText.textContent = "It will be marked with the rest when you finish.";
      }
      sheet.hidden = false;
      checkBtn.hidden = true;
      cont.focus();
    }

    function check() {
      var part = parts[current];
      if (!part || !valueOf(part) || checkBtn.disabled) return;
      checkBtn.disabled = true;
      var body = new FormData();
      body.append("csrf_token", token);
      if (kind === "journal") {
        body.append("step", stepOf(part).getAttribute("data-index"));
        body.append("part", part.getAttribute("data-part"));
        body.append("value", valueOf(part));
      } else {
        body.append("field", stepOf(part).getAttribute("data-field"));
        parts.forEach(function (p) { var s = stepOf(p); if (s) body.append(s.getAttribute("data-field"), valueOf(p)); });
      }
      lock(part);
      fetch(url, { method: "POST", body: body, credentials: "same-origin", headers: { "X-CSRFToken": token } })
        .then(function (r) { if (!r.ok) throw new Error("check failed"); return r.json(); })
        .catch(function () { return { ok: null }; })
        .then(function (result) {
          if (result.ok !== null) {
            markCards(part, result.ok, result.expected);
            fillT(part, result.expected);
            var box = part.querySelector("[data-feedback]");
            if (box) {
              box.textContent = (result.ok ? "Correct. " : "Not quite. ") + (result.why || "");
              box.className = "feedback-box " + (result.ok ? "ok" : "bad");
              box.hidden = false;
            }
          }
          showSheet(result);
        });
    }

    function next() {
      sheet.hidden = true;
      checked += 1;
      current += 1;
      render(true);
    }

    root.classList.add("is-solving");
    if (progress) progress.hidden = false;
    if (showAll) {
      showAll.hidden = false;
      showAll.addEventListener("click", function () {
        solving = !solving;
        root.classList.toggle("is-solving", solving);
        sheet.hidden = true;
        render(false);
      });
    }
    checkBtn.addEventListener("click", check);
    cont.addEventListener("click", next);
    parts.forEach(function (part) {
      part.addEventListener("change", function (e) { if (!keepLocked(part, e)) render(false); });
      part.addEventListener("input", function () { render(false); });
      part.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && solving && e.target.tagName === "INPUT") {
          e.preventDefault();
          if (sheet.hidden) check(); else next();
        }
      });
    });
    render(false);
  }

  document.addEventListener("DOMContentLoaded", function () {
    Array.prototype.forEach.call(document.querySelectorAll("[data-solve]"), setUp);
  });
})();
