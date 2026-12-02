// YT MP3 Saver — popup
const $ = (id) => document.getElementById(id);
const host = (hostMessage) => chrome.runtime.sendMessage({ action: "host", hostMessage });

let current = { url: null, title: null, channelId: null, channelName: null };
let config = { output_dir: "", allowed_channels: [] };

// 영상 URL만 추려서 정규화 (재생목록 파라미터 등 제거)
function normalizeVideoUrl(raw) {
  try {
    const u = new URL(raw);
    const host = u.hostname.replace(/^m\./, "www.");
    if (!/(^|\.)youtube\.com$/.test(host) && host !== "youtu.be") return null;
    if (host === "youtu.be") return `https://www.youtube.com/watch?v=${u.pathname.slice(1)}`;
    if (u.pathname === "/watch" && u.searchParams.get("v")) {
      const base = host === "music.youtube.com" ? "https://music.youtube.com" : "https://www.youtube.com";
      return `${base}/watch?v=${u.searchParams.get("v")}`;
    }
    const m = u.pathname.match(/^\/shorts\/([\w-]{6,})/);
    if (m) return `https://www.youtube.com/shorts/${m[1]}`;
  } catch {}
  return null;
}

function setBadge(ok, text) {
  const b = $("hostBadge");
  b.textContent = text;
  b.className = "badge " + (ok ? "ok" : "bad");
}

function showNotice(text) {
  const n = $("notice");
  n.textContent = text;
  n.classList.toggle("hidden", !text);
}

function renderChannels() {
  const ul = $("channels");
  ul.innerHTML = "";
  if (!config.allowed_channels.length) {
    ul.innerHTML = '<li class="muted">등록된 채널 없음 — 내 영상 페이지에서 등록하세요.</li>';
    return;
  }
  for (const ch of config.allowed_channels) {
    const li = document.createElement("li");
    const span = document.createElement("span");
    span.textContent = ch.name || ch.id;
    span.title = ch.id;
    const btn = document.createElement("button");
    btn.className = "link";
    btn.textContent = "삭제";
    btn.onclick = async () => {
      const r = await host({ cmd: "remove_channel", channel_id: ch.id });
      if (r.type === "config") { config = r.config; renderChannels(); evaluateCurrent(); }
    };
    li.append(span, btn);
    ul.append(li);
  }
}

function evaluateCurrent() {
  const btnD = $("btnDownload"), btnR = $("btnRegister");
  btnD.disabled = true;
  btnR.classList.add("hidden");
  if (!current.url || !current.channelId) return;

  const mine = config.allowed_channels.some((c) => c.id === current.channelId);
  if (mine) {
    btnD.disabled = false;
    showNotice("");
  } else if (!config.allowed_channels.length) {
    btnR.classList.remove("hidden");
    showNotice("저작권 보호를 위해 '내 채널'로 등록한 채널의 영상만 저장할 수 있어요. 이 영상이 본인 채널이라면 등록해 주세요.");
  } else {
    btnR.textContent = "이 채널도 '내 채널'로 추가 등록";
    btnR.classList.remove("hidden");
    showNotice("아직 내 채널로 등록되지 않은 채널이에요. 본인이 소유한 다른 채널이라면 추가로 등록할 수 있어요.");
  }
}

function renderJobs(jobs) {
  const ul = $("jobs");
  const list = Object.values(jobs || {}).sort((a, b) => b.updatedAt - a.updatedAt);
  ul.innerHTML = "";
  if (!list.length) { ul.innerHTML = '<li class="muted small">아직 없음</li>'; return; }
  for (const j of list) {
    const li = document.createElement("li");
    li.className = "st-" + j.status;
    const t = document.createElement("div");
    t.className = "job-title";
    t.textContent = ({ running: "⏳ ", done: "✅ ", error: "⚠️ ", skipped: "⛔ " }[j.status] || "") + (j.title || j.url);
    const bar = document.createElement("div");
    bar.className = "bar";
    const fill = document.createElement("i");
    fill.style.width = (j.status === "done" ? 100 : (j.percent || 0)) + "%";
    bar.append(fill);
    const m = document.createElement("div");
    m.className = "job-msg";
    m.textContent = j.message || "";
    li.append(t);
    if (j.status === "running" || j.status === "done") li.append(bar);
    li.append(m);
    ul.append(li);
  }
}

async function init() {
  // 진행 상황 구독
  const s = await chrome.storage.session.get("jobs");
  renderJobs(s.jobs);
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "session" && changes.jobs) renderJobs(changes.jobs.newValue);
  });

  // 호스트 연결 확인 + 설정 불러오기
  const r = await host({ cmd: "get_config" });
  if (r.type !== "config") {
    setBadge(false, "호스트 없음");
    showNotice(r.message || "PC 호스트에 연결하지 못했어요.");
    return;
  }
  config = r.config;
  setBadge(true, "연결됨");
  $("outDir").value = config.output_dir;
  renderChannels();

  // 현재 탭
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const url = tab && normalizeVideoUrl(tab.url || "");
  if (!url) return;
  current.url = url;
  current.title = (tab.title || "").replace(/ - YouTube( Music)?$/, "");
  $("videoTitle").textContent = current.title || url;
  $("videoChannel").textContent = "채널 확인 중…";

  const ch = await host({ cmd: "get_channel", url });
  if (ch.type === "channel") {
    current.channelId = ch.channel_id;
    current.channelName = ch.channel;
    if (ch.title) { current.title = ch.title; $("videoTitle").textContent = ch.title; }
    $("videoChannel").textContent = "채널: " + (ch.channel || ch.channel_id);
    evaluateCurrent();
  } else {
    $("videoChannel").textContent = "";
    showNotice(ch.message || "채널 정보를 가져오지 못했어요.");
  }
}

$("btnDownload").onclick = async () => {
  $("btnDownload").disabled = true;
  await chrome.runtime.sendMessage({ action: "download", url: current.url, title: current.title });
  setTimeout(() => evaluateCurrent(), 800);
};

$("btnRegister").onclick = async () => {
  const ok = confirm(
    `'${current.channelName}' 채널을 내 채널로 등록할까요?\n\n` +
    "본인이 소유한 채널(또는 저작권자에게 허락받은 채널)만 등록하세요."
  );
  if (!ok) return;
  const r = await host({ cmd: "register_channel", channel_id: current.channelId, name: current.channelName });
  if (r.type === "config") { config = r.config; renderChannels(); evaluateCurrent(); }
  else showNotice(r.message);
};

$("btnSaveDir").onclick = async () => {
  const r = await host({ cmd: "set_output_dir", path: $("outDir").value.trim() });
  if (r.type === "config") { config = r.config; $("outDir").value = config.output_dir; $("settingsMsg").textContent = "저장 폴더를 바꿨어요."; }
  else $("settingsMsg").textContent = r.message;
};

$("btnOpenFolder").onclick = async () => {
  const r = await host({ cmd: "open_folder" });
  if (r.type === "error") $("settingsMsg").textContent = r.message;
};

$("btnUpdate").onclick = async () => {
  $("btnUpdate").disabled = true;
  $("settingsMsg").textContent = "yt-dlp 업데이트 중… (최대 1분)";
  const r = await host({ cmd: "update_ytdlp" });
  $("settingsMsg").textContent = r.message || "";
  $("btnUpdate").disabled = false;
};

$("btnClear").onclick = () => chrome.runtime.sendMessage({ action: "clearJobs" });

init();
