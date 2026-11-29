let manifestPromise = null;
let currentAudio = null;

function loadManifest() {
  if (!manifestPromise) {
    manifestPromise = fetch('./audio/manifest.json')
      .then((res) => (res.ok ? res.json() : {}))
      .catch(() => ({}));
  }
  return manifestPromise;
}

export function stopAudio() {
  if (currentAudio) {
    currentAudio.pause();
    currentAudio = null;
  }
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
}

export async function playKorean(text, rate = 1.0) {
  const clean = String(text || '').trim();
  if (!clean) return;
  stopAudio();

  const manifest = await loadManifest();
  const filename = manifest[clean];

  if (filename) {
    try {
      const audio = new Audio(`./audio/${filename}`);
      audio.playbackRate = rate;
      currentAudio = audio;
      await audio.play();
      return;
    } catch {
      // Fallback to browser TTS if audio element fails
    }
  }

  if ('speechSynthesis' in window) {
    const utter = new SpeechSynthesisUtterance(clean);
    utter.lang = 'ko-KR';
    utter.rate = rate;
    window.speechSynthesis.speak(utter);
  }
}
