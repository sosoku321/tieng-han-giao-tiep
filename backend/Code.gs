/**
 * GOOGLE APPS SCRIPT BACKEND - TIẾNG HÀN GIAO TIẾP SƠ CẤP 1
 * Dán toàn bộ file này vào Extensions -> Apps Script của Google Sheet.
 */

// ================= CẤU HÌNH CỦA GIÁO VIÊN =================
// 1. Danh sách Mã lớp hợp lệ để học viên dùng khi ĐĂNG KÝ (có thể thêm nhiều mã lớp)
const VALID_CLASS_CODES = ['SOCAP1', 'SOCAP1_K2', '0512GTSC1'];

// 2. (Tùy chọn) Dán Gemini API Key miễn phí từ https://aistudio.google.com/
//    Nếu để trống '', website vẫn dùng được Chế độ Kịch bản chuẩn giáo trình.
const GEMINI_API_KEY = '';
const GEMINI_MODEL = 'gemini-2.5-flash';
// =========================================================

const SHEET_STUDENTS = 'HocVien';
const SHEET_SUBMISSIONS = 'LichSuNopBai';

function ensureSheets_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  let studentSheet = ss.getSheetByName(SHEET_STUDENTS);
  if (!studentSheet) {
    studentSheet = ss.insertSheet(SHEET_STUDENTS);
    studentSheet.appendRow([
      'TenDangNhap',
      'HoTen',
      'MatKhau',
      'MaLop',
      'TrangThai',
      'NgayTao',
      'TienDoJSON',
    ]);
    studentSheet.setFrozenRows(1);
  }

  let subSheet = ss.getSheetByName(SHEET_SUBMISSIONS);
  if (!subSheet) {
    subSheet = ss.insertSheet(SHEET_SUBMISSIONS);
    subSheet.appendRow([
      'ThoiGian',
      'TenDangNhap',
      'HoTen',
      'MaLop',
      'BaiHoc',
      'DiemSo',
      'TongCau',
      'ChiTietCauSai',
    ]);
    subSheet.setFrozenRows(1);
  }

  return { studentSheet, subSheet };
}

function jsonResponse_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(
    ContentService.MimeType.JSON
  );
}

function doGet() {
  return jsonResponse_({
    ok: true,
    service: 'Giao tiep So cap 1 API',
    aiEnabled: Boolean(GEMINI_API_KEY),
  });
}

function doPost(e) {
  try {
    const body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    const action = body.action;

    if (action === 'register') return handleRegister_(body);
    if (action === 'login') return handleLogin_(body);
    if (action === 'saveProgress') return handleSaveProgress_(body);
    if (action === 'submitQuiz') return handleSubmitQuiz_(body);
    if (action === 'aiChat') return handleAiChat_(body);

    return jsonResponse_({ ok: false, error: 'Hành động không hợp lệ.' });
  } catch (err) {
    return jsonResponse_({ ok: false, error: 'Lỗi máy chủ: ' + err.message });
  }
}

function normalizeUsername_(raw) {
  return String(raw || '').trim().toLowerCase();
}

function findStudentRow_(sheet, username) {
  const data = sheet.getDataRange().getValues();
  for (let i = 1; i < data.length; i++) {
    if (normalizeUsername_(data[i][0]) === username) {
      return { rowIndex: i + 1, row: data[i] };
    }
  }
  return null;
}

