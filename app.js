// The World in One Day — front end.
// Day 2 (13 Dec 2026): date -> poster as a service over the archive.
// The edition manifest (posters.json) is the pipeline's output index: one
// entry per generated, audited edition, cached forever. Picking a date with
// an edition opens it instantly (deep-linkable as ?date=YYYY-MM-DD); picking
// a date without one says so honestly — we never invent a poster.
// v1 (15 Dec 2026): a new edition is generated each morning for the UTC
// day that just ended; the latest edition shows automatically on load.
"use strict";

// Embedded fallback so the page still works if posters.json cannot load.
let EDITIONS = [
  { date: "2026-12-17", label: "Thursday 17 December 2026 (UTC)", stories: 40, file: "posters/2026-12-17.png" },
  { date: "2026-12-16", label: "Wednesday 16 December 2026 (UTC)", stories: 40, file: "posters/2026-12-16.png" },
  { date: "2026-12-15", label: "Tuesday 15 December 2026 (UTC)", stories: 41, file: "posters/2026-12-15.png" },
  { date: "2026-12-14", label: "Monday 14 December 2026 (UTC)", stories: 40, file: "posters/2026-12-14.png" },
  { date: "2026-12-05", label: "Saturday 5 December 2026 (UTC)", stories: 40, file: "posters/2026-12-05.png" },
  { date: "2026-12-04", label: "Friday 4 December 2026 (UTC)", stories: 40, file: "posters/2026-12-04.png" },
];

const img = document.getElementById("poster-img");
const heading = document.getElementById("poster-heading");
const caption = document.getElementById("poster-caption");
const downloadBtn = document.getElementById("download-btn");
const shareBtn = document.getElementById("share-btn");
const dateInput = document.getElementById("date-input");
const dateStatus = document.getElementById("date-status");
const archiveList = document.getElementById("archive-list");
const galleryList = document.getElementById("gallery-list");

let currentDate = null;

function editionFor(date) {
  return EDITIONS.find((e) => e.date === date) || null;
}

function pageUrlFor(date) {
  const url = new URL(window.location.href);
  url.searchParams.set("date", date);
  url.hash = "";
  return url.toString();
}

function scrollToPoster() {
  const behavior = window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
  document.getElementById("poster").scrollIntoView({ behavior });
}

function showPoster(date, options) {
  const edition = editionFor(date);
  if (!edition) return false;
  currentDate = date;
  img.src = edition.file;
  img.alt = "The World in One Day poster for " + edition.label +
    ": " + edition.stories + " dated world-news stories with region and source tags and a DATE CHECK strip.";
  heading.textContent = "Edition — " + edition.label;
  caption.textContent = "Edition of " + edition.label + " · " + edition.stories +
    " stories · every story dated that day";
  downloadBtn.href = edition.file;
  downloadBtn.setAttribute("download", "world-in-one-day-" + date + ".png");
  shareBtn.href = "https://twitter.com/intent/tweet?text=" +
    encodeURIComponent("One day of world news, one picture — " + edition.label +
      ". The World in One Day: " + edition.stories +
      " stories, a source on every story, and a date check you can see.") +
    "&url=" + encodeURIComponent(pageUrlFor(date));
  dateInput.value = date;
  dateStatus.textContent = "";
  document.title = "The World in One Day — " + edition.label;
  if (!options || options.push !== false) {
    window.history.replaceState(null, "", pageUrlFor(date));
  }
  renderArchive();
  return true;
}

function renderArchive() {
  archiveList.innerHTML = "";
  galleryList.innerHTML = "";
  const sorted = [...EDITIONS].sort((a, b) => b.date.localeCompare(a.date));
  for (const edition of sorted) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip" + (edition.date === currentDate ? " chip-active" : "");
    btn.setAttribute("aria-pressed", edition.date === currentDate ? "true" : "false");
    btn.textContent = edition.label.replace(" (UTC)", "") + " · " + edition.stories + " stories";
    btn.addEventListener("click", () => {
      showPoster(edition.date);
      scrollToPoster();
    });
    archiveList.appendChild(btn);

    const card = document.createElement("button");
    card.type = "button";
    card.className = "edition-card" + (edition.date === currentDate ? " edition-card-active" : "");
    card.setAttribute("aria-pressed", edition.date === currentDate ? "true" : "false");
    card.setAttribute("aria-label", edition.label.replace(" (UTC)", "") + ", " + edition.stories + " stories");

    const thumbnail = document.createElement("img");
    thumbnail.src = edition.file;
    thumbnail.alt = "";
    thumbnail.loading = "lazy";
    thumbnail.width = 1024;
    thumbnail.height = 1024;

    const details = document.createElement("span");
    details.className = "edition-card-details";
    const date = document.createElement("span");
    date.className = "edition-card-date";
    date.textContent = edition.label.replace(" (UTC)", "");
    const count = document.createElement("span");
    count.className = "edition-card-count";
    count.textContent = edition.stories + " stories";
    details.append(date, count);
    card.append(thumbnail, details);
    card.addEventListener("click", () => {
      showPoster(edition.date);
      scrollToPoster();
    });
    galleryList.appendChild(card);
  }
}

function honestStatus(date) {
  const todayUtc = new Date().toISOString().slice(0, 10);
  const available = [...EDITIONS].sort((a, b) => b.date.localeCompare(a.date))
    .map((e) => e.date).join(", ");
  if (date > todayUtc) {
    return "No edition for " + date + " yet — that day hasn't happened (UTC). " +
      "Editions available now: " + available + ".";
  }
  if (date === todayUtc) {
    return "Today's edition (" + date + " UTC) is not published yet — a day is only " +
      "posterised once it can be date-checked in full. Editions available now: " + available + ".";
  }
  return "No edition for " + date + " — it hasn't been generated, and we don't invent posters. " +
    "A new edition is generated each morning for the UTC day that just ended. " +
    "Editions available now: " + available + ".";
}

document.getElementById("date-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const date = dateInput.value;
  if (!date) {
    dateStatus.textContent = "Pick a date first.";
    return;
  }
  if (!showPoster(date)) {
    dateStatus.textContent = honestStatus(date);
    return;
  }
  scrollToPoster();
});

document.getElementById("copy-btn").addEventListener("click", async () => {
  const status = document.getElementById("copy-status");
  try {
    await navigator.clipboard.writeText(pageUrlFor(currentDate || EDITIONS[0].date));
    status.textContent = "Link copied — it opens this edition.";
  } catch {
    status.textContent = "Copy failed — the link is in your address bar.";
  }
});

async function init() {
  try {
    const res = await fetch("posters.json", { cache: "no-cache" });
    if (res.ok) {
      const data = await res.json();
      const editions = (data.editions || []).filter((e) => e.status === "available" && e.date && e.file);
      if (editions.length) EDITIONS = editions;
    }
  } catch {
    // Embedded fallback above stays in charge.
  }
  const requested = new URLSearchParams(window.location.search).get("date");
  const latest = [...EDITIONS].sort((a, b) => b.date.localeCompare(a.date))[0];
  if (requested && editionFor(requested)) {
    showPoster(requested, { push: false });
  } else {
    showPoster(latest.date, { push: false });
    if (requested) dateStatus.textContent = honestStatus(requested);
  }
}

init();
