// Theme toggle (remembered per browser; falls back gracefully if storage is blocked)
(function () {
  var root = document.documentElement;
  function stored() { try { return localStorage.getItem("theme"); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem("theme", v); } catch (e) {} }
  var initial = stored() || "light";
  root.setAttribute("data-bs-theme", initial);

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-theme-toggle]");
    if (!btn) return;
    var next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-bs-theme", next);
    save(next);
  });
})();

document.addEventListener("DOMContentLoaded", function () {
  // Heatmap blend slider on the result page
  var slider = document.getElementById("blend");
  var top = document.getElementById("blend-top");
  if (slider && top) {
    var apply = function () { top.style.opacity = slider.value / 100; };
    slider.addEventListener("input", apply);
    apply();
  }

  // Upload: live preview + drag highlight
  var input = document.getElementById("id_image");
  var zone = document.getElementById("dropzone");
  var preview = document.getElementById("preview");
  if (input && zone) {
    input.addEventListener("change", function () {
      var file = input.files && input.files[0];
      if (file && preview) {
        preview.src = URL.createObjectURL(file);
        preview.classList.remove("d-none");
        zone.querySelector("[data-label]").textContent = file.name;
      }
    });
    ["dragenter", "dragover"].forEach(function (ev) {
      zone.addEventListener(ev, function () { zone.classList.add("drag"); });
    });
    ["dragleave", "drop"].forEach(function (ev) {
      zone.addEventListener(ev, function () { zone.classList.remove("drag"); });
    });
  }

  // Prevent double submits on upload (inference can take a second or two)
  var upload = document.getElementById("upload-form");
  if (upload) {
    upload.addEventListener("submit", function () {
      var b = upload.querySelector("[type=submit]");
      if (b) { b.disabled = true; b.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analysing…'; }
    });
  }
});
