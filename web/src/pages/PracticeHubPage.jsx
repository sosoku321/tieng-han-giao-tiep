import { useMemo, useState } from 'react';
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

  const modes = [
    { id: 'flashcard', label: 'Flashcard' },
    { id: 'matching', label: 'Ghép đôi' },
    { id: 'quiz', label: 'Trắc nghiệm & Nộp bài' },
    { id: 'listening', label: 'Nghe & Chọn' },
    { id: 'sentence', label: 'Ghép câu' },
  ];

  return (
    <div style={{ display: 'grid', gap: 14 }}>
      <div className="card" style={{ padding: '14px 16px' }}>
        <label style={{ display: 'block', fontWeight: 600, marginBottom: 6, fontSize: '0.92rem' }}>
          Chọn bài muốn ôn tập:
        </label>
        <select
          value={selectedLessonId}
          onChange={(e) => {
            setLocalLessonId(e.target.value);
            if (onLessonChange) onLessonChange(e.target.value, mode);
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
        activeId={mode}
        onChange={setMode}
        getHref={getTabHref ? (mId) => getTabHref(selectedLessonId, mId) : undefined}
      />

      {!data ? (
        <div className="card">Đang tải dữ liệu bài học...</div>
      ) : (
        <>
          {mode === 'flashcard' && (
            <FlashcardGame
              words={mainWords}
              learnedSet={learnedSet}
              reviewSet={reviewSet}
              onMarkLearned={onMarkLearned}
              onMarkReview={onMarkReview}
            />
          )}
          {mode === 'matching' && <MatchingGame words={mainWords} />}
          {mode === 'quiz' && (
            <QuizGame
              lessonTitle={`${selectedMeta.shortTitle} - ${selectedMeta.title}`}
              quizzes={data.quizzes || []}
              words={mainWords}
              session={session}
              onWrongWord={onMarkReview}
              onSubmitted={(score, total) => onQuizSubmitted(selectedLessonId, score, total)}
            />
          )}
          {mode === 'listening' && (
            <ListeningGame words={mainWords} onWrongWord={onMarkReview} />
          )}
          {mode === 'sentence' && <SentenceGame sentences={sentences} />}
        </>
      )}
    </div>
  );
}
