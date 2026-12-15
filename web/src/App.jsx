import { useEffect, useMemo, useState } from 'react';
import {
  ArrowLeft,
  Bookmark,
  BookOpen,
  Gamepad2,
  Languages,
  LogOut,
  MessageCircle,
  PenLine,
} from 'lucide-react';
import courses from './config/courses.json';
import AuthPage from './pages/AuthPage';
import HangeulPage from './pages/HangeulPage';
import ChapterPage from './pages/ChapterPage';
import ReviewChapterPage from './pages/ReviewChapterPage';
import ExtensionPage from './pages/ExtensionPage';
import PracticeHubPage from './pages/PracticeHubPage';
import NotebookPage from './pages/NotebookPage';
import ChatPracticePage from './pages/ChatPracticePage';
import VocabCheckPage from './pages/VocabCheckPage';
import TranslateDrillPage from './pages/TranslateDrillPage';
import {
  clearSession,
  getSavedSession,
  saveSession,
  syncProgressToSheet,
} from './services/sheetApi';
import { buildHash, isPlainLeftClick, parseHash } from './services/router';

export default function App() {
  const course = courses[0];
  const [session, setSession] = useState(() => getSavedSession());
  const [fontScale, setFontScale] = useState(1);
  const [route, setRoute] = useState(() => parseHash());
  const [lessonDataMap, setLessonDataMap] = useState({});

  const nav = route.nav;
  const activeLessonId = route.lessonId;
  const activeTab = route.tab;

  const navigateTo = (nextNav, nextLessonId = null, nextTab = null, nextRoom = null) => {
    const targetHash = buildHash({
      nav: nextNav,
      lessonId: nextLessonId,
      tab: nextTab,
      room: nextRoom,
    });
    if (window.location.hash !== targetHash) {
      window.location.hash = targetHash;
    } else {
      setRoute({ nav: nextNav, lessonId: nextLessonId, tab: nextTab, room: nextRoom });
    }
  };

  // Sync with browser hash for both mobile Back button and middle-click new tab
  useEffect(() => {
    if (!window.location.hash) {
      window.history.replaceState(null, '', '#/lessons');
    }
    const onHashChange = () => {
      setRoute(parseHash());
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  // Load all 6 JSON files once so lessons, Chapter 5 review, and PracticeHub work seamlessly
  useEffect(() => {
    Promise.all(
      course.lessons.map((l) =>
        fetch(`./${l.dataFile}`)
          .then((r) => r.json())
          .then((d) => [l.id, d])
          .catch(() => [l.id, null])
      )
    ).then((entries) => {
      const map = {};
      entries.forEach(([id, data]) => {
        if (data) map[id] = data;
      });
      setLessonDataMap(map);
    });
  }, [course.lessons]);

  useEffect(() => {
    document.documentElement.style.setProperty('--font-scale', String(fontScale));
  }, [fontScale]);

  const progress = session?.progress || {
    completedLessons: [],
    learnedWords: [],
    reviewNotebook: [],
    quizScores: {},
  };

  const learnedSet = useMemo(() => new Set(progress.learnedWords || []), [progress.learnedWords]);
  const notebookItems = progress.reviewNotebook || [];
  const reviewSet = useMemo(() => new Set(notebookItems.map((i) => i.korean)), [notebookItems]);

  const updateProgress = (updater) => {
    setSession((prev) => {
      if (!prev) return prev;
      const nextProgress = updater(prev.progress || {});
      const nextSession = { ...prev, progress: nextProgress };
      saveSession(nextSession);
      syncProgressToSheet({
        username: prev.user.username,
        password: prev.password,
        progress: nextProgress,
      }).catch(() => {});
      return nextSession;
    });
  };

  const toggleReviewWord = (item) => {
    updateProgress((p) => {
      const list = p.reviewNotebook || [];
      const exists = list.some((w) => w.korean === item.korean);
      const nextList = exists
        ? list.filter((w) => w.korean !== item.korean)
        : [...list, { korean: item.korean, meaning: item.meaning }];
      return { ...p, reviewNotebook: nextList };
    });
  };

  const addReviewWord = (item) => {
    updateProgress((p) => {
      const list = p.reviewNotebook || [];
      if (list.some((w) => w.korean === item.korean)) return p;
      return { ...p, reviewNotebook: [...list, { korean: item.korean, meaning: item.meaning }] };
    });
  };

  const markLearnedAndRemove = (item) => {
    updateProgress((p) => {
      const learned = Array.from(new Set([...(p.learnedWords || []), item.korean]));
      const notebook = (p.reviewNotebook || []).filter((w) => w.korean !== item.korean);
      return { ...p, learnedWords: learned, reviewNotebook: notebook };
    });
  };

  const removeNotebookItem = (korean) => {
    updateProgress((p) => ({
      ...p,
      reviewNotebook: (p.reviewNotebook || []).filter((w) => w.korean !== korean),
    }));
  };

  const markQuizSubmitted = (lessonId, score, total) => {
    updateProgress((p) => ({
      ...p,
      completedLessons: Array.from(new Set([...(p.completedLessons || []), lessonId])),
      quizScores: { ...(p.quizScores || {}), [lessonId]: `${score}/${total}` },
    }));
  };

  const combinedReviewVocab = useMemo(() => {
    const pool = [];
    ['chapter_1', 'chapter_2', 'chapter_3', 'chapter_4'].forEach((id) => {
      const d = lessonDataMap[id];
      if (!d) return;
      (d.vocabulary || [])
        .filter((v) => !v.extra && v.source !== 'ai_supplement')
        .forEach((v) => pool.push(v));
    });
    return pool;
  }, [lessonDataMap]);

  if (!session) {
    return (
      <AuthPage
        onAuthSuccess={(newSession) => {
          saveSession(newSession);
          setSession(newSession);
        }}
      />
    );
  }

  const activeMeta = course.lessons.find((l) => l.id === activeLessonId);
  const activeData = activeLessonId ? lessonDataMap[activeLessonId] : null;

  return (
    <>
      <header
        style={{
          background: 'var(--primary)',
          color: '#FAF8F5',
          padding: '12px 16px',
          position: 'sticky',
          top: 0,
          zIndex: 20,
        }}
      >
        <div
          style={{
            maxWidth: 820,
            margin: '0 auto',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            gap: 8,
          }}
        >
          <div style={{ minWidth: 0 }}>
            <div style={{ fontWeight: 700, fontSize: '1rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {session.user.fullName}
            </div>
            <div style={{ fontSize: '0.78rem', opacity: 0.85 }}>
              Lớp: {session.user.classCode} · Đã thuộc: {learnedSet.size} từ
            </div>
          </div>

          <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
            <a
              href={buildHash({ nav: 'vocab-check' })}
              className="btn"
              onClick={(e) => {
                if (isPlainLeftClick(e)) {
                  e.preventDefault();
                  navigateTo('vocab-check');
                }
              }}
              style={{
                minHeight: 36,
                padding: '4px 10px',
                background: nav === 'vocab-check' ? '#fff' : 'rgba(255,255,255,0.16)',
                color: nav === 'vocab-check' ? 'var(--primary)' : '#fff',
                fontSize: '0.82rem',
                whiteSpace: 'nowrap',
              }}
              title="Kiểm tra từ vựng trực tiếp"
            >
              <PenLine size={17} />
              <span className="header-vocab-label">KT từ vựng</span>
            </a>
            <button
              type="button"
              className="btn"
              style={{ minHeight: 36, padding: '4px 10px', background: 'rgba(255,255,255,0.16)', color: '#fff', fontSize: '0.85rem' }}
              onClick={() => setFontScale((s) => Math.max(0.9, Number((s - 0.1).toFixed(1))))}
            >
              A-
            </button>
            <button
              type="button"
              className="btn"
              style={{ minHeight: 36, padding: '4px 10px', background: 'rgba(255,255,255,0.16)', color: '#fff', fontSize: '0.85rem' }}
              onClick={() => setFontScale((s) => Math.min(1.3, Number((s + 0.1).toFixed(1))))}
            >
              A+
            </button>
            <button
              type="button"
              className="btn"
              style={{ minHeight: 36, padding: '4px 10px', background: 'rgba(255,255,255,0.16)', color: '#fff' }}
              onClick={() => {
                clearSession();
                setSession(null);
              }}
              title="Đăng xuất"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </header>

      <main className="container">
        {nav === 'lessons' && !activeLessonId && (
          <div style={{ display: 'grid', gap: 12 }}>
            <div className="card" style={{ background: 'var(--bg-soft)' }}>
              <h2 style={{ margin: 0, fontSize: '1.2rem', color: 'var(--primary-dark)' }}>{course.title}</h2>
              <p style={{ margin: '4px 0 0', fontSize: '0.92rem', color: 'var(--text-muted)' }}>
                Chọn bài học bên dưới để xem từ vựng, ngữ pháp và hội thoại.
              </p>
            </div>

            {course.lessons.map((lesson) => {
              const quizScore = progress.quizScores?.[lesson.id];
              const lessonHref =
                lesson.type === 'mock_exam'
                  ? buildHash({ nav: 'practice', lessonId: lesson.id, tab: 'quiz' })
                  : buildHash({ nav: 'lessons', lessonId: lesson.id });
              return (
                <a
                  key={lesson.id}
                  href={lessonHref}
                  className="card"
                  style={{
                    textAlign: 'left',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: 10,
                    background: lesson.type === 'extension' ? '#FFF9EE' : undefined,
                    borderColor: lesson.type === 'extension' ? 'var(--accent-warm)' : undefined,
                  }}
                  onClick={(e) => {
                    if (isPlainLeftClick(e)) {
                      e.preventDefault();
                      if (lesson.type === 'mock_exam') {
                        navigateTo('practice', lesson.id, 'quiz');
                      } else {
                        navigateTo('lessons', lesson.id);
                      }
                    }
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontSize: '0.82rem',
                        fontWeight: 700,
                        color: lesson.type === 'extension' ? '#B57414' : 'var(--primary)',
                      }}
                    >
                      {lesson.shortTitle} · {lesson.sessions}
                    </div>
                    <div className="kr" style={{ fontSize: '1.08rem', fontWeight: 700, marginTop: 2 }}>
                      {lesson.title}
                    </div>
                  </div>
                  {quizScore && (
                    <span
                      style={{
                        fontSize: '0.82rem',
                        fontWeight: 700,
                        padding: '4px 10px',
                        borderRadius: 99,
                        background: '#E8F6EE',
                        color: 'var(--success)',
                        flexShrink: 0,
                      }}
                    >
                      {quizScore}
                    </span>
                  )}
                </a>
              );
            })}
          </div>
        )}

        {nav === 'lessons' && activeLessonId && (
          <div>
            <a
              href={buildHash({ nav: 'lessons' })}
              className="btn btn-soft"
              style={{ marginBottom: 12 }}
              onClick={(e) => {
                if (isPlainLeftClick(e)) {
                  e.preventDefault();
                  navigateTo('lessons', null);
                }
              }}
            >
              <ArrowLeft size={18} /> Danh sách bài học
            </a>

            {!activeData ? (
              <div className="card">Đang tải bài học...</div>
            ) : activeMeta?.type === 'hangeul' ? (
              <HangeulPage
                data={activeData}
                reviewSet={reviewSet}
                onToggleReview={toggleReviewWord}
                practiceHref={buildHash({ nav: 'practice', lessonId: activeLessonId })}
                onOpenPractice={() => navigateTo('practice', activeLessonId)}
                activeTab={activeTab}
                onTabChange={(t) => navigateTo('lessons', activeLessonId, t)}
                getTabHref={(t) => buildHash({ nav: 'lessons', lessonId: activeLessonId, tab: t })}
              />
            ) : activeMeta?.type === 'review' ? (
              <ReviewChapterPage
                data={activeData}
                combinedVocab={combinedReviewVocab}
                reviewSet={reviewSet}
                onToggleReview={toggleReviewWord}
                practiceHref={buildHash({ nav: 'practice', lessonId: activeLessonId })}
                onOpenPractice={() => navigateTo('practice', activeLessonId)}
                activeTab={activeTab}
                onTabChange={(t) => navigateTo('lessons', activeLessonId, t)}
                getTabHref={(t) => buildHash({ nav: 'lessons', lessonId: activeLessonId, tab: t })}
              />
            ) : activeMeta?.type === 'extension' ? (
              <ExtensionPage
                data={activeData}
                reviewSet={reviewSet}
                onToggleReview={toggleReviewWord}
                practiceHref={buildHash({ nav: 'practice', lessonId: activeLessonId })}
                onOpenPractice={() => navigateTo('practice', activeLessonId)}
                activeTab={activeTab}
                onTabChange={(t) => navigateTo('lessons', activeLessonId, t)}
                getTabHref={(t) => buildHash({ nav: 'lessons', lessonId: activeLessonId, tab: t })}
              />
            ) : activeMeta?.type === 'mock_exam' ? (
              <PracticeHubPage
                lessons={course.lessons}
                lessonDataMap={lessonDataMap}
                initialLessonId={activeLessonId}
                onLessonChange={(lId, mId) => navigateTo('practice', lId, mId)}
                activeTab={activeTab || 'quiz'}
                onTabChange={(mId) => navigateTo('practice', activeLessonId, mId)}
                getTabHref={(lId, mId) => buildHash({ nav: 'practice', lessonId: lId, tab: mId })}
                session={session}
                learnedSet={learnedSet}
                reviewSet={reviewSet}
                onMarkLearned={markLearnedAndRemove}
                onMarkReview={addReviewWord}
                onQuizSubmitted={recordQuizScore}
              />
            ) : (
              <ChapterPage
                data={activeData}
                reviewSet={reviewSet}
                onToggleReview={toggleReviewWord}
                practiceHref={buildHash({ nav: 'practice', lessonId: activeLessonId })}
                onOpenPractice={() => navigateTo('practice', activeLessonId)}
                activeTab={activeTab}
                onTabChange={(t) => navigateTo('lessons', activeLessonId, t)}
                getTabHref={(t) => buildHash({ nav: 'lessons', lessonId: activeLessonId, tab: t })}
              />
            )}
          </div>
        )}

        {nav === 'practice' && (
          <PracticeHubPage
            lessons={course.lessons}
            lessonDataMap={lessonDataMap}
            initialLessonId={activeLessonId || course.lessons[0].id}
            onLessonChange={(lId, mId) => navigateTo('practice', lId, mId)}
            activeTab={activeTab}
            onTabChange={(mId) => navigateTo('practice', activeLessonId || course.lessons[0].id, mId)}
            getTabHref={(lId, mId) => buildHash({ nav: 'practice', lessonId: lId, tab: mId })}
            session={session}
            learnedSet={learnedSet}
            reviewSet={reviewSet}
            onMarkLearned={markLearnedAndRemove}
            onMarkReview={addReviewWord}
            onQuizSubmitted={markQuizSubmitted}
          />
        )}

        {nav === 'chat' && (
          <ChatPracticePage
            aiEnabled={session.aiEnabled}
            lessonDataMap={lessonDataMap}
            activeTab={activeTab}
            onTabChange={(t) => navigateTo('chat', null, t)}
            getTabHref={(t) => buildHash({ nav: 'chat', tab: t })}
          />
        )}

        {nav === 'translate' && (
          <TranslateDrillPage
            lessonDataMap={lessonDataMap}
            aiEnabled={session.aiEnabled}
            reviewSet={reviewSet}
            onToggleReview={toggleReviewWord}
          />
        )}

        {nav === 'notebook' && (
          <NotebookPage
            notebookItems={notebookItems}
            learnedSet={learnedSet}
            reviewSet={reviewSet}
            onRemoveItem={removeNotebookItem}
            onMarkLearnedAndRemove={markLearnedAndRemove}
          />
        )}

        <div style={{ display: nav === 'vocab-check' ? 'block' : 'none' }}>
          <VocabCheckPage
            session={session}
            initialRoomCode={route.room || ''}
            isActive={nav === 'vocab-check'}
          />
        </div>
      </main>

      <nav
        style={{
          position: 'fixed',
          bottom: 0,
          left: 0,
          right: 0,
          background: '#fff',
          borderTop: '1px solid var(--border-light)',
          display: 'grid',
          gridTemplateColumns: 'repeat(5, 1fr)',
          zIndex: 20,
        }}
      >
        {[
          { id: 'lessons', label: 'Bài học', icon: BookOpen },
          { id: 'practice', label: 'Luyện tập', icon: Gamepad2 },
          { id: 'translate', label: 'Dịch câu', icon: Languages },
          { id: 'chat', label: 'Giao tiếp', icon: MessageCircle },
          { id: 'notebook', label: `Sổ tay (${notebookItems.length})`, icon: Bookmark },
        ].map((item) => {
          const Icon = item.icon;
          const active = nav === item.id;
          const targetLesson = item.id === 'lessons' ? null : activeLessonId;
          const href = buildHash({ nav: item.id, lessonId: targetLesson });
          return (
            <a
              key={item.id}
              href={href}
              onClick={(e) => {
                if (isPlainLeftClick(e)) {
                  e.preventDefault();
                  navigateTo(item.id, targetLesson);
                }
              }}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '8px 4px',
                gap: 3,
                color: active ? 'var(--primary)' : 'var(--text-muted)',
                fontWeight: active ? 700 : 500,
                fontSize: '0.78rem',
              }}
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </a>
          );
        })}
      </nav>
    </>
  );
}
