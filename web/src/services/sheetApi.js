import { API_URL } from '../config/api';

const SESSION_KEY = 'kr_sc1_session';

export function getSavedSession() {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function saveSession(session) {
  localStorage.setItem(SESSION_KEY, JSON.stringify(session));
}

export function clearSession() {
  localStorage.removeItem(SESSION_KEY);
}

async function postAction(payload) {
  if (!API_URL) {
    throw new Error('Chưa cấu hình đường dẫn Google Apps Script (API_URL).');
  }
  const res = await fetch(API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain;charset=utf-8' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.ok && !data.fallback) {
    throw new Error(data.error || 'Có lỗi xảy ra khi kết nối máy chủ.');
  }
  return data;
}

export async function loginStudent({ username, password }) {
  return postAction({ action: 'login', username, password });
}

export async function registerStudent({ username, fullName, password, classCode }) {
  return postAction({ action: 'register', username, fullName, password, classCode });
}

export async function syncProgressToSheet({ username, password, progress }) {
  if (!API_URL) return;
  return postAction({ action: 'saveProgress', username, password, progress });
}

export async function submitQuizToSheet({
  username,
  password,
  lessonTitle,
  score,
  total,
  wrongDetails,
}) {
  return postAction({
    action: 'submitQuiz',
    username,
    password,
    lessonTitle,
    score,
    total,
    wrongDetails,
  });
}

export async function sendAiChat({ message, history, topic, curriculumContext }) {
  return postAction({ action: 'aiChat', message, history, topic, curriculumContext });
}

export async function generateSentenceDrill({ grammars, vocabList, allowExtraVocab, recentVietnamese }) {
  return postAction({
    action: 'generateSentenceDrill',
    grammars,
    vocabList,
    allowExtraVocab,
    recentVietnamese,
  });
}

export async function createLiveRoom() {
  return postAction({ action: 'createLiveRoom' });
}

export async function nextLiveRound(roomCode) {
  return postAction({ action: 'nextLiveRound', roomCode });
}

export async function submitLiveAnswer({
  roomCode,
  studentId,
  studentName,
  mode,
  imageData,
  textData,
}) {
  return postAction({
    action: 'submitLiveAnswer',
    roomCode,
    studentId,
    studentName,
    mode,
    imageData,
    textData,
  });
}

export async function getLiveRoomState({ roomCode, includeSubmissions = false }) {
  return postAction({ action: 'getLiveRoomState', roomCode, includeSubmissions });
}
