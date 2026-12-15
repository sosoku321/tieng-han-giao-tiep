export function parseHash(hashStr = window.location.hash) {
  const clean = String(hashStr || '').replace(/^#\/?/, '');
  const [pathPart, queryPart] = clean.split('?');
  const segments = (pathPart || '').split('/').filter(Boolean);
  const params = new URLSearchParams(queryPart || '');

  const nav = ['lessons', 'practice', 'translate', 'vocab-check', 'chat', 'notebook'].includes(segments[0])
    ? segments[0]
    : 'lessons';

  const lessonId =
    nav === 'lessons' ? segments[1] || null : params.get('lesson') || null;
  const tab = params.get('tab') || null;
  const room = params.get('room') || null;

  return { nav, lessonId, tab, room };
}

export function buildHash({ nav = 'lessons', lessonId = null, tab = null, room = null }) {
  let path = `#/${nav}`;
  const params = new URLSearchParams();

  if (nav === 'lessons' && lessonId) {
    path += `/${lessonId}`;
  } else if (nav === 'practice' && lessonId) {
    params.set('lesson', lessonId);
  }

  if (tab) {
    params.set('tab', tab);
  }

  if (room) {
    params.set('room', room);
  }

  const qs = params.toString();
  return qs ? `${path}?${qs}` : path;
}

export function isPlainLeftClick(e) {
  return !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey && e.button === 0;
}
