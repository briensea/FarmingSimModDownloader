document.addEventListener("DOMContentLoaded", () => {

  let collectedUrls = [];

  const collectBtn = document.getElementById("collectBtn");
  const sendBtn = document.getElementById("sendBtn");
  const urlList = document.getElementById("urlList");
  const status = document.getElementById("status");

  function setStatus(text, type = "") {
    status.textContent = text;
    status.className = type;
  }

  collectBtn.addEventListener("click", async () => {
    urlList.innerHTML = "";
    sendBtn.style.display = "none";
    setStatus("");

    const tabs = await browser.tabs.query({
      url: "https://www.farming-simulator.com/*"
    });

    const modTabs = tabs.filter(tab =>
      tab.url.includes("farming-simulator.com") && tab.url.includes("mod.php") && !tab.url.includes("mods.php")
    );

    collectedUrls = modTabs.map(tab => tab.url);

    if (collectedUrls.length === 0) {
      setStatus("No mod tabs found.", "error");
      return;
    }

    modTabs.forEach(tab => {
      const div = document.createElement("div");
      div.className = "url-item";
      div.textContent = tab.title || tab.url;
      div.title = tab.url;
      urlList.appendChild(div);
    });

    setStatus(`${collectedUrls.length} mod(s) found - review and send.`, "success");
    sendBtn.style.display = "block";
  });

  sendBtn.addEventListener("click", async () => {
    setStatus("Sending...", "");
    sendBtn.disabled = true;

    try {
      const resp = await fetch("http://localhost:8765", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ urls: collectedUrls })
      });

      if (!resp.ok) throw new Error(`Server returned ${resp.status}`);

      setStatus(`Sent ${collectedUrls.length} mod(s) to server.`, "success");
      sendBtn.style.display = "none";

    } catch (err) {
      setStatus("Failed: " + err.message, "error");
      sendBtn.disabled = false;
    }
  });

});