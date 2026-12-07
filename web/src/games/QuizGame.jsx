import { useMemo, useState } from 'react';
import { RefreshCw, Send } from 'lucide-react';
import AudioButton from '../components/AudioButton';
import { submitQuizToSheet } from '../services/sheetApi';

function shuffle(arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export default function QuizGame({
  lessonTitle,
  quizzes = [],
  words = [],
  session,
  onWrongWord,
  onSubmitted,
}) {
  const [seed, setSeed] = useState(0);
  const [idx, setIdx] = useState(0);
  const [picked, setPicked] = useState(null);
  const [score, setScore] = useState(0);
  const [wrongLog, setWrongLog] = useState([]);
  const [showTranscript, setShowTranscript] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitMsg, setSubmitMsg] = useState('');

  const questions = useMemo(() => {
    const base = quizzes.map((q) => ({
      question: q.question,
      options: q.options,
      answer: q.answer,
      explanation: q.explanation,
      image: q.image || null,
      audioText: q.audioText || null,
      audioVi: q.audioVi || null,
      passage: q.passage || null,
      vocabItem: null,
    }));

    // Add up to 5 auto-generated vocab questions if words are available
    const extraCount = Math.min(5, words.length >= 4 ? words.length : 0);
    const vocabQs = shuffle(words)
      .slice(0, extraCount)
      .map((w) => {
        const others = shuffle(words.filter((o) => o.korean !== w.korean)).slice(0, 3);
        return {
          question: `Từ "${w.korean}" có nghĩa là gì?`,
          options: shuffle([w.meaning, ...others.map((o) => o.meaning)]),
          answer: w.meaning,
          explanation: `${w.korean} nghĩa là "${w.meaning}".`,
          vocabItem: w,
        };
      });

    return [...base, ...vocabQs];
  }, [quizzes, words, seed]);

  if (!questions.length) {
    return <div className="card">Chưa có câu hỏi trắc nghiệm cho bài này.</div>;
  }

  const finished = idx >= questions.length;
  const current = questions[idx];

  const handleChoose = (opt) => {
    if (picked !== null) return;
    setPicked(opt);
    if (opt === current.answer) {
      setScore((s) => s + 1);
    } else {
      setWrongLog((prev) => [...prev, `${current.question} (Chọn: ${opt} | Đúng: ${current.answer})`]);
      if (current.vocabItem && onWrongWord) {
        onWrongWord(current.vocabItem);
      }
    }
  };

  const handleSubmitSheet = async () => {
    setSubmitting(true);
    setSubmitMsg('');
    try {
      const res = await submitQuizToSheet({
        username: session.user.username,
        password: session.password,
        lessonTitle,
        score,
        total: questions.length,
        wrongDetails: wrongLog.length ? wrongLog.join(' ; ') : 'Đúng hết',
      });
      setSubmitMsg(`Đã nộp bài thành công lúc ${res.submittedAt}!`);
      if (onSubmitted) onSubmitted(score, questions.length);
    } catch (err) {
      setSubmitMsg('Lỗi nộp bài: ' + err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (finished) {
    const listeningQs = questions.filter((q) => q.audioText);
    return (
      <div className="card" style={{ textAlign: 'center', display: 'grid', gap: 14 }}>
        <h3 style={{ margin: 0 }}>Hoàn thành bài kiểm tra!</h3>
        <div style={{ fontSize: '2.2rem', fontWeight: 700, color: 'var(--primary)' }}>
          {score} / {questions.length} điểm
        </div>

        {wrongLog.length > 0 && (
          <div style={{ textAlign: 'left', background: '#FFF5F2', padding: 12, borderRadius: 12, fontSize: '0.9rem' }}>
            <strong>Các câu cần xem lại ({wrongLog.length}):</strong>
            <ul style={{ margin: '6px 0 0', paddingLeft: 18 }}>
              {wrongLog.map((w, i) => (
                <li key={i} style={{ marginBottom: 4 }}>{w}</li>
              ))}
            </ul>
          </div>
        )}

        {listeningQs.length > 0 && (
          <div style={{ textAlign: 'left', display: 'grid', gap: 8 }}>
            <button
              type="button"
              className="btn btn-soft"
              onClick={() => setShowTranscript((v) => !v)}
            >
              {showTranscript ? 'Ẩn Transcript phần Nghe' : `Xem lại Transcript phần Nghe (${listeningQs.length} câu)`}
            </button>
            {showTranscript && (
              <div style={{ display: 'grid', gap: 8, background: '#FAF8F5', padding: 12, borderRadius: 12 }}>
                {listeningQs.map((q, i) => (
                  <div key={i} style={{ paddingBottom: 8, borderBottom: i < listeningQs.length - 1 ? '1px solid var(--border-light)' : 'none', display: 'grid', gap: 4 }}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{q.question}</div>
                    <div className="kr" style={{ fontWeight: 700, color: 'var(--primary-dark)' }}>{q.audioText}</div>
                    {q.audioVi && <div style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>{q.audioVi}</div>}
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                      <span style={{ fontSize: '0.88rem', color: 'var(--success)', fontWeight: 600 }}>Đáp án: {q.answer}</span>
                      <AudioButton text={q.audioText} label="Nghe lại" />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'center', gap: 10, flexWrap: 'wrap' }}>
          <button
            type="button"
            className="btn btn-primary"
            disabled={submitting}
            onClick={handleSubmitSheet}
          >
            <Send size={18} /> {submitting ? 'Đang gửi...' : 'Nộp bài lên Google Sheet'}
          </button>
          <button
            type="button"
            className="btn btn-soft"
            onClick={() => {
              setIdx(0);
              setScore(0);
              setPicked(null);
              setWrongLog([]);
              setShowTranscript(false);
              setSubmitMsg('');
              setSeed((s) => s + 1);
            }}
          >
            <RefreshCw size={18} /> Làm lại
          </button>
        </div>

        {submitMsg && (
          <div style={{ fontWeight: 600, color: submitMsg.startsWith('Lỗi') ? 'var(--accent-alert)' : 'var(--success)' }}>
            {submitMsg}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="card" style={{ display: 'grid', gap: 14 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '0.92rem' }}>
        <span>Câu {idx + 1} / {questions.length}</span>
        <span>Điểm: {score}</span>
      </div>

      <div className="kr" style={{ fontSize: '1.12rem', fontWeight: 700 }}>
        {current.question}
      </div>

      {current.audioText && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            flexWrap: 'wrap',
            padding: '10px 12px',
            borderRadius: 12,
            background: 'var(--bg-soft)',
          }}
        >
          <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>Nghe băng:</span>
          <AudioButton text={current.audioText} label="Nghe bình thường" />
          <AudioButton text={current.audioText} rate={0.75} label="Nghe chậm" />
        </div>
      )}

      {current.image && (
        <div style={{ textAlign: 'center' }}>
          <img
            src={`./${current.image}`}
            alt="Minh họa câu hỏi"
            style={{
              maxWidth: '100%',
              maxHeight: 280,
              borderRadius: 12,
              border: '1.5px solid var(--border-light)',
              background: '#fff',
            }}
          />
        </div>
      )}

      {current.passage && (
        <div
          className="kr"
          style={{
            padding: '12px 14px',
            borderRadius: 12,
            background: '#FAF8F5',
            border: '1.5px solid var(--border-light)',
            fontSize: '1rem',
            lineHeight: 1.65,
            whiteSpace: 'pre-line',
          }}
        >
          {current.passage}
        </div>
      )}

      <div style={{ display: 'grid', gap: 8 }}>
        {current.options.map((opt) => {
          const isPicked = picked === opt;
          const isCorrect = opt === current.answer;
          let bg = 'var(--bg-soft)';
          let border = 'var(--border-light)';
          if (picked !== null) {
            if (isCorrect) {
              bg = '#E8F6EE';
              border = 'var(--success)';
            } else if (isPicked) {
              bg = '#FDECE8';
              border = 'var(--accent-alert)';
            }
          }
          return (
            <button
              key={opt}
              type="button"
              className="btn btn-soft kr"
              style={{
                justifyContent: 'flex-start',
                textAlign: 'left',
                height: 'auto',
                padding: '12px 14px',
                background: bg,
                borderColor: border,
              }}
              onClick={() => handleChoose(opt)}
            >
              {opt}
            </button>
          );
        })}
      </div>

      {picked !== null && (
        <div style={{ display: 'grid', gap: 10 }}>
          {current.audioText && (
            <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-light)', fontSize: '0.92rem' }}>
              <strong>Transcript (Lời băng đọc):</strong>
              <div className="kr" style={{ marginTop: 4, fontWeight: 700, color: 'var(--primary-dark)' }}>
                {current.audioText}
              </div>
              {current.audioVi && (
                <div style={{ marginTop: 2, color: 'var(--text-muted)' }}>{current.audioVi}</div>
              )}
            </div>
          )}
          {current.explanation && (
            <div style={{ padding: 12, borderRadius: 12, background: 'var(--bg-mint)', fontSize: '0.92rem' }}>
              <strong>Giải thích:</strong> {current.explanation}
            </div>
          )}
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => {
              setPicked(null);
              setIdx((i) => i + 1);
            }}
          >
            {idx + 1 >= questions.length ? 'Xem kết quả' : 'Câu tiếp theo'}
          </button>
        </div>
      )}
    </div>
  );
}
