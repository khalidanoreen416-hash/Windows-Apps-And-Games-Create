chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({ autoCatch: true });
  chrome.contextMenus.create({
    id: "downloadWithFastDownloader",
    title: "Download with FastDownloader Pro",
    contexts: ["link", "video", "audio", "image"]
  });
});

function sendToApp(url, downloadId = null) {
  const endpoint = "http://localhost:45678/add?url=" + encodeURIComponent(url);
  fetch(endpoint)
    .then(res => {
      if (res.ok && downloadId !== null) {
        chrome.downloads.cancel(downloadId);
        chrome.downloads.erase({ id: downloadId });
      }
    })
    .catch(() => {
      console.log("FastDownloader Pro PC app is not running.");
    });
}

chrome.contextMenus.onClicked.addListener((info) => {
  const targetUrl = info.linkUrl || info.srcUrl;
  if (targetUrl) {
    sendToApp(targetUrl);
  }
});

chrome.downloads.onCreated.addListener((item) => {
  chrome.storage.local.get("autoCatch", (data) => {
    if (data.autoCatch !== false && item.url && item.url.startsWith("http")) {
      sendToApp(item.url, item.id);
    }
  });
});