function handleRegister_(body) {
  const username = normalizeUsername_(body.username);
  const fullName = String(body.fullName || '').trim();
  const password = String(body.password || '').trim();
  const classCode = String(body.classCode || '').trim().toUpperCase();

  if (!/^[a-z0-9_]{3,30}$/.test(username)) {
    return jsonResponse_({
      ok: false,
      error: 'Tên đăng nhập chỉ gồm chữ thường không dấu, số hoặc "_" (3–30 ký tự).',
    });
  }
  if (!fullName || password.length < 3) {
    return jsonResponse_({
      ok: false,
      error: 'Vui lòng nhập đầy đủ Họ tên và Mật khẩu (tối thiểu 3 ký tự).',
    });
  }
  if (!VALID_CLASS_CODES.map((c) => c.toUpperCase()).includes(classCode)) {
    return jsonResponse_({
      ok: false,
      error: 'Mã lớp không đúng. Vui lòng hỏi lại giáo viên.',
    });
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const { studentSheet } = ensureSheets_();
    if (findStudentRow_(studentSheet, username)) {
      return jsonResponse_({
        ok: false,
        error: 'Tên đăng nhập này đã có người dùng. Hãy thêm số vào sau (vd: ' + username + '2).',
      });
    }

    const now = Utilities.formatDate(new Date(), 'Asia/Ho_Chi_Minh', 'yyyy-MM-dd HH:mm:ss');
    const initialProgress = JSON.stringify({
      completedLessons: [],
      learnedWords: [],
      reviewNotebook: [],
      quizScores: {},
    });

    studentSheet.appendRow([
      username,
      fullName,
      password,
      classCode,
      'Active',
      now,
      initialProgress,
    ]);

    return jsonResponse_({
      ok: true,
      user: { username, fullName, classCode },
      progress: JSON.parse(initialProgress),
      aiEnabled: Boolean(GEMINI_API_KEY),
    });
  } finally {
    lock.releaseLock();
  }
}

function handleLogin_(body) {
  const username = normalizeUsername_(body.username);
  const password = String(body.password || '').trim();

  const { studentSheet } = ensureSheets_();
  const found = findStudentRow_(studentSheet, username);
  if (!found) {
    return jsonResponse_({ ok: false, error: 'Không tìm thấy tên đăng nhập này.' });
  }

  const [, fullName, savedPassword, classCode, status, , progressRaw] = found.row;
  if (String(status).trim().toLowerCase() !== 'active') {
    return jsonResponse_({
      ok: false,
      error: 'Tài khoản đã bị khóa hoặc khóa học đã kết thúc.',
    });
  }
  if (String(savedPassword).trim() !== password) {
    return jsonResponse_({ ok: false, error: 'Mật khẩu chưa chính xác.' });
  }

  let progress = {};
  try {
    progress = JSON.parse(progressRaw || '{}');
  } catch (_) {
    progress = {};
  }

  return jsonResponse_({
    ok: true,
    user: { username, fullName, classCode },
    progress,
    aiEnabled: Boolean(GEMINI_API_KEY),
  });
}

function handleSaveProgress_(body) {
  const username = normalizeUsername_(body.username);
  const password = String(body.password || '').trim();
  const progress = body.progress || {};

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const { studentSheet } = ensureSheets_();
    const found = findStudentRow_(studentSheet, username);
    if (!found) return jsonResponse_({ ok: false, error: 'Tài khoản không tồn tại.' });

    const [, , savedPassword, , status] = found.row;
    if (String(status).trim().toLowerCase() !== 'active' || String(savedPassword).trim() !== password) {
      return jsonResponse_({ ok: false, error: 'Phiên đăng nhập không hợp lệ.' });
    }

    studentSheet.getRange(found.rowIndex, 7).setValue(JSON.stringify(progress));
    return jsonResponse_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

function handleSubmitQuiz_(body) {
  const username = normalizeUsername_(body.username);
  const password = String(body.password || '').trim();
  const lessonTitle = String(body.lessonTitle || '');
  const score = Number(body.score || 0);
  const total = Number(body.total || 0);
  const wrongDetails = String(body.wrongDetails || 'Không có');

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const { studentSheet, subSheet } = ensureSheets_();
    const found = findStudentRow_(studentSheet, username);
    if (!found) return jsonResponse_({ ok: false, error: 'Tài khoản không tồn tại.' });

    const [, fullName, savedPassword, classCode, status] = found.row;
    if (String(status).trim().toLowerCase() !== 'active' || String(savedPassword).trim() !== password) {
      return jsonResponse_({ ok: false, error: 'Phiên đăng nhập không hợp lệ.' });
    }

    const now = Utilities.formatDate(new Date(), 'Asia/Ho_Chi_Minh', 'yyyy-MM-dd HH:mm:ss');
    subSheet.appendRow([now, username, fullName, classCode, lessonTitle, score, total, wrongDetails]);

    return jsonResponse_({ ok: true, submittedAt: now });
  } finally {
    lock.releaseLock();
  }
}

