// E2M Lab site — the only script on the site.
(function () {
  // 1. Looping clips are decorative: if the visitor prefers reduced motion,
  //    leave them paused on their poster frame and hand them a play button.
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) {
    document.querySelectorAll("video[autoplay]").forEach(function (v) {
      v.removeAttribute("autoplay");
      v.pause();
      v.controls = true;
    });
  }

  // 2. Full-length clips: clicking a loop, or its "watch the full clip" link,
  //    opens the full video with controls in a dialog. Without JavaScript the
  //    links simply open the video file. A loop that shows its own controls
  //    (reduced motion, above) is left to them, so its play button plays the
  //    loop in place; the link beside it still opens the full clip.
  var box = document.getElementById("lightbox");
  if (!box || typeof box.showModal !== "function") return;
  var player = box.querySelector("video");

  function open(src) {
    player.src = src;
    box.showModal();
    player.play().catch(function () {});
  }
  function close() {
    player.pause();
    player.removeAttribute("src");
    player.load();
    if (box.open) box.close();
  }

  document.querySelectorAll("[data-full]").forEach(function (el) {
    el.addEventListener("click", function (e) {
      if (el.tagName === "VIDEO" && el.controls) return;
      e.preventDefault();
      open(el.getAttribute("data-full"));
    });
  });
  box.querySelector(".lightbox-close").addEventListener("click", close);
  box.addEventListener("click", function (e) { if (e.target === box) close(); }); // click on the backdrop
  box.addEventListener("close", close);
})();
