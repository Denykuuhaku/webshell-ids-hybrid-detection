const API_BASE = "http://localhost:3000/api";

// ══════════════════════════════════════════
//  HALAMAN DETEKSI MANUAL
// ══════════════════════════════════════════
function initDeteksiManual() {
  const uploadArea  = document.getElementById("uploadArea");
  const fileInput   = document.getElementById("fileInput");
  const filenameTxt = document.getElementById("filenameTxt");
  const scanBtn     = document.getElementById("scanBtn");
  const spinner     = document.getElementById("spinner");
  const resultBox   = document.getElementById("resultBox");

  if (!uploadArea) return;

  uploadArea.addEventListener("click", () => fileInput.click());

  fileInput.addEventListener("change", () => {
    if (fileInput.files[0]) {
      filenameTxt.textContent = "File dipilih: " + fileInput.files[0].name;
      scanBtn.disabled = false;
    }
  });

  uploadArea.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadArea.classList.add("dragover");
  });
  uploadArea.addEventListener("dragleave", () => {
    uploadArea.classList.remove("dragover");
  });
  uploadArea.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadArea.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file) {
      fileInput.files = e.dataTransfer.files;
      filenameTxt.textContent = "File dipilih: " + file.name;
      scanBtn.disabled = false;
    }
  });

  scanBtn.addEventListener("click", async () => {
    const file = fileInput.files[0];
    if (!file) return;

    if (!file.name.endsWith(".php")) {
      alert("Hanya file .php yang diizinkan.");
      return;
    }

    scanBtn.disabled        = true;
    spinner.style.display   = "block";
    resultBox.style.display = "none";

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res  = await fetch(`${API_BASE}/detect`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (data.success) {
        renderResult(data.result);
      } else {
        alert("Error: " + data.error);
      }
    } catch (err) {
      alert("Gagal menghubungi server. Pastikan server berjalan di port 3000.");
    } finally {
      scanBtn.disabled      = false;
      spinner.style.display = "none";
    }
  });
}

function renderResult(r) {
  const box        = document.getElementById("resultBox");
  const isWebshell = r.hybrid.detected;

  box.className = "result-box " + (isWebshell ? "webshell" : "aman");
  box.innerHTML = `
    <div class="verdict">
      ${isWebshell ? "⚠️ WEBSHELL TERDETEKSI" : "✅ FILE AMAN"}
    </div>
    <div class="detail-row">
      <span class="key">Nama File</span>
      <span class="value">${r.filename}</span>
    </div>
    <div class="detail-row">
      <span class="key">Sumber Deteksi</span>
      <span class="value">
        <span class="badge ${isWebshell ? "badge-danger" : "badge-success"}">
          ${r.hybrid.source}
        </span>
      </span>
    </div>
    <div class="detail-row">
      <span class="key">Signature Scanner</span>
      <span class="value">
        <span class="badge ${r.signature.detected ? "badge-danger" : "badge-success"}">
          ${r.signature.label}
        </span>
      </span>
    </div>
    <div class="detail-row">
      <span class="key">ML Classifier</span>
      <span class="value">
        <span class="badge ${r.ml.detected ? "badge-danger" : "badge-success"}">
          ${r.ml.label}
        </span>
        &nbsp;(${(r.ml.probability.webshell * 100).toFixed(1)}% webshell)
      </span>
    </div>
    <div class="detail-row">
      <span class="key">Dangerous Function Count</span>
      <span class="value">${r.features.dangerousFunctionCount}</span>
    </div>
    <div class="detail-row">
      <span class="key">File Length</span>
      <span class="value">${r.features.fileLength.toLocaleString()} karakter</span>
    </div>
    <div class="detail-row">
      <span class="key">Shannon Entropy</span>
      <span class="value">${r.features.entropy}</span>
    </div>
    ${r.signature.matches.length > 0 ? `
    <div style="margin-top:1rem">
      <strong>Pola Berbahaya Ditemukan:</strong>
      <div class="matches-list">
        ${r.signature.matches.map(m => `
          <div class="match-item">
            <strong>${m.function}()</strong> — ${m.description}
            &nbsp;<span style="color:#999">(${m.occurrences}x)</span>
          </div>
        `).join("")}
      </div>
    </div>` : ""}
  `;
  box.style.display = "block";
  box.scrollIntoView({ behavior: "smooth" });
}

// ══════════════════════════════════════════
//  HALAMAN LOG DETEKSI
// ══════════════════════════════════════════
async function initLogDeteksi() {
  const tbody = document.getElementById("logTableBody");
  const badge = document.getElementById("totalBadge");
  if (!tbody) return;

  try {
    const res  = await fetch(`${API_BASE}/logs`);
    const data = await res.json();

    if (!data.success || data.logs.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6"
        style="text-align:center;color:#999;padding:2rem">
        Belum ada riwayat deteksi.</td></tr>`;
      return;
    }

    if (badge) badge.textContent = data.logs.length + " entri";

    tbody.innerHTML = data.logs.map((log, i) => `
      <tr>
        <td>${i + 1}</td>
        <td style="word-break:break-all">${log.filename}</td>
        <td>${new Date(log.timestamp).toLocaleString("id-ID")}</td>
        <td>
          <span class="badge ${log.hybrid.detected
            ? "badge-danger" : "badge-success"}">
            ${log.hybrid.label}
          </span>
        </td>
        <td>
          <span class="badge badge-info">${log.hybrid.source}</span>
        </td>
        <td>
          Sig:&nbsp;<span class="badge ${log.signature.detected
            ? "badge-danger" : "badge-success"}">
            ${log.signature.label}</span>
          &nbsp;
          ML:&nbsp;<span class="badge ${log.ml.detected
            ? "badge-danger" : "badge-success"}">
            ${log.ml.label}</span>
        </td>
      </tr>
    `).join("");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="6" style="color:red;padding:1rem">
      Gagal memuat log. Pastikan server berjalan.</td></tr>`;
  }
}

// ══════════════════════════════════════════
//  HALAMAN DASHBOARD
// ══════════════════════════════════════════
async function initDashboard() {
  const totalEl    = document.getElementById("statTotal");
  const webshellEl = document.getElementById("statWebshell");
  const amanEl     = document.getElementById("statAman");
  const recentEl   = document.getElementById("recentList");
  if (!totalEl) return;

  try {
    const res  = await fetch(`${API_BASE}/logs`);
    const data = await res.json();
    const logs = data.logs || [];

    const webshellCount = logs.filter(l => l.hybrid.detected).length;
    const amanCount     = logs.length - webshellCount;

    totalEl.textContent    = logs.length;
    webshellEl.textContent = webshellCount;
    amanEl.textContent     = amanCount;

    if (recentEl) {
      recentEl.innerHTML = logs.length === 0
        ? "<p style='color:#999;font-size:0.9rem'>Belum ada scan.</p>"
        : logs.slice(0, 5).map(log => `
            <div class="detail-row">
              <span class="key">${log.filename}</span>
              <span class="value">
                <span class="badge ${log.hybrid.detected
                  ? "badge-danger" : "badge-success"}">
                  ${log.hybrid.label}
                </span>
              </span>
            </div>
          `).join("");
    }
  } catch (err) {
    if (totalEl) totalEl.textContent = "?";
    console.error("Gagal load dashboard:", err);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initDashboard();
  initDeteksiManual();
  initLogDeteksi();
});
