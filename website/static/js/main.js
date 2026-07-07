const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

let defectInfo = {};
let stats = null;

document.addEventListener("DOMContentLoaded", init);

async function init() {
  setupNav();
  setupClassifier();
  setupGallery();
  setupLightbox();
  setupDetailPanel();

  await Promise.all([loadStats(), loadDefects()]);
}

function setupNav() {
  $$(".nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      $$(".nav-link").forEach((l) => l.classList.remove("active"));
      link.classList.add("active");
    });
  });

  const sections = $$("section[id]");
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const id = entry.target.id;
          $$(".nav-link").forEach((l) => {
            l.classList.toggle("active", l.getAttribute("href") === `#${id}`);
          });
        }
      });
    },
    { rootMargin: "-40% 0px -50% 0px" }
  );
  sections.forEach((s) => observer.observe(s));
}

async function loadStats() {
  try {
    const res = await fetch("/api/stats");
    stats = await res.json();
    renderStats(stats);
    updateModelBadge(stats.model_ready);
  } catch (e) {
    $("#statsGrid").innerHTML = `<p class="stat-label">Failed to load stats.</p>`;
  }
}

function renderStats(data) {
  const ds = data.dataset;
  $("#statsGrid").innerHTML = `
    <div class="stat-card">
      <div class="stat-value">${ds.total.toLocaleString()}</div>
      <div class="stat-label">Total Images</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">${data.defect_types}</div>
      <div class="stat-label">Defect Categories</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">${ds.splits.train?.total ?? 0}</div>
      <div class="stat-label">Training Samples</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">${(ds.splits.valid?.total ?? 0) + (ds.splits.test?.total ?? 0)}</div>
      <div class="stat-label">Eval Samples</div>
    </div>
  `;
}

function updateModelBadge(ready) {
  const badge = $("#modelBadge");
  if (ready) {
    badge.textContent = "● Model Ready";
    badge.className = "model-badge ready";
  } else {
    badge.textContent = "○ Model Pending";
    badge.className = "model-badge pending";
  }
}

async function loadDefects() {
  try {
    const res = await fetch("/api/defects");
    defectInfo = await res.json();
    renderDefectCards(defectInfo);
    populateGalleryCategories(Object.keys(defectInfo));
  } catch (e) {
    $("#defectGrid").innerHTML = `<p>Failed to load defect information.</p>`;
  }
}

function severityClass(severity) {
  const s = severity.toLowerCase().replace(/\s+/g, "-");
  if (s.includes("high")) return "severity-high";
  if (s.includes("low") && s.includes("medium")) return "severity-low-to-medium";
  if (s.includes("low")) return "severity-low";
  return "severity-medium";
}

function renderDefectCards(info) {
  $("#defectGrid").innerHTML = Object.values(info)
    .map(
      (d) => `
    <article class="defect-card" data-name="${d.name}">
      <div class="defect-card-header">
        <div class="defect-icon">${d.icon}</div>
        <div>
          <h3>${d.name}</h3>
          <span class="severity-badge ${severityClass(d.severity)}">${d.severity}</span>
        </div>
      </div>
      <p>${d.short_description}</p>
      <span class="btn btn-secondary btn-sm">View Details →</span>
    </article>
  `
    )
    .join("");

  $$(".defect-card").forEach((card) => {
    card.addEventListener("click", () => showDefectDetail(card.dataset.name));
  });
}

function showDefectDetail(name) {
  const d = defectInfo[name];
  if (!d) return;

  $("#defectDetailContent").innerHTML = `
    <div class="defect-card-header" style="margin-bottom:1rem">
      <div class="defect-icon">${d.icon}</div>
      <div>
        <h2 class="detail-title">${d.name}</h2>
        <span class="severity-badge ${severityClass(d.severity)}">${d.severity} Severity</span>
      </div>
    </div>
    <div class="detail-section">
      <h4>Appearance</h4>
      <p>${d.appearance}</p>
    </div>
    <div class="detail-section">
      <h4>Common Causes</h4>
      <ul>${d.causes.map((c) => `<li>${c}</li>`).join("")}</ul>
    </div>
    <div class="detail-section">
      <h4>Impact</h4>
      <p>${d.impact}</p>
    </div>
    <div class="detail-section">
      <h4>Detection Methods</h4>
      <p>${d.detection}</p>
    </div>
    <div class="detail-section">
      <h4>Prevention</h4>
      <ul>${d.prevention.map((p) => `<li>${p}</li>`).join("")}</ul>
    </div>
    <div class="detail-section">
      <h4>Industry Standards</h4>
      <p>${d.industry_standards}</p>
    </div>
  `;
  $("#defectDetail").classList.remove("hidden");
}

function setupDetailPanel() {
  $("#closeDetail").addEventListener("click", () => {
    $("#defectDetail").classList.add("hidden");
  });
}

