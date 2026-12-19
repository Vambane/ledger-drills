/*
 * Ledger drills: one step at a time.
 *
 * A container marked data-stepper holds several [data-step] blocks (the transactions of a
 * journal drill, or the marked items on a results page). With JavaScript on, only one step
 * shows at a time, with Back and Next buttons and a side list ([data-step-to]) to jump
 * between them. "Show all" ([data-step-all]) puts every step back on the page.
 * Without JavaScript nothing is hidden, so the page still works as one long form.
 * Marking is unchanged: the whole form is still sent and marked by the server at the end.
 * No network, no storage, no global key handlers.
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
