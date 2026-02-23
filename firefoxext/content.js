browser.runtime.onMessage.addListener((message) => {

  if (message.action === "collectMods") {

    const links = Array.from(
      document.querySelectorAll("a[href*='mod.php?']")
    ).map(a => a.href);

    const unique = [...new Set(links)];

    return Promise.resolve({ urls: unique });
  }

});