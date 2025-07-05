const badKeywords = ['cdn77.org', 'ads-037hdmovie.mp4'];

function isBadSource(el) {
    const src = el.src || el.getAttribute('src') || '';
    return badKeywords.some(bad => src.includes(bad));
}

function removeBadVideos() {
    document.querySelectorAll('video, source').forEach(el => {
        if (isBadSource(el)) {
            const video = el.closest('video');
            const container = video?.closest('.jw-media.jw-reset') || video?.parentElement || el.parentElement;

            // Stop playback
            try { video?.pause?.(); } catch (e) { }
            try { el.pause?.(); } catch (e) { }

            // Remove container or element
            if (container) {
                container.remove();
                console.log("🚫 Removed container with bad video source");
            } else if (video) {
                video.remove();
                console.log("🚫 Removed video element with bad source");
            } else {
                el.remove();
                console.log("🚫 Removed source element directly");
            }
        }
    });
}

// Run as early as possible
removeBadVideos();

// Watch for anything added later
const observer = new MutationObserver(removeBadVideos);
observer.observe(document.documentElement, { childList: true, subtree: true });

// Recheck periodically in case JS adds it late
setInterval(removeBadVideos, 500);