function handleAiChat_(body) {
  if (!GEMINI_API_KEY) {
    return jsonResponse_({
      ok: false,
      fallback: true,
      error: 'Giáo viên chưa gắn Gemini API Key.',
    });
  }

  const userMessage = String(body.message || '').trim().slice(0, 300);
  const history = Array.isArray(body.history) ? body.history.slice(-8) : [];
  const topic = String(body.topic || 'Chào hỏi và giới thiệu bản thân');
  const curriculumContext = String(body.curriculumContext || '').trim();

  const systemPrompt = [
    'Bạn là giáo viên / bạn học tiếng Hàn thân thiện đang luyện giao tiếp cho học viên Việt Nam trình độ SƠ CẤP 1 (từ Bài 0 Hangeul đến Chương 5).',
    'QUY TẮC BẮT BUỘC:',
    '1. CHỈ ĐƯỢC PHÉP sử dụng từ vựng và mẫu ngữ pháp nằm trong DANH SÁCH GIÁO TRÌNH bên dưới (trừ tên riêng). TUYỆT ĐỐI KHÔNG dùng từ vựng hay ngữ pháp ngoài danh sách (như thời tiết, mua sắm, số đếm chưa học, hay đuôi -아/어요).',
    '2. LUÔN dùng đuôi câu trang trọng lịch sự -(스)ㅂ니다 / -(스)ㅂ니까? / -(으)십시오 / -(으)ㅂ시다 đúng như giáo trình.',
    '3. Trả lời ngắn gọn (1–2 câu tiếng Hàn đơn giản), kèm nghĩa tiếng Việt đầy đủ trong ngoặc đơn ở cuối.',
    '4. Nếu học viên viết sai chính tả, sai batchim, hoặc sai trợ từ/đuôi câu, hãy sửa nhẹ nhàng bằng 1 câu tiếng Việt ngắn gọn ở cuối, rồi hỏi tiếp 1 câu dễ.',
    '5. Nếu học viên hỏi chuyện lạc đề không liên quan đến tiếng Hàn Sơ cấp 1 (như giải toán, lập trình, chuyện ngoài lề), hãy từ chối ngắn gọn bằng tiếng Việt và mời học viên luyện lại 1 câu tiếng Hàn đơn giản trong chủ đề hiện tại.',
    'Chủ đề hiện tại: ' + topic,
    curriculumContext ? '\nDANH SÁCH GIÁO TRÌNH ĐƯỢC PHÉP DÙNG:\n' + curriculumContext : '',
  ].join('\n');

  const contents = history.map((m) => ({
    role: m.role === 'user' ? 'user' : 'model',
    parts: [{ text: String(m.text || '') }],
  }));
  contents.push({ role: 'user', parts: [{ text: userMessage }] });

  const url =
    'https://generativelanguage.googleapis.com/v1beta/models/' +
    GEMINI_MODEL +
    ':generateContent?key=' +
    encodeURIComponent(GEMINI_API_KEY);

  const res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    muteHttpExceptions: true,
    payload: JSON.stringify({
      systemInstruction: { parts: [{ text: systemPrompt }] },
      contents,
      generationConfig: {
        temperature: 0.3,
        maxOutputTokens: 500,
        thinkingConfig: { thinkingBudget: 0 },
      },
    }),
  });

  const data = JSON.parse(res.getContentText() || '{}');
  if (res.getResponseCode() !== 200 || !data.candidates || !data.candidates.length) {
    return jsonResponse_({
      ok: false,
      error: 'AI đang bận, bạn thử gửi lại hoặc chuyển sang Chế độ Kịch bản nhé.',
    });
  }

  const reply = data.candidates[0].content.parts.map((p) => p.text).join('').trim();
  return jsonResponse_({ ok: true, reply });
}
