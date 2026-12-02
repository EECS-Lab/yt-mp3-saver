// YT MP3 Saver — background service worker
// 팝업은 닫히면 사라지므로, 다운로드는 여기서 Native Messaging 포트를 붙잡고 진행한다.
// (Chrome은 connectNative 포트가 열려 있는 동안 서비스 워커를 유지한다.)

const HOST_NAME = "com.ytmp3.saver";
const JOBS_KEY = "jobs";

// ---- 작업 상태 저장 (chrome.storage.session → 팝업이 onChanged로 구독) ----
async function getJobs() {
  const r = await chrome.storage.session.get(JOBS_KEY);
  return r[JOBS_KEY] || {};
}
async function updateJob(id, patch) {
  const jobs = await getJobs();
  jobs[id] = { ...(jobs[id] || {}), ...patch, updatedAt: Date.now() };
  // 오래된 완료 작업은 최근 10개만 남김
  const ids = Object.keys(jobs).sort((a, b) => jobs[b].updatedAt - jobs[a].updatedAt);
  for (const old of ids.slice(10)) {
    if (["done", "error", "skipped"].includes(jobs[old].status)) delete jobs[old];
  }
  await chrome.storage.session.set({ [JOBS_KEY]: jobs });
}

// ---- 한 번 요청 → 한 번 응답 (설정 조회, 채널 조회 등) ----
function requestOnce(message) {
  return new Promise((resolve) => {
    let port;
    try {
      port = chrome.runtime.connectNative(HOST_NAME);
    } catch (e) {
      resolve({ type: "error", message: String(e) });
      return;
    }
    let settled = false;
    port.onMessage.addListener((msg) => {
      if (msg.type === "progress") return;
      settled = true;
      resolve(msg);
      port.disconnect();
    });
    port.onDisconnect.addListener(() => {
      if (!settled) {
        const err = chrome.runtime.lastError?.message || "호스트 연결이 끊겼습니다.";
        resolve({ type: "error", message: hostErrorHint(err) });
      }
    });
    port.postMessage(message);
  });
}

function hostErrorHint(err) {
  if (/not found|Specified native messaging host/i.test(err)) {
    return "PC에 설치된 호스트를 찾지 못했어요. 설치 스크립트(install)를 먼저 실행한 뒤 Chrome을 재시작하세요.";
  }
  if (/forbidden/i.test(err)) {
    return "확장 ID가 호스트에 등록된 것과 달라요. 설치 스크립트를 다시 실행하세요.";
  }
  return err;
}

// ---- 다운로드: 진행률을 스트리밍으로 받음 ----
function startDownload(url, title) {
  const id = `job_${Date.now()}`;
  updateJob(id, { url, title: title || url, status: "running", percent: 0, message: "시작하는 중…" });

  let port;
  try {
    port = chrome.runtime.connectNative(HOST_NAME);
  } catch (e) {
    updateJob(id, { status: "error", message: String(e) });
    return id;
  }
  let finished = false;

  port.onMessage.addListener((msg) => {
    if (msg.type === "progress") {
      updateJob(id, { percent: msg.percent ?? null, message: msg.message || "" });
    } else if (msg.type === "done") {
      finished = true;
      updateJob(id, { status: "done", percent: 100, message: msg.file ? `저장됨: ${msg.file}` : "완료" });
      notify("MP3 저장 완료", msg.file || title || url);
      port.disconnect();
    } else if (msg.type === "skipped") {
      finished = true;
      updateJob(id, { status: "skipped", message: msg.message });
      notify("저장하지 않음", msg.message);
      port.disconnect();
    } else if (msg.type === "error") {
      finished = true;
      updateJob(id, { status: "error", message: msg.message });
      notify("저장 실패", msg.message);
      port.disconnect();
    }
  });
  port.onDisconnect.addListener(() => {
    if (!finished) {
      const err = chrome.runtime.lastError?.message || "호스트가 예기치 않게 종료됐어요.";
      updateJob(id, { status: "error", message: hostErrorHint(err) });
    }
  });

  port.postMessage({ cmd: "download", url });
  return id;
}

function notify(title, message) {
  chrome.notifications.create({
    type: "basic",
    iconUrl: "icons/icon128.png",
    title,
    message: String(message || "").slice(0, 250),
  });
}

// ---- 팝업과의 메시지 ----
chrome.runtime.onMessage.addListener((req, _sender, sendResponse) => {
  (async () => {
    switch (req.action) {
      case "download":
        sendResponse({ jobId: startDownload(req.url, req.title) });
        break;
      case "clearJobs": {
        const jobs = await getJobs();
        for (const k of Object.keys(jobs)) if (jobs[k].status !== "running") delete jobs[k];
        await chrome.storage.session.set({ [JOBS_KEY]: jobs });
        sendResponse({ ok: true });
        break;
      }
      default:
        // ping / get_config / get_channel / register_channel / remove_channel /
        // set_output_dir / open_folder / update_ytdlp → 호스트로 그대로 전달
        sendResponse(await requestOnce(req.hostMessage));
    }
  })();
  return true; // 비동기 응답
});
