// The World in One Day — front end.
// Day 1 (12 Dec 2026): archive poster live, download/share/copy, date picker
// that opens archived editions. Live generation lands in the v1 pipeline
// (target 15 Dec); generation runs once per date and is cached in posters/.
"use strict";

// Archive index: one entry per generated edition. The pipeline appends here.
const ARCHIVE = {
  "2026-12-05": "Saturday 5 December 2026 (UTC)",
};

const img = document.getElementById("poster-img");
const caption = document.getElementById("poster-caption");
const downloadBtn = document.getElementById("download-btn");
const dateStatus = document.getElementById("date-status");

function showPoster(date) {
  const src = "posters/" + date + ".png";
  img.src = src;
  img.alt = "The World in One Day poster for " + ARCHIVE[date] +
    ": dated world-news stories in coloured sections with a world map and a DATE CHECK strip.";
  caption.textContent = "Edition of " + ARCHIVE[date] + " · every story dated that day";
  downloadBtn.href = src;
  dateStatus.textContent = "";
  document.getElementById("poster").scrollIntoView({ behavior: "smooth" });
}

document.getElementById("date-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const date = document.getElementById("date-input").value;
  if (!date) {
    dateStatus.textContent = "Pick a date first.";
    return;
  }
  if (ARCHIVE[date]) {
    showPoster(date);
  } else {
    dateStatus.textContent =
      "No edition for " + date + " yet — live generation opens during Shipmas week (v1 target 15 Dec). " +
      "The 5 Dec archive edition above shows the format.";
  }
});

const shareBtn = document.getElementById("share-btn");
shareBtn.href = "https://twitter.com/intent/tweet?text=" +
  encodeURIComponent("One day of world news, one picture. The World in One Day: 40 verified stories, a map, and a date check you can see.") +
  "&url=" + encodeURIComponent(window.location.href);

document.getElementById("copy-btn").addEventListener("click", async () => {
  const status = document.getElementById("copy-status");
  try {
    await navigator.clipboard.writeText(window.location.href);
    status.textContent = "Link copied.";
  } catch {
    status.textContent = "Copy failed — the link is in your address bar.";
  }
});
