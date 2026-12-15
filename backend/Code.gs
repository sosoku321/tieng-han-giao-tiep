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
const GEMINI_MODEL = 'gemini-3.1-flash-lite';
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
    if (action === 'generateSentenceDrill') return handleGenerateSentenceDrill_(body);
    if (action === 'createLiveRoom') return handleCreateLiveRoom_();
    if (action === 'nextLiveRound') return handleNextLiveRound_(body);
    if (action === 'submitLiveAnswer') return handleSubmitLiveAnswer_(body);
    if (action === 'getLiveRoomState') return handleGetLiveRoomState_(body);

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

function buildGeminiGenerationConfig_(baseConfig, modelName) {
  const cfg = Object.assign({}, baseConfig || {});
  const model = String(modelName || GEMINI_MODEL || '').toLowerCase();
  if (model.indexOf('2.5') !== -1) {
    cfg.thinkingConfig = { thinkingBudget: 0 };
  } else if (model.indexOf('3.') !== -1) {
    cfg.thinkingConfig = { thinkingLevel: 'MINIMAL' };
  }
  return cfg;
}

function callGeminiWithFallback_(systemPrompt, contents, baseConfig) {
  const candidates = [GEMINI_MODEL, 'gemini-3.1-flash-lite', 'gemini-2.5-flash-lite', 'gemini-2.5-flash'];
  const modelsToTry = [];
  candidates.forEach((m) => {
    const clean = String(m || '').trim();
    if (clean && modelsToTry.indexOf(clean) === -1) {
      modelsToTry.push(clean);
    }
  });

  let lastStatus = 0;
  let lastData = {};

  for (let i = 0; i < modelsToTry.length; i += 1) {
    const modelName = modelsToTry[i];
    const url =
      'https://generativelanguage.googleapis.com/v1beta/models/' +
      modelName +
      ':generateContent?key=' +
      encodeURIComponent(GEMINI_API_KEY);

    const res = UrlFetchApp.fetch(url, {
      method: 'post',
      contentType: 'application/json',
      muteHttpExceptions: true,
      payload: JSON.stringify({
        systemInstruction: { parts: [{ text: systemPrompt }] },
        contents,
        generationConfig: buildGeminiGenerationConfig_(baseConfig, modelName),
      }),
    });

    lastStatus = res.getResponseCode();
    lastData = JSON.parse(res.getContentText() || '{}');

    if (lastStatus === 200 && lastData.candidates && lastData.candidates.length) {
      return { ok: true, data: lastData, modelUsed: modelName };
    }

    // Retry with next fallback model only on temporary overload / rate-limit / missing model
    if (lastStatus !== 503 && lastStatus !== 429 && lastStatus !== 404) {
      break;
    }
  }

  return { ok: false, status: lastStatus, data: lastData };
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

  const result = callGeminiWithFallback_(systemPrompt, contents, {
    temperature: 0.3,
    maxOutputTokens: 500,
  });

  if (!result.ok) {
    const apiMsg =
      result.data && result.data.error && result.data.error.message
        ? result.data.error.message
        : '';
    return jsonResponse_({
      ok: false,
      error: apiMsg
        ? 'Lỗi Gemini (' + result.status + '): ' + apiMsg
        : 'AI đang bận, bạn thử gửi lại hoặc chuyển sang Chế độ Kịch bản nhé.',
    });
  }

  const reply = result.data.candidates[0].content.parts.map((p) => p.text).join('').trim();
  return jsonResponse_({ ok: true, reply });
}

