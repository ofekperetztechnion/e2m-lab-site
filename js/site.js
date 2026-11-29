// E2M Lab site — the only script on the site.
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function play(v) {
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  }

  // 1. Looping clips are decorative. The clip on the first screen carries
  //    `autoplay`. Clips further down carry `data-loop` and `preload="none"`
  //    instead: nothing is downloaded until the visitor scrolls near one, and
  //    it pauses again once it is off screen. If the visitor prefers reduced
  //    motion, every clip stays paused on its poster frame and gets a play
  //    button.
  var lazy = document.querySelectorAll("video[data-loop]");
  if (reduce) {
    document.querySelectorAll("video[autoplay]").forEach(function (v) {
      v.removeAttribute("autoplay");
      v.pause();
      v.controls = true;
    });
    lazy.forEach(function (v) { v.controls = true; });
  } else if ("IntersectionObserver" in window) {
    var watcher = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) play(entry.target);
        else entry.target.pause();
      });
    }, { rootMargin: "300px 0px" }); // start a little before the clip scrolls in
    lazy.forEach(function (v) { watcher.observe(v); });
  } else {
    lazy.forEach(play);
  }

  // 2. Theme links on the research page: mark the link of the section that is
  //    passing under the top of the window (the CSS underlines it in amber).
  var subnav = document.querySelector(".subnav");
  if (subnav && "IntersectionObserver" in window) {
    var links = {};
    subnav.querySelectorAll('a[href^="#"]').forEach(function (a) {
      links[a.getAttribute("href").slice(1)] = a;
    });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var link = links[entry.target.id];
        if (entry.isIntersecting) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      });
    }, { rootMargin: "-18% 0px -80% 0px" }); // a thin band just below the links
    Object.keys(links).forEach(function (id) {
      var section = document.getElementById(id);
      if (section) spy.observe(section);
    });
  }

  // 3. Full-length clips: clicking a loop that has a `data-full` address opens
  //    the full video with controls in a dialog. A loop that shows its own
  //    controls (reduced motion, above) is left to them, so its play button
  //    plays the loop in place.
  var box = document.getElementById("lightbox");
  if (!box || typeof box.showModal !== "function") return;
  var player = box.querySelector("video");

  function open(src) {
    player.src = src;
    box.showModal();
    play(player);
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
