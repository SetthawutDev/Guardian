fetch(chrome.runtime.getURL("flagged_domains.json"))
    .then(response => response.json())
    .then(badDomains => {
        document.querySelectorAll("a[href]").forEach(a => {
            if (badDomains.some(domain => a.href.includes(domain))) {
                a.remove(); // or a.replaceWith(document.createTextNode(a.textContent))
            }
        });
    })
    .catch(error => console.error("Failed to load bad-urls.json:", error));