function handleGenerateSentenceDrill_(body) {
  if (!GEMINI_API_KEY) {
    return jsonResponse_({
      ok: false,
      fallback: true,
      error: 'Giáo viên chưa gắn Gemini API Key.',
    });
  }

  const grammars = Array.isArray(body.grammars) ? body.grammars.slice(0, 20) : [];
  const vocabList = Array.isArray(body.vocabList) ? body.vocabList.slice(0, 350) : [];
  const allowExtraVocab = Boolean(body.allowExtraVocab);
  const recentVietnamese = Array.isArray(body.recentVietnamese) ? body.recentVietnamese.slice(-8) : [];

  if (!grammars.length) {
    return jsonResponse_({ ok: false, error: 'Chưa chọn ngữ pháp nào.' });
  }

  const grammarText = grammars
    .map((g) => '- ' + String(g.pattern || '') + (g.meaning ? ' (' + g.meaning + ')' : ''))
    .join('\n');

  const vocabText = vocabList
    .map((v) => String(v.korean || '') + ': ' + String(v.meaning || ''))
    .join(', ');

  const systemPrompt = [
    'Bạn là giáo viên tiếng Hàn Sơ cấp 1 đang tạo 1 câu bài tập dịch Việt -> Hàn.',
    'YÊU CẦU NGỮ PHÁP BẮT BUỘC (TUYỆT ĐỐI CHỈ ĐƯỢC DÙNG các ngữ pháp có trong danh sách sau; KHÔNG ĐƯỢC tự ý thêm bất kỳ ngữ pháp/tiểu từ nào chưa có trong danh sách, ví dụ nếu danh sách không có 은/는, 이/가, 을/를, 에서 thì tuyệt đối KHÔNG dùng các tiểu từ đó):',
    grammarText,
    '',
    'PHẠM VI TỪ VỰNG ĐƯỢC PHÉP:',
    vocabText || '(Không có từ vựng trong bài)',
    '',
    allowExtraVocab
      ? 'TUỲ CHỌN TỪ MỚI: Được phép dùng thêm 1-2 từ vựng Sơ cấp 1 phổ biến ngoài danh sách trên nếu cần, NHƯNG BẮT BUỘC liệt kê đầy đủ các từ ngoài danh sách đó vào mảng "extraVocab" ở DẠNG NGUYÊN THỂ (ví dụ động từ/tính từ để dạng -다 như 마시다, 사다, 좋다).'
      : 'TUỲ CHỌN TỪ MỚI: KHÔNG ĐƯỢC dùng từ vựng ngoài danh sách trên (trừ đại từ cơ bản như 저, 이것, 여기). Mảng "extraVocab" phải để rỗng [].',
    '',
    'QUY TẮC TIẾNG HÀN:',
    '- Chỉ dùng đuôi câu trang trọng lịch sự Sơ cấp 1: -(스)ㅂ니다, -(스)ㅂ니까?, 입니다/입니까?, -(으)십시오, -(으)ㅂ시다. Tuyệt đối không dùng -아/어요 hay ngữ pháp trung cấp.',
    '- Câu tiếng Việt phải tự nhiên, rõ nghĩa, KHÔNG ghi đáp án tiếng Hàn hay tên ngữ pháp vào trong câu tiếng Việt.',
    recentVietnamese.length
      ? '- Tránh lặp lại các câu tiếng Việt sau: ' + recentVietnamese.join(' | ')
      : '',
    '',
    'Trả về DUY NHẤT 1 object JSON hợp lệ có cấu trúc:',
    '{',
    '  "vietnamese": "Câu tiếng Việt để học viên dịch",',
    '  "korean": "Câu đáp án tiếng Hàn chuẩn",',
    '  "extraVocab": [{"korean": "từ nguyên thể", "meaning": "nghĩa tiếng Việt"}],',
    '  "grammarPatterns": ["Tên mẫu ngữ pháp đã áp dụng"],',
    '  "explanation": "Giải thích ngắn gọn cách chia đuôi câu / chọn tiểu từ (1-2 câu tiếng Việt)",',
    '  "alternatives": ["Cách nói đúng khác nếu có"]',
    '}',
  ]
    .filter(Boolean)
    .join('\n');

  const result = callGeminiWithFallback_(
    systemPrompt,
    [{ role: 'user', parts: [{ text: 'Hãy tạo 1 câu luyện dịch mới ngay bây giờ.' }] }],
    {
      temperature: 0.7,
      maxOutputTokens: 600,
      responseMimeType: 'application/json',
    }
  );

  if (!result.ok) {
    const apiMsg =
      result.data && result.data.error && result.data.error.message
        ? result.data.error.message
        : '';
    return jsonResponse_({
      ok: false,
      error: apiMsg
        ? 'Lỗi Gemini (' + result.status + '): ' + apiMsg
        : 'AI đang bận, bạn hãy dùng tiếp câu từ ngân hàng hoặc thử lại sau nhé.',
    });
  }

  let rawText = result.data.candidates[0].content.parts.map((p) => p.text).join('').trim();
  rawText = rawText.replace(/^```json\s*/i, '').replace(/^```\s*/i, '').replace(/```$/i, '').trim();

  try {
    const parsed = JSON.parse(rawText);
    if (!parsed || !parsed.vietnamese || !parsed.korean) {
      throw new Error('Thiếu trường bắt buộc');
    }
    return jsonResponse_({
      ok: true,
      drill: {
        vietnamese: String(parsed.vietnamese).trim(),
        korean: String(parsed.korean).trim(),
        extraVocab: Array.isArray(parsed.extraVocab) ? parsed.extraVocab : [],
        grammarPatterns: Array.isArray(parsed.grammarPatterns) ? parsed.grammarPatterns : [],
        explanation: String(parsed.explanation || '').trim(),
        alternatives: Array.isArray(parsed.alternatives) ? parsed.alternatives : [],
      },
    });
  } catch (parseErr) {
    return jsonResponse_({
      ok: false,
      error: 'AI trả về định dạng chưa chuẩn, vui lòng bấm tạo lại.',
    });
  }
}

// ================= KIỂM TRA TỪ VỰNG TRỰC TIẾP (CACHESERVICE - KHÔNG GHI SHEET) =================
const LIVE_CACHE_TTL_SEC = 21600; // 6 giờ

function liveRoomKey_(roomCode) {
  return 'LIVE_ROOM_' + String(roomCode || '').trim().toUpperCase();
}

function liveSubKey_(roomCode, round, studentId) {
  return 'LIVE_SUB_' + String(roomCode || '').trim().toUpperCase() + '_' + round + '_' + studentId;
}

function generateRoomCode_() {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let code = '';
  for (let i = 0; i < 4; i++) {
    code += chars.charAt(Math.floor(Math.random() * chars.length));
  }
  return code;
}

function handleCreateLiveRoom_() {
  const cache = CacheService.getScriptCache();
  let roomCode = generateRoomCode_();
  for (let i = 0; i < 5; i++) {
    if (!cache.get(liveRoomKey_(roomCode))) break;
    roomCode = generateRoomCode_();
  }

  const roomData = {
    roomCode,
    round: 1,
    studentIds: [],
    createdAt: Date.now(),
  };
  cache.put(liveRoomKey_(roomCode), JSON.stringify(roomData), LIVE_CACHE_TTL_SEC);
  return jsonResponse_({ ok: true, roomCode, round: 1 });
}

function handleNextLiveRound_(body) {
  const roomCode = String(body.roomCode || '').trim().toUpperCase();
  if (!roomCode) return jsonResponse_({ ok: false, error: 'Thiếu mã phòng.' });

  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const cache = CacheService.getScriptCache();
    const raw = cache.get(liveRoomKey_(roomCode));
    if (!raw) {
      return jsonResponse_({ ok: false, error: 'Phòng không tồn tại hoặc đã hết hạn.' });
    }
    const room = JSON.parse(raw);
    room.round = (room.round || 1) + 1;
    room.studentIds = [];
    cache.put(liveRoomKey_(roomCode), JSON.stringify(room), LIVE_CACHE_TTL_SEC);
    return jsonResponse_({ ok: true, roomCode, round: room.round });
  } finally {
    lock.releaseLock();
  }
}

function handleSubmitLiveAnswer_(body) {
  const roomCode = String(body.roomCode || '').trim().toUpperCase();
  const studentId = normalizeUsername_(body.studentId || body.studentName || 'anon');
  const studentName = String(body.studentName || studentId).trim();
  const mode = body.mode === 'type' ? 'type' : 'draw';
  const imageData = String(body.imageData || '');
  const textData = String(body.textData || '').trim();

  if (!roomCode || !studentId) {
    return jsonResponse_({ ok: false, error: 'Thiếu thông tin phòng hoặc học viên.' });
  }
  if (mode === 'draw' && !imageData) {
    return jsonResponse_({ ok: false, error: 'Bảng viết đang trống.' });
  }
  if (mode === 'type' && !textData) {
    return jsonResponse_({ ok: false, error: 'Bạn chưa nhập nội dung.' });
  }
  if (imageData.length > 90000) {
    return jsonResponse_({ ok: false, error: 'Ảnh viết tay quá lớn, vui lòng thử lại.' });
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const cache = CacheService.getScriptCache();
    const rawRoom = cache.get(liveRoomKey_(roomCode));
    if (!rawRoom) {
      return jsonResponse_({ ok: false, error: 'Phòng không tồn tại hoặc giáo viên đã đóng.' });
    }

    const room = JSON.parse(rawRoom);
    const round = room.round || 1;
    const submittedAt = Utilities.formatDate(new Date(), 'Asia/Ho_Chi_Minh', 'HH:mm:ss');

    const subPayload = {
      studentId,
      studentName,
      mode,
      imageData: mode === 'draw' ? imageData : '',
      textData: mode === 'type' ? textData : '',
      submittedAt,
      updatedAt: Date.now(),
    };

    cache.put(liveSubKey_(roomCode, round, studentId), JSON.stringify(subPayload), LIVE_CACHE_TTL_SEC);

    const ids = Array.isArray(room.studentIds) ? room.studentIds : [];
    if (ids.indexOf(studentId) === -1) {
      ids.push(studentId);
      room.studentIds = ids;
      cache.put(liveRoomKey_(roomCode), JSON.stringify(room), LIVE_CACHE_TTL_SEC);
    }

    return jsonResponse_({ ok: true, roomCode, round, submittedAt });
  } finally {
    lock.releaseLock();
  }
}

function handleGetLiveRoomState_(body) {
  const roomCode = String(body.roomCode || '').trim().toUpperCase();
  const includeSubmissions = Boolean(body.includeSubmissions);
  if (!roomCode) return jsonResponse_({ ok: false, error: 'Thiếu mã phòng.' });

  const cache = CacheService.getScriptCache();
  const rawRoom = cache.get(liveRoomKey_(roomCode));
  if (!rawRoom) {
    return jsonResponse_({ ok: false, error: 'Phòng không tồn tại hoặc đã đóng.' });
  }

  const room = JSON.parse(rawRoom);
  const round = room.round || 1;

  if (!includeSubmissions) {
    return jsonResponse_({ ok: true, roomCode, round });
  }

  const ids = Array.isArray(room.studentIds) ? room.studentIds : [];
  if (!ids.length) {
    return jsonResponse_({ ok: true, roomCode, round, submissions: [] });
  }

  const keys = ids.map((id) => liveSubKey_(roomCode, round, id));
  const cachedMap = cache.getAll(keys);
  const submissions = [];
  keys.forEach((k) => {
    if (cachedMap[k]) {
      try {
        submissions.push(JSON.parse(cachedMap[k]));
      } catch (err) {
        // Bỏ qua bản ghi lỗi
      }
    }
  });

  submissions.sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
  return jsonResponse_({ ok: true, roomCode, round, submissions });
}