function setupClassifier() {
  const zone = $("#uploadZone");
  const input = $("#fileInput");

  zone.addEventListener("click", () => input.click());
  zone.addEventListener("dragover", (e) => {
    e.preventDefault();
    zone.classList.add("dragover");
  });
  zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
  zone.addEventListener("drop", (e) => {
    e.preventDefault();
    zone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file) handleUpload(file);
  });

  input.addEventListener("change", () => {
    if (input.files[0]) handleUpload(input.files[0]);
  });

  $("#clearUpload").addEventListener("click", clearClassifier);
}

function clearClassifier() {
  $("#fileInput").value = "";
  $("#previewPanel").classList.add("hidden");
  $("#resultPanel").classList.add("hidden");
  $("#uploadZone").classList.remove("hidden");
}

async function handleUpload(file) {
  if (!file.type.startsWith("image/")) {
    alert("Please upload an image file.");
    return;
  }

  const reader = new FileReader();
  reader.onload = (e) => {
    $("#previewImage").src = e.target.result;
    $("#previewPanel").classList.remove("hidden");
    $("#uploadZone").classList.add("hidden");
  };
  reader.readAsDataURL(file);

  $("#resultPanel").classList.remove("hidden");
  $("#resultClass").textContent = "Analyzing…";
  $("#confidenceText").textContent = "";
  $("#resultDesc").textContent = "";
  $("#predictionList").innerHTML = "";
  $("#resultDetails").innerHTML = "";
  $("#confidenceBar").style.width = "0%";

  const form = new FormData();
  form.append("image", file);

  try {
    const res = await fetch("/api/predict", { method: "POST", body: form });
    const data = await res.json();

    if (!res.ok) {
      $("#resultClass").textContent = "Model Unavailable";
      $("#resultDesc").textContent =
        data.error || "Train the model first: python -m model.train";
      return;
    }

    renderResult(data);
  } catch (e) {
    $("#resultClass").textContent = "Error";
    $("#resultDesc").textContent = String(e);
  }
}

function renderResult(data) {
  const d = data.details || {};
  $("#resultClass").textContent = data.predicted_class;
  $("#resultSeverity").textContent = d.severity || "";
  $("#resultSeverity").className = `severity-badge ${severityClass(d.severity || "Medium")}`;
  $("#confidenceBar").style.width = `${data.confidence}%`;
  $("#confidenceText").textContent = `${data.confidence}% confidence`;
  $("#resultDesc").textContent = d.short_description || "";

  $("#predictionList").innerHTML = data.all_predictions
    .map(
      (p, i) => `
    <div class="prediction-row ${i === 0 ? "top" : ""}">
      <span>${p.class}</span>
      <span>${p.confidence}%</span>
    </div>
  `
    )
    .join("");

  if (d.causes) {
    $("#resultDetails").innerHTML = `
      <div class="detail-section">
        <h4>Appearance</h4>
        <p>${d.appearance || ""}</p>
      </div>
      <div class="detail-section">
        <h4>Impact</h4>
        <p>${d.impact || ""}</p>
      </div>
      <div class="detail-section">
        <h4>Prevention</h4>
        <ul>${(d.prevention || []).map((p) => `<li>${p}</li>`).join("")}</ul>
      </div>
    `;
  }
}

function setupGallery() {
  $("#galleryCategory").addEventListener("change", loadGallery);
  $("#gallerySplit").addEventListener("change", loadGallery);
}

function populateGalleryCategories(categories) {
  $("#galleryCategory").innerHTML = categories
    .map((c) => `<option value="${c}">${c}</option>`)
    .join("");
  loadGallery();
}

async function loadGallery() {
  const category = $("#galleryCategory").value;
  const split = $("#gallerySplit").value;
  const grid = $("#galleryGrid");
  grid.innerHTML = `<div class="stat-card skeleton" style="grid-column:1/-1;min-height:120px"></div>`;

  try {
    const res = await fetch(`/api/gallery/${category}?split=${split}&limit=24`);
    const data = await res.json();

    if (!data.images.length) {
      grid.innerHTML = `<p class="gallery-count">No images found.</p>`;
      return;
    }

    grid.innerHTML = data.images
      .map(
        (img) => `
      <div class="gallery-item" data-url="${img.url}" data-caption="${category} — ${img.filename}">
        <img src="${img.url}" alt="${img.filename}" loading="lazy">
      </div>
    `
      )
      .join("");

    $("#galleryCount").textContent = `Showing ${data.images.length} of ${data.total} images (${split} / ${category})`;

    $$(".gallery-item").forEach((item) => {
      item.addEventListener("click", () => {
        openLightbox(item.dataset.url, item.dataset.caption);
      });
    });
  } catch (e) {
    grid.innerHTML = `<p>Failed to load gallery.</p>`;
  }
}

function setupLightbox() {
  $("#lightboxClose").addEventListener("click", closeLightbox);
  $("#lightbox").addEventListener("click", (e) => {
    if (e.target === $("#lightbox")) closeLightbox();
  });
}

function openLightbox(url, caption) {
  $("#lightboxImage").src = url;
  $("#lightboxCaption").textContent = caption;
  $("#lightbox").classList.remove("hidden");
}

function closeLightbox() {
  $("#lightbox").classList.add("hidden");
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    closeLightbox();
    $("#defectDetail").classList.add("hidden");
  }
});
