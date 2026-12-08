/* Booking form: client-side validation only. Nothing is sent anywhere. */
(function () {
  var form = document.getElementById("book-form");
  if (!form) return;
  var ok = document.getElementById("book-ok");
  var rules = {
    name: function (v) { return v.trim().length < 2 ? "Please tell us your name." : ""; },
    email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? "" : "Enter an email address like name@example.com."; },
    phone: function (v) { return v.trim() === "" || v.replace(/\D/g, "").length >= 10 ? "" : "That phone number looks short. Include the area code."; },
    area: function (v) { return v ? "" : "Pick the closest match. You can change it at the visit."; }
  };
  function check(el) {
    var wrap = el.closest(".f"), msg = wrap.querySelector(".err");
    var text = rules[el.name] ? rules[el.name](el.value) : "";
    msg.textContent = text;
    wrap.classList.toggle("bad", !!text);
    el.setAttribute("aria-invalid", text ? "true" : "false");
    return !text;
  }
  var fields = Array.prototype.slice.call(form.querySelectorAll("[name]")).filter(function (e) { return rules[e.name]; });
  fields.forEach(function (el) {
    el.addEventListener("blur", function () { if (el.value !== "") check(el); });
    el.addEventListener("input", function () { if (el.closest(".f").classList.contains("bad")) check(el); });
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var first = null;
    fields.forEach(function (el) { if (!check(el) && !first) first = el; });
    if (first) { ok.classList.remove("show"); first.focus(); return; }
    ok.classList.add("show");
    ok.focus();
    form.reset();
  });
})();
