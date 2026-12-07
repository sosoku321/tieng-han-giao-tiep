import { useMemo, useState } from 'react';
import AudioButton from '../components/AudioButton';
import TabBar from '../components/TabBar';
import FlashcardGame from '../games/FlashcardGame';
import MatchingGame from '../games/MatchingGame';
import QuizGame from '../games/QuizGame';
import ListeningGame from '../games/ListeningGame';
import SentenceGame from '../games/SentenceGame';

export default function PracticeHubPage({
  lessons,
  lessonDataMap,
  initialLessonId,
  onLessonChange,
  activeTab,
  onTabChange,
  getTabHref,
  session,
  learnedSet,
  reviewSet,
  onMarkLearned,
  onMarkReview,
  onQuizSubmitted,
}) {
  const [localLessonId, setLocalLessonId] = useState(initialLessonId || lessons[0]?.id);
  const [localMode, setLocalMode] = useState('flashcard');
  const selectedLessonId = initialLessonId || localLessonId;
  const mode = activeTab || localMode;
  const setMode = onTabChange || setLocalMode;

  const selectedMeta = lessons.find((l) => l.id === selectedLessonId) || lessons[0];
  const data = lessonDataMap[selectedLessonId];

  const mainWords = useMemo(() => {
    if (!data) return [];
    if (selectedLessonId === 'chapter_5') {
      // Pull main vocabulary from Chapters 1-4 for comprehensive review
      const pool = [];
      ['chapter_1', 'chapter_2', 'chapter_3', 'chapter_4'].forEach((id) => {
        const d = lessonDataMap[id];
        if (!d) return;
        (d.vocabulary || [])
          .filter((v) => !v.extra && v.source !== 'ai_supplement')
          .forEach((v) => pool.push(v));
      });
      return pool;
    }
    return (data.vocabulary || []).filter((v) => !v.extra && v.source !== 'ai_supplement');
  }, [data, selectedLessonId, lessonDataMap]);

  const sentences = useMemo(() => {
    if (!data) return [];
    const list = [];
    (data.grammar || []).forEach((g) => {
      (g.examples || []).forEach((ex) => list.push(ex));
    });
    (data.grammar_summary || []).forEach((g) => {
      (g.examples || []).forEach((ex) => list.push(ex));
    });
    (data.dialogue || []).forEach((d) => list.push({ korean: d.korean, vietnamese: d.vietnamese }));
    return list;
  }, [data]);

  const listeningQuizzes = useMemo(
    () => (data?.quizzes || []).filter((q) => q.audioText),
    [data]
  );

  const modes = useMemo(() => {
    if (selectedLessonId === 'mock_exam') {
      return [
        { id: 'quiz', label: 'Trắc nghiệm & Nộp bài' },
        { id: 'transcript', label: `Transcript phần Nghe (${listeningQuizzes.length})` },
      ];
    }
    const base = [
      { id: 'flashcard', label: 'Flashcard' },
      { id: 'matching', label: 'Ghép đôi' },
      { id: 'quiz', label: 'Trắc nghiệm & Nộp bài' },
      { id: 'listening', label: 'Nghe & Chọn' },
      { id: 'sentence', label: 'Ghép câu' },
    ];
    if (listeningQuizzes.length > 0) {
      base.push({ id: 'transcript', label: `Transcript Nghe (${listeningQuizzes.length})` });
    }
    return base;
  }, [selectedLessonId, listeningQuizzes.length]);

  const effectiveMode = modes.some((m) => m.id === mode) ? mode : modes[0].id;

  return (
    <div style={{ display: 'grid', gap: 14 }}>
      <div className="card" style={{ padding: '14px 16px' }}>
        <label style={{ display: 'block', fontWeight: 600, marginBottom: 6, fontSize: '0.92rem' }}>
          Chọn bài muốn ôn tập:
        </label>
        <select
          value={selectedLessonId}
          onChange={(e) => {
            const nextId = e.target.value;
            const nextMode = nextId === 'mock_exam' ? 'quiz' : mode;
            setLocalLessonId(nextId);
            if (onLessonChange) onLessonChange(nextId, nextMode);
          }}
          style={{
            width: '100%',
            minHeight: 44,
            padding: '8px 12px',
            borderRadius: 12,
            border: '1.5px solid var(--border-light)',
            fontSize: '1rem',
            fontFamily: 'inherit',
            background: '#FAF8F5',
          }}
        >
          {lessons.map((l) => (
            <option key={l.id} value={l.id}>
              {l.shortTitle}: {l.title}
            </option>
          ))}
        </select>
      </div>

      <TabBar
        tabs={modes}
        activeId={effectiveMode}
        onChange={setMode}
        getHref={getTabHref ? (mId) => getTabHref(selectedLessonId, mId) : undefined}
      />

      {!data ? (
        <div className="card">Đang tải dữ liệu bài học...</div>
      ) : (
        <>
          {effectiveMode === 'flashcard' && (
            <FlashcardGame
              key={selectedLessonId}
              words={mainWords}
              learnedSet={learnedSet}
              reviewSet={reviewSet}
              onMarkLearned={onMarkLearned}
              onMarkReview={onMarkReview}
            />
          )}
          {effectiveMode === 'matching' && <MatchingGame key={selectedLessonId} words={mainWords} />}
          {effectiveMode === 'quiz' && (
            <QuizGame
              key={selectedLessonId}
              lessonTitle={`${selectedMeta.shortTitle} - ${selectedMeta.title}`}
              quizzes={data.quizzes || []}
              words={mainWords}
              session={session}
              onWrongWord={onMarkReview}
              onSubmitted={(score, total) => onQuizSubmitted(selectedLessonId, score, total)}
            />
          )}
          {effectiveMode === 'listening' && (
            <ListeningGame key={selectedLessonId} words={mainWords} onWrongWord={onMarkReview} />
          )}
          {effectiveMode === 'sentence' && <SentenceGame key={selectedLessonId} sentences={sentences} />}
          {effectiveMode === 'transcript' && (
            <div style={{ display: 'grid', gap: 12 }}>
              <div className="card" style={{ background: 'var(--bg-soft)' }}>
                <div style={{ fontWeight: 700, color: 'var(--primary-dark)' }}>
                  Transcript phần Nghe — {selectedMeta.shortTitle}: {selectedMeta.title}
                </div>
                <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginTop: 4 }}>
                  Dùng để dò lại lời băng đọc, nghĩa tiếng Việt và nghe lại từng câu sau khi làm bài kiểm tra.
                </div>
              </div>
              {listeningQuizzes.length === 0 ? (
                <div className="card">Bài này chưa có câu hỏi Nghe.</div>
              ) : (
                listeningQuizzes.map((q, idx) => (
                  <div key={idx} className="card" style={{ display: 'grid', gap: 8 }}>
                    <div style={{ fontWeight: 700, fontSize: '0.95rem', color: 'var(--primary)' }}>
                      {q.question}
                    </div>
                    <div className="kr" style={{ fontSize: '1.12rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
                      {q.audioText}
                    </div>
                    {q.audioVi && (
                      <div style={{ fontSize: '0.92rem', color: 'var(--text-muted)' }}>
                        {q.audioVi}
                      </div>
                    )}
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginTop: 4 }}>
                      <span style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--success)' }}>
                        Đáp án đúng: {q.answer}
                      </span>
                      <div style={{ display: 'flex', gap: 8 }}>
                        <AudioButton text={q.audioText} label="Nghe bình thường" />
                        <AudioButton text={q.audioText} rate={0.75} label="Nghe chậm" />
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
