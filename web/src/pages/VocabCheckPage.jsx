import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import QRCode from 'qrcode';
import {
  Check,
  ChevronLeft,
  ChevronRight,
  Copy,
  Eye,
  EyeOff,
  Keyboard,
  PenTool,
  PlusCircle,
  QrCode,
  RefreshCw,
  Send,
  Sparkles,
  X,
} from 'lucide-react';
import LiveWriteCanvas from '../components/LiveWriteCanvas';
import {
  createLiveRoom,
  getLiveRoomState,
  nextLiveRound,
  submitLiveAnswer,
} from '../services/sheetApi';

export default function VocabCheckPage({ session, initialRoomCode = '', isActive = true }) {
  const [isTeacher, setIsTeacher] = useState(false);

  // ===== STATE CỦA GIÁO VIÊN (reset khi F5 tải lại trang) =====
  const [teacherRoomCode, setTeacherRoomCode] = useState('');
  const [teacherRound, setTeacherRound] = useState(1);
  const [qrDataUrl, setQrDataUrl] = useState('');
  const [teacherPromptNote, setTeacherPromptNote] = useState('');
  const [submissions, setSubmissions] = useState([]);
  const [hideNames, setHideNames] = useState(false);
  const [marks, setMarks] = useState({}); // { [studentId]: 'correct' | 'wrong' }
  const [zoomedIndex, setZoomedIndex] = useState(null);
  const [teacherBusy, setTeacherBusy] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [teacherError, setTeacherError] = useState('');
  const [copiedLink, setCopiedLink] = useState(false);

  // ===== STATE CỦA HỌC VIÊN =====
  const [joinCode, setJoinCode] = useState(() => (initialRoomCode || '').toUpperCase());
  const [studentRoomCode, setStudentRoomCode] = useState('');
  const [studentRound, setStudentRound] = useState(1);
  const [inputMode, setInputMode] = useState('draw'); // 'draw' | 'type'
  const [typedText, setTypedText] = useState('');
  const [hasInk, setHasInk] = useState(false);
  const [studentBusy, setStudentBusy] = useState(false);
  const [studentError, setStudentError] = useState('');
  const [submittedInfo, setSubmittedInfo] = useState(null);
  const [roundNotice, setRoundNotice] = useState('');

  const canvasRef = useRef(null);

  const studentId = session?.user?.username || 'student';
  const studentName = session?.user?.fullName || studentId;

  const roomShareUrl = useMemo(() => {
    if (!teacherRoomCode) return '';
    return `${window.location.origin}${window.location.pathname}#/vocab-check?room=${teacherRoomCode}`;
  }, [teacherRoomCode]);

  // Sinh mã QR mỗi khi giáo viên tạo phòng mới
  useEffect(() => {
    if (!roomShareUrl) {
      setQrDataUrl('');
      return;
    }
    QRCode.toDataURL(roomShareUrl, { width: 220, margin: 1 })
      .then(setQrDataUrl)
      .catch(() => setQrDataUrl(''));
  }, [roomShareUrl]);

  // Nếu URL có ?room=XXXX thì tự động chuyển về chế độ Học viên và vào phòng
  const handleJoinRoom = useCallback(async (rawCode) => {
    const code = String(rawCode || '').trim().toUpperCase();
    if (!code) {
      setStudentError('Vui lòng nhập mã phòng do giáo viên cung cấp.');
      return;
    }
    setStudentBusy(true);
    setStudentError('');
    try {
      const res = await getLiveRoomState({ roomCode: code, includeSubmissions: false });
      setStudentRoomCode(res.roomCode);
      setStudentRound(res.round || 1);
      setSubmittedInfo(null);
      setRoundNotice('');
    } catch (err) {
      setStudentError(err.message || 'Không tìm thấy phòng hoặc phòng đã đóng.');
    } finally {
      setStudentBusy(false);
    }
  }, []);

  useEffect(() => {
    if (initialRoomCode) {
      setIsTeacher(false);
      setJoinCode(initialRoomCode.toUpperCase());
      handleJoinRoom(initialRoomCode);
    }
  }, [initialRoomCode, handleJoinRoom]);

  // Giáo viên: tự động lấy bài nộp mới nối tiếp mỗi 2.5 giây (tránh chồng request)
  const fetchTeacherState = useCallback(async () => {
    if (!isTeacher || !teacherRoomCode) return;
    try {
      const res = await getLiveRoomState({
        roomCode: teacherRoomCode,
        includeSubmissions: true,
      });
      setSubmissions(res.submissions || []);
      if (res.round) setTeacherRound(res.round);
      setTeacherError('');
    } catch (err) {
      setTeacherError(err.message || 'Không thể tải danh sách bài nộp.');
    }
  }, [isTeacher, teacherRoomCode]);

  useEffect(() => {
    if (!isActive || !isTeacher || !teacherRoomCode) return;
    let cancelled = false;
    let timerId = null;

    const poll = async () => {
      await fetchTeacherState();
      if (!cancelled) {
        timerId = setTimeout(poll, 2500);
      }
    };

    poll();
    return () => {
      cancelled = true;
      if (timerId) clearTimeout(timerId);
    };
  }, [isActive, isTeacher, teacherRoomCode, fetchTeacherState]);

  // Học viên: kiểm tra lượt mới nối tiếp mỗi 3 giây
  useEffect(() => {
    if (!isActive || isTeacher || !studentRoomCode) return;
    let cancelled = false;
    let timerId = null;

    const pollRound = async () => {
      try {
        const res = await getLiveRoomState({
          roomCode: studentRoomCode,
          includeSubmissions: false,
        });
        const serverRound = res.round || 1;
        if (!cancelled && serverRound !== studentRound) {
          setStudentRound(serverRound);
          setSubmittedInfo(null);
          setTypedText('');
          canvasRef.current?.clear();
          setHasInk(false);
          setRoundNotice(`Giáo viên đã chuyển sang lượt #${serverRound}!`);
        }
      } catch {
        // Bỏ qua lỗi mạng thoáng qua khi polling
      } finally {
        if (!cancelled) {
          timerId = setTimeout(pollRound, 3000);
        }
      }
    };

    timerId = setTimeout(pollRound, 3000);
    return () => {
      cancelled = true;
      if (timerId) clearTimeout(timerId);
    };
  }, [isActive, isTeacher, studentRoomCode, studentRound]);

  // ===== HÀNH ĐỘNG CỦA GIÁO VIÊN =====
  const handleCreateRoom = async () => {
    setTeacherBusy(true);
    setTeacherError('');
    try {
      const res = await createLiveRoom();
      setTeacherRoomCode(res.roomCode);
      setTeacherRound(res.round || 1);
      setSubmissions([]);
      setMarks({});
      setZoomedIndex(null);
      setTeacherPromptNote('');
    } catch (err) {
      setTeacherError(err.message || 'Không tạo được phòng mới.');
    } finally {
      setTeacherBusy(false);
    }
  };

  const handleNextRound = async () => {
    if (!teacherRoomCode) return;
    setTeacherBusy(true);
    setTeacherError('');
    try {
      const res = await nextLiveRound(teacherRoomCode);
      setTeacherRound(res.round);
      setSubmissions([]);
      setMarks({});
      setZoomedIndex(null);
      setTeacherPromptNote('');
    } catch (err) {
      setTeacherError(err.message || 'Không chuyển được sang lượt mới.');
    } finally {
      setTeacherBusy(false);
    }
  };

  const handleCopyLink = async () => {
    if (!roomShareUrl) return;
    try {
      await navigator.clipboard.writeText(roomShareUrl);
      setCopiedLink(true);
      setTimeout(() => setCopiedLink(false), 2000);
    } catch {
      // Fallback nếu trình duyệt chặn clipboard
    }
  };

  const toggleMark = (sId, status) => {
    setMarks((prev) => ({
      ...prev,
      [sId]: prev[sId] === status ? undefined : status,
    }));
  };

  // ===== HÀNH ĐỘNG CỦA HỌC VIÊN =====
  const handleSubmitAnswer = async () => {
    if (!studentRoomCode) return;
    setStudentError('');
    setRoundNotice('');

    let imageData = '';
    let textData = '';

    if (inputMode === 'draw') {
      imageData = canvasRef.current?.exportImageData() || '';
      if (!imageData) {
        setStudentError('Bạn chưa viết chữ nào lên bảng.');
        return;
      }
    } else {
      textData = typedText.trim();
      if (!textData) {
        setStudentError('Bạn chưa nhập từ tiếng Hàn.');
        return;
      }
    }

    setStudentBusy(true);
    try {
      const res = await submitLiveAnswer({
        roomCode: studentRoomCode,
        studentId,
        studentName,
        mode: inputMode,
        imageData,
        textData,
      });
      setStudentRound(res.round || studentRound);
      setSubmittedInfo({
        at: res.submittedAt,
        mode: inputMode,
      });
    } catch (err) {
      setStudentError(err.message || 'Nộp bài không thành công, vui lòng thử lại.');
    } finally {
      setStudentBusy(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
      {/* Header & Option chọn Tôi là Giáo viên */}
      <div
        className="card"
        style={{
          padding: 14,
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 10,
        }}
      >
        <div>
          <h2 style={{ margin: 0, fontSize: '1.15rem', color: 'var(--primary)' }}>
            Kiểm tra từ vựng trực tiếp
          </h2>
          <div className="muted" style={{ fontSize: '0.86rem' }}>
            {isTeacher
              ? 'Chế độ Giáo viên — Tạo phòng QR & xem bài viết real-time'
              : `Học viên: ${studentName}`}
          </div>
        </div>

        <label
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            padding: '8px 12px',
            borderRadius: 12,
            background: isTeacher ? 'var(--bg-mint)' : 'var(--bg-soft)',
            border: `1px solid ${isTeacher ? 'var(--primary)' : 'var(--border-light)'}`,
            cursor: 'pointer',
            fontWeight: 600,
            fontSize: '0.9rem',
          }}
        >
          <input
            type="checkbox"
            checked={isTeacher}
            onChange={(e) => setIsTeacher(e.target.checked)}
            style={{ width: 17, height: 17, accentColor: 'var(--primary)' }}
          />
          Tôi là Giáo viên
        </label>
      </div>

      {/* ================= GIAO DIỆN GIÁO VIÊN ================= */}
      {isTeacher && (
        <>
          {!teacherRoomCode ? (
            <div className="card" style={{ padding: 24, textAlign: 'center' }}>
              <QrCode size={42} color="var(--primary)" style={{ marginBottom: 8 }} />
              <h3 style={{ margin: '0 0 6px' }}>Bắt đầu phiên kiểm tra trên lớp</h3>
              <p className="muted" style={{ margin: '0 0 16px', fontSize: '0.92rem' }}>
                Hệ thống sẽ tạo mã phòng & mã QR để học viên quét vào. Dữ liệu chỉ lưu tạm trong
                phiên dạy (không ghi vào Google Sheet), tải lại trang sẽ tự reset.
              </p>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleCreateRoom}
                disabled={teacherBusy}
              >
                <PlusCircle size={18} />
                {teacherBusy ? 'Đang tạo phòng...' : 'Tạo phòng kiểm tra mới'}
              </button>
              {teacherError && (
                <div style={{ color: 'var(--accent-alert)', marginTop: 10, fontSize: '0.9rem' }}>
                  {teacherError}
                </div>
              )}
            </div>
          ) : (
            <>
              {/* Thông tin phòng + QR + Nút điều khiển */}
              <div
                className="card"
                style={{
                  padding: 16,
                  display: 'flex',
                  flexWrap: 'wrap',
                  gap: 16,
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <div style={{ display: 'flex', gap: 14, alignItems: 'center', flexWrap: 'wrap' }}>
                  {qrDataUrl && (
                    <img
                      src={qrDataUrl}
                      alt={`QR phòng ${teacherRoomCode}`}
                      style={{
                        width: 120,
                        height: 120,
                        borderRadius: 10,
                        border: '1px solid var(--border-light)',
                        background: '#fff',
                        padding: 4,
                      }}
                    />
                  )}
                  <div>
                    <div className="muted" style={{ fontSize: '0.82rem' }}>
                      Mã phòng (Học viên quét QR hoặc nhập mã)
                    </div>
                    <div
                      style={{
                        fontSize: '1.9rem',
                        fontWeight: 800,
                        letterSpacing: 4,
                        color: 'var(--primary)',
                        lineHeight: 1.2,
                      }}
                    >
                      {teacherRoomCode}
                    </div>
                    <div style={{ display: 'flex', gap: 8, marginTop: 8, flexWrap: 'wrap' }}>
                      <button
                        type="button"
                        className="btn btn-soft"
                        style={{ minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' }}
                        onClick={handleCopyLink}
                      >
                        <Copy size={14} />
                        {copiedLink ? 'Đã sao chép link!' : 'Sao chép link vào phòng'}
                      </button>
                      <span
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          padding: '4px 10px',
                          borderRadius: 999,
                          background: 'var(--bg-mint)',
                          color: 'var(--primary)',
                          fontWeight: 700,
                          fontSize: '0.84rem',
                        }}
                      >
                        Lượt #{teacherRound}
                      </span>
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: 8, minWidth: 210 }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={handleNextRound}
                    disabled={teacherBusy}
                  >
                    <Sparkles size={17} />
                    {teacherBusy ? 'Đang làm mới...' : 'Lượt mới / Xóa kết quả cũ'}
                  </button>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <button
                      type="button"
                      className="btn btn-soft"
                      style={{ flex: 1, minHeight: 38, padding: '4px 10px', fontSize: '0.85rem' }}
                      onClick={() => setHideNames((v) => !v)}
                    >
                      {hideNames ? <Eye size={15} /> : <EyeOff size={15} />}
                      {hideNames ? 'Hiện tên' : 'Ẩn tên'}
                    </button>
                    <button
                      type="button"
                      className="btn btn-soft"
                      style={{ minHeight: 38, padding: '4px 10px', fontSize: '0.85rem' }}
                      onClick={async () => {
                        setRefreshing(true);
                        await fetchTeacherState();
                        setRefreshing(false);
                      }}
                      disabled={refreshing}
                      title="Lấy bài nộp mới nhất ngay lập tức (không cần chờ tự động 2.5 giây)"
                    >
                      <RefreshCw size={15} />
                      {refreshing ? 'Đang tải...' : 'Cập nhật'}
                    </button>
                    <button
                      type="button"
                      className="btn btn-soft"
                      style={{ minHeight: 38, padding: '4px 10px', fontSize: '0.85rem' }}
                      onClick={handleCreateRoom}
                      title="Tạo mã phòng mới"
                    >
                      Reset QR
                    </button>
                  </div>
                </div>
              </div>

              {/* Ghi chú tùy chọn cho giáo viên */}
              <div className="card" style={{ padding: 12 }}>
                <input
                  type="text"
                  className="input"
                  value={teacherPromptNote}
                  onChange={(e) => setTeacherPromptNote(e.target.value)}
                  placeholder="Ghi chú nghĩa tiếng Việt vừa đọc (tùy chọn, chỉ hiển thị trên màn hình của bạn)..."
                  style={{ width: '100%' }}
                />
              </div>

              {teacherError && (
                <div style={{ color: 'var(--accent-alert)', fontSize: '0.9rem' }}>
                  {teacherError}
                </div>
              )}

              {/* Lưới bài nộp của học viên */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <strong style={{ fontSize: '0.98rem' }}>
                  Bài đã nộp ({submissions.length})
                </strong>
                <span className="muted" style={{ fontSize: '0.82rem' }}>
                  Tự động cập nhật mỗi 2.5 giây
                </span>
              </div>

              {submissions.length === 0 ? (
                <div className="card muted" style={{ padding: 28, textAlign: 'center' }}>
                  Chưa có học viên nào nộp bài ở lượt #{teacherRound}. Hãy đọc từ tiếng Việt để học
                  viên viết và nhấn Nộp.
                </div>
              ) : (
                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
                    gap: 12,
                  }}
                >
                  {submissions.map((sub, idx) => {
                    const mark = marks[sub.studentId];
                    const displayName = hideNames ? `Học viên #${idx + 1}` : sub.studentName;
                    return (
                      <div
                        key={sub.studentId}
                        className="card"
                        style={{
                          padding: 12,
                          border:
                            mark === 'correct'
                              ? '2px solid var(--success)'
                              : mark === 'wrong'
                                ? '2px solid var(--accent-alert)'
                                : '1px solid var(--border-light)',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: 8,
                        }}
                      >
                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            gap: 6,
                          }}
                        >
                          <strong style={{ fontSize: '0.95rem' }}>{displayName}</strong>
                          <span className="muted" style={{ fontSize: '0.76rem' }}>
                            {sub.submittedAt}
                          </span>
                        </div>

                        <div
                          onClick={() => setZoomedIndex(idx)}
                          style={{
                            background: '#fff',
                            border: '1px solid var(--border-light)',
                            borderRadius: 10,
                            minHeight: 96,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            padding: 8,
                            cursor: 'zoom-in',
                            overflow: 'hidden',
                          }}
                          title="Bấm để phóng to"
                        >
                          {sub.mode === 'draw' ? (
                            <img
                              src={sub.imageData}
                              alt={`Bài viết của ${displayName}`}
                              style={{ maxWidth: '100%', maxHeight: 110, objectFit: 'contain' }}
                            />
                          ) : (
                            <span
                              className="kr"
                              style={{
                                fontSize: '1.45rem',
                                fontWeight: 700,
                                textAlign: 'center',
                                wordBreak: 'break-word',
                              }}
                            >
                              {sub.textData}
                            </span>
                          )}
                        </div>

                        <div style={{ display: 'flex', gap: 6 }}>
                          <button
                            type="button"
                            className="btn"
                            onClick={() => toggleMark(sub.studentId, 'correct')}
                            style={{
                              flex: 1,
                              minHeight: 34,
                              padding: '4px 8px',
                              fontSize: '0.82rem',
                              background: mark === 'correct' ? 'var(--success)' : 'var(--bg-soft)',
                              color: mark === 'correct' ? '#fff' : 'var(--text-main)',
                            }}
                          >
                            <Check size={14} /> Đúng
                          </button>
                          <button
                            type="button"
                            className="btn"
                            onClick={() => toggleMark(sub.studentId, 'wrong')}
                            style={{
                              flex: 1,
                              minHeight: 34,
                              padding: '4px 8px',
                              fontSize: '0.82rem',
                              background:
                                mark === 'wrong' ? 'var(--accent-alert)' : 'var(--bg-soft)',
                              color: mark === 'wrong' ? '#fff' : 'var(--text-main)',
                            }}
                          >
                            <X size={14} /> Cần sửa
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Modal phóng to bài nộp + chuyển nhanh trái/phải */}
              {zoomedIndex !== null && submissions[zoomedIndex] && (() => {
                const currentSub = submissions[zoomedIndex];
                const currentName = hideNames
                  ? `Học viên #${zoomedIndex + 1}`
                  : currentSub.studentName;
                return (
                  <div
                    onClick={() => setZoomedIndex(null)}
                    style={{
                      position: 'fixed',
                      inset: 0,
                      background: 'rgba(0, 0, 0, 0.55)',
                      zIndex: 110,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      padding: 16,
                    }}
                  >
                    <div
                      className="card"
                      onClick={(e) => e.stopPropagation()}
                      style={{
                        width: '100%',
                        maxWidth: 680,
                        padding: 18,
                        display: 'flex',
                        flexDirection: 'column',
                        gap: 12,
                      }}
                    >
                      <div
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          gap: 8,
                        }}
                      >
                        <strong style={{ fontSize: '1.1rem' }}>
                          {currentName} ({currentSub.submittedAt}) · {zoomedIndex + 1}/
                          {submissions.length}
                        </strong>
                        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
                          <button
                            type="button"
                            className="btn btn-soft"
                            style={{ minHeight: 36, padding: '4px 10px' }}
                            disabled={zoomedIndex <= 0}
                            onClick={() => setZoomedIndex((i) => Math.max(0, i - 1))}
                            title="Bài trước"
                          >
                            <ChevronLeft size={18} />
                          </button>
                          <button
                            type="button"
                            className="btn btn-soft"
                            style={{ minHeight: 36, padding: '4px 10px' }}
                            disabled={zoomedIndex >= submissions.length - 1}
                            onClick={() =>
                              setZoomedIndex((i) => Math.min(submissions.length - 1, i + 1))
                            }
                            title="Bài tiếp theo"
                          >
                            <ChevronRight size={18} />
                          </button>
                          <button
                            type="button"
                            className="btn btn-soft"
                            style={{ minHeight: 36, padding: '4px 10px' }}
                            onClick={() => setZoomedIndex(null)}
                          >
                            <X size={18} /> Đóng
                          </button>
                        </div>
                      </div>

                      <div
                        style={{
                          background: '#fff',
                          border: '1px solid var(--border-light)',
                          borderRadius: 12,
                          padding: 16,
                          minHeight: 180,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                        }}
                      >
                        {currentSub.mode === 'draw' ? (
                          <img
                            src={currentSub.imageData}
                            alt={currentName}
                            style={{ maxWidth: '100%', maxHeight: 320, objectFit: 'contain' }}
                          />
                        ) : (
                          <span className="kr" style={{ fontSize: '2.2rem', fontWeight: 700 }}>
                            {currentSub.textData}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })()}
            </>
          )}
        </>
      )}

      {/* ================= GIAO DIỆN HỌC VIÊN ================= */}
      {!isTeacher && (
        <>
          {!studentRoomCode ? (
            <div className="card" style={{ padding: 20 }}>
              <h3 style={{ margin: '0 0 8px' }}>Vào phòng kiểm tra</h3>
              <p className="muted" style={{ margin: '0 0 14px', fontSize: '0.9rem' }}>
                Quét mã QR trên màn hình giáo viên hoặc nhập mã phòng 4 ký tự vào ô bên dưới:
              </p>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                <input
                  type="text"
                  className="input"
                  value={joinCode}
                  onChange={(e) => setJoinCode(e.target.value.toUpperCase())}
                  placeholder="Ví dụ: A7K2"
                  maxLength={6}
                  style={{
                    flex: '1 1 160px',
                    textTransform: 'uppercase',
                    letterSpacing: 3,
                    fontWeight: 700,
                    fontSize: '1.1rem',
                  }}
                />
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={() => handleJoinRoom(joinCode)}
                  disabled={studentBusy}
                >
                  {studentBusy ? 'Đang vào...' : 'Vào phòng'}
                </button>
              </div>
              {studentError && (
                <div style={{ color: 'var(--accent-alert)', marginTop: 10, fontSize: '0.9rem' }}>
                  {studentError}
                </div>
              )}
            </div>
          ) : (
            <div className="card" style={{ padding: 14, display: 'flex', flexDirection: 'column', gap: 12 }}>
              {/* Thanh trạng thái phòng của học viên */}
              <div
                style={{
                  display: 'flex',
                  flexWrap: 'wrap',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 8,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span
                    style={{
                      padding: '4px 10px',
                      borderRadius: 999,
                      background: 'var(--bg-mint)',
                      color: 'var(--primary)',
                      fontWeight: 700,
                      fontSize: '0.86rem',
                    }}
                  >
                    Phòng {studentRoomCode} • Lượt #{studentRound}
                  </span>
                </div>
                <button
                  type="button"
                  className="btn btn-soft"
                  style={{ minHeight: 34, padding: '4px 10px', fontSize: '0.82rem' }}
                  onClick={() => {
                    setStudentRoomCode('');
                    setSubmittedInfo(null);
                  }}
                >
                  Đổi phòng
                </button>
              </div>

              {roundNotice && (
                <div
                  style={{
                    padding: '8px 12px',
                    borderRadius: 10,
                    background: 'var(--bg-mint)',
                    color: 'var(--primary)',
                    fontWeight: 600,
                    fontSize: '0.88rem',
                  }}
                >
                  {roundNotice}
                </div>
              )}

              {/* Chuyển đổi linh hoạt Viết tay / Gõ phím */}
              <div style={{ display: 'flex', gap: 8 }}>
                <button
                  type="button"
                  className={`btn ${inputMode === 'draw' ? 'btn-primary' : 'btn-soft'}`}
                  style={{ flex: 1, minHeight: 42 }}
                  onClick={() => setInputMode('draw')}
                >
                  <PenTool size={16} /> Viết tay
                </button>
                <button
                  type="button"
                  className={`btn ${inputMode === 'type' ? 'btn-primary' : 'btn-soft'}`}
                  style={{ flex: 1, minHeight: 42 }}
                  onClick={() => setInputMode('type')}
                >
                  <Keyboard size={16} /> Gõ phím
                </button>
              </div>

              <div style={{ display: inputMode === 'draw' ? 'block' : 'none' }}>
                <LiveWriteCanvas
                  ref={canvasRef}
                  onChange={setHasInk}
                  onSubmit={handleSubmitAnswer}
                  submitting={studentBusy}
                  submitLabel={submittedInfo ? 'Nộp lại' : 'Nộp bài'}
                />
              </div>
              {inputMode === 'type' && (
                <div>
                  <input
                    type="text"
                    className="input kr"
                    value={typedText}
                    onChange={(e) => setTypedText(e.target.value)}
                    placeholder="Gõ từ hoặc câu tiếng Hàn tương ứng..."
                    style={{
                      width: '100%',
                      fontSize: '1.35rem',
                      padding: '14px 12px',
                    }}
                  />
                </div>
              )}

              {studentError && (
                <div style={{ color: 'var(--accent-alert)', fontSize: '0.9rem' }}>
                  {studentError}
                </div>
              )}

              {submittedInfo && (
                <div
                  style={{
                    padding: '8px 12px',
                    borderRadius: 10,
                    background: '#eaf7ef',
                    color: 'var(--success)',
                    fontWeight: 600,
                    fontSize: '0.88rem',
                  }}
                >
                  Đã nộp bài lúc {submittedInfo.at}! Bạn vẫn có thể sửa và bấm Nộp lại nếu cần.
                </div>
              )}

              <button
                type="button"
                className="btn btn-primary"
                onClick={handleSubmitAnswer}
                disabled={
                  studentBusy ||
                  (inputMode === 'draw' ? !hasInk : !typedText.trim())
                }
                style={{ width: '100%', minHeight: 48, fontSize: '1.02rem' }}
              >
                <Send size={18} />
                {studentBusy
                  ? 'Đang gửi...'
                  : submittedInfo
                    ? 'Nộp lại bài'
                    : 'Nộp bài cho giáo viên'}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
