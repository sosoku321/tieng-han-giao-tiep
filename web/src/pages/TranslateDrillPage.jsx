import { useEffect, useMemo, useState } from 'react';
import {
  AlertTriangle,
  Bookmark,
  BookmarkCheck,
  ChevronDown,
  ChevronUp,
  Eye,
  ArrowRight,
  Shuffle,
  Sparkles,
} from 'lucide-react';
import AudioButton from '../components/AudioButton';
import { generateSentenceDrill } from '../services/sheetApi';
import {
  BASE_ENDING_IDS,
  CHAPTER_GROUPS,
  VOCAB_SCOPES,
  detectMismatch,
  filterAndRankSentences,
  getCumulativeVocab,
  normalizeAiDrill,
  shuffleSentences,
} from '../services/translateDrillLogic';

export default function TranslateDrillPage({
  lessonDataMap,
  aiEnabled,
  reviewSet,
  onToggleReview,
}) {
  const [drillData, setDrillData] = useState(null);
  const [loadError, setLoadError] = useState('');

  // Filters
  const [selectedGrammarIds, setSelectedGrammarIds] = useState([
    'ch1_s_mnikka',
    'ch1_s_mnida',
    'ch1_imnida',
  ]);
  const [vocabScopeOrder, setVocabScopeOrder] = useState(1);
  const [allowExtraVocab, setAllowExtraVocab] = useState(false);
  const [filtersOpen, setFiltersOpen] = useState(true);

  // Practice state
  const [pool, setPool] = useState([]);
  const [cursor, setCursor] = useState(0);
  const [aiSentence, setAiSentence] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiError, setAiError] = useState('');
  const [recentAiVietnamese, setRecentAiVietnamese] = useState([]);

  const [draftKorean, setDraftKorean] = useState('');
  const [revealed, setRevealed] = useState(false);
  const [viewedIds, setViewedIds] = useState(() => new Set());

  useEffect(() => {
    fetch('./data/data_08_translate_drill.json')
      .then((r) => {
        if (!r.ok) throw new Error('Không thể tải dữ liệu luyện dịch.');
        return r.json();
      })
      .then((d) => setDrillData(d))
      .catch((err) => setLoadError(err.message || 'Lỗi tải dữ liệu.'));
  }, []);

  const grammars = drillData?.grammars || [];
  const allSentences = drillData?.sentences || [];

  const grammarMap = useMemo(() => {
    const map = {};
    grammars.forEach((g) => {
      map[g.id] = g;
    });
    return map;
  }, [grammars]);

  const filteredSentences = useMemo(
    () =>
      filterAndRankSentences({
        sentences: allSentences,
        selectedGrammarIds,
        vocabScopeOrder,
        allowExtraVocab,
      }),
    [allSentences, selectedGrammarIds, vocabScopeOrder, allowExtraVocab]
  );

  // Sync pool whenever filter result changes
  useEffect(() => {
    setPool(filteredSentences);
    setCursor(0);
    setAiSentence(null);
    setAiError('');
    setRevealed(false);
    setDraftKorean('');
  }, [filteredSentences]);

  const mismatch = useMemo(
    () =>
      detectMismatch({
        grammars,
        sentences: allSentences,
        selectedGrammarIds,
        vocabScopeOrder,
        allowExtraVocab,
      }),
    [grammars, allSentences, selectedGrammarIds, vocabScopeOrder, allowExtraVocab]
  );

  const currentSentence = aiSentence || pool[cursor] || null;

  const markCurrentViewed = (sentence) => {
    if (!sentence?.id) return;
    setViewedIds((prev) => {
      if (prev.has(sentence.id)) return prev;
      const next = new Set(prev);
      next.add(sentence.id);
      return next;
    });
  };

  const handleReveal = () => {
    setRevealed(true);
    markCurrentViewed(currentSentence);
  };

  const handleNext = () => {
    setAiSentence(null);
    setAiError('');
    setRevealed(false);
    setDraftKorean('');
    if (pool.length === 0) return;
    setCursor((prev) => (prev + 1) % pool.length);
  };

  const handleShuffle = () => {
    setAiSentence(null);
    setAiError('');
    setRevealed(false);
    setDraftKorean('');
    if (pool.length <= 1) return;
    const shuffled = shuffleSentences(pool, currentSentence?.id);
    setPool(shuffled);
    setCursor(0);
  };

  const handleGenerateAi = async () => {
    if (!selectedGrammarIds.length || aiLoading) return;
    setAiLoading(true);
    setAiError('');
    try {
      const selectedGrammars = selectedGrammarIds
        .map((id) => grammarMap[id])
        .filter(Boolean)
        .map((g) => ({ id: g.id, pattern: g.pattern, meaning: g.meaning }));

      const vocabList = getCumulativeVocab(lessonDataMap, vocabScopeOrder);
      const res = await generateSentenceDrill({
        grammars: selectedGrammars,
        vocabList,
        allowExtraVocab,
        recentVietnamese: recentAiVietnamese,
      });

      const normalized = normalizeAiDrill(res.drill);
      if (!normalized) {
        throw new Error('Dữ liệu AI trả về chưa hợp lệ.');
      }
      setAiSentence(normalized);
      setRecentAiVietnamese((prev) => [...prev.slice(-7), normalized.vietnamese]);
      setRevealed(false);
      setDraftKorean('');
    } catch (err) {
      setAiError(err.message || 'Không thể tạo câu bằng AI lúc này.');
    } finally {
      setAiLoading(false);
    }
  };

  const toggleGrammar = (id) => {
    setSelectedGrammarIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const toggleChapterGroup = (chapterId) => {
    const groupIds = grammars
      .filter((g) => g.chapterId === chapterId)
      .map((g) => g.id);
    if (!groupIds.length) return;
    const allSelected = groupIds.every((id) => selectedGrammarIds.includes(id));
    if (allSelected) {
      setSelectedGrammarIds((prev) => prev.filter((id) => !groupIds.includes(id)));
    } else {
      setSelectedGrammarIds((prev) => Array.from(new Set([...prev, ...groupIds])));
    }
  };

  const appliedGrammarLabels = useMemo(() => {
    if (!currentSentence) return [];
    if (Array.isArray(currentSentence.grammarPatterns) && currentSentence.grammarPatterns.length) {
      return currentSentence.grammarPatterns;
    }
    return (currentSentence.grammarIds || [])
      .map((id) => grammarMap[id]?.pattern)
      .filter(Boolean);
  }, [currentSentence, grammarMap]);

  if (loadError) {
    return (
      <div className="card" style={{ color: '#B42318' }}>
        {loadError}
      </div>
    );
  }

  if (!drillData) {
    return <div className="card">Đang tải dữ liệu luyện dịch câu...</div>;
  }

  return (
    <div style={{ display: 'grid', gap: 12 }}>
      {/* Header & Filter Toggle */}
      <div className="card" style={{ background: 'var(--bg-soft)' }}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            gap: 8,
          }}
        >
          <div>
            <h2 style={{ margin: 0, fontSize: '1.15rem', color: 'var(--primary-dark)' }}>
              Luyện phản xạ dịch câu (Việt → Hàn)
            </h2>
            <p style={{ margin: '4px 0 0', fontSize: '0.86rem', color: 'var(--text-muted)' }}>
              Đã chọn {selectedGrammarIds.length}/20 ngữ pháp ·{' '}
              {VOCAB_SCOPES.find((s) => s.order === vocabScopeOrder)?.label}
              {allowExtraVocab ? ' · Có từ mới ngoài bài' : ''}
            </p>
          </div>
          <button
            type="button"
            className="btn btn-soft"
            style={{ minHeight: 36, padding: '6px 10px', fontSize: '0.84rem', whiteSpace: 'nowrap' }}
            onClick={() => setFiltersOpen((o) => !o)}
          >
            {filtersOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
            <span>{filtersOpen ? 'Thu gọn lọc' : 'Mở bộ lọc'}</span>
          </button>
        </div>

        {filtersOpen && (
          <div style={{ marginTop: 14, display: 'grid', gap: 14, borderTop: '1px solid var(--border-light)', paddingTop: 12 }}>
            {/* Vocab Scope */}
            <div>
              <div style={{ fontWeight: 700, fontSize: '0.9rem', marginBottom: 6 }}>
                1. Phạm vi từ vựng (tích lũy theo bài, gồm cả từ mở rộng)
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                {VOCAB_SCOPES.map((scope) => {
                  const active = vocabScopeOrder === scope.order;
                  return (
                    <button
                      key={scope.order}
                      type="button"
                      className={`btn ${active ? 'btn-primary' : 'btn-soft'}`}
                      style={{ minHeight: 36, padding: '5px 10px', fontSize: '0.84rem' }}
                      onClick={() => setVocabScopeOrder(scope.order)}
                    >
                      {scope.label}
                    </button>
                  );
                })}
              </div>

              <label
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                  marginTop: 10,
                  fontSize: '0.88rem',
                  cursor: 'pointer',
                }}
              >
                <input
                  type="checkbox"
                  checked={allowExtraVocab}
                  onChange={(e) => setAllowExtraVocab(e.target.checked)}
                  style={{ width: 17, height: 17 }}
                />
                <span>
                  Cho phép từ vựng sơ cấp ngoài bài{' '}
                  <span style={{ color: 'var(--text-muted)' }}>
                    (hiển thị mục Từ mới gợi ý ở dạng nguyên thể)
                  </span>
                </span>
              </label>
            </div>

            {/* Grammar Multi-select */}
            <div>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: 8,
                  marginBottom: 8,
                  flexWrap: 'wrap',
                }}
              >
                <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>
                  2. Ngữ pháp áp dụng (chọn 1 hoặc nhiều để trộn)
                </span>
                <div style={{ display: 'flex', gap: 6 }}>
                  <button
                    type="button"
                    className="btn btn-soft"
                    style={{ minHeight: 30, padding: '3px 9px', fontSize: '0.78rem' }}
                    onClick={() => setSelectedGrammarIds(grammars.map((g) => g.id))}
                  >
                    Chọn tất cả
                  </button>
                  <button
                    type="button"
                    className="btn btn-soft"
                    style={{ minHeight: 30, padding: '3px 9px', fontSize: '0.78rem' }}
                    onClick={() => setSelectedGrammarIds([])}
                  >
                    Bỏ chọn
                  </button>
                </div>
              </div>

              <div style={{ display: 'grid', gap: 10 }}>
                {CHAPTER_GROUPS.map((group) => {
                  const items = grammars.filter((g) => g.chapterId === group.chapterId);
                  if (!items.length) return null;
                  const allGroupSelected = items.every((g) => selectedGrammarIds.includes(g.id));
                  return (
                    <div key={group.chapterId}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 5 }}>
                        <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--primary)' }}>
                          {group.label}
                        </span>
                        <button
                          type="button"
                          onClick={() => toggleChapterGroup(group.chapterId)}
                          style={{
                            border: 'none',
                            background: 'transparent',
                            color: 'var(--text-muted)',
                            fontSize: '0.76rem',
                            cursor: 'pointer',
                            textDecoration: 'underline',
                            padding: 0,
                          }}
                        >
                          {allGroupSelected ? 'Bỏ nhóm này' : 'Chọn cả nhóm'}
                        </button>
                      </div>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                        {items.map((g) => {
                          const checked = selectedGrammarIds.includes(g.id);
                          return (
                            <button
                              key={g.id}
                              type="button"
                              onClick={() => toggleGrammar(g.id)}
                              className={`btn ${checked ? 'btn-primary' : 'btn-soft'}`}
                              style={{
                                minHeight: 34,
                                padding: '4px 10px',
                                fontSize: '0.82rem',
                                fontWeight: checked ? 700 : 500,
                              }}
                              title={g.meaning}
                            >
                              {g.pattern}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Empty Grammar Selection */}
      {selectedGrammarIds.length === 0 && (
        <div className="card" style={{ textAlign: 'center', color: 'var(--text-muted)' }}>
          Hãy chọn ít nhất 1 mẫu ngữ pháp ở bộ lọc phía trên để bắt đầu luyện tập.
        </div>
      )}

      {/* Mismatch Alert */}
      {mismatch.hasMismatch && (
        <div
          className="card"
          style={{
            background: '#FFF9EE',
            borderColor: 'var(--accent-warm)',
            display: 'grid',
            gap: 10,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'flex-start', gap: 8 }}>
            <AlertTriangle size={20} color="#B57414" style={{ flexShrink: 0, marginTop: 2 }} />
            <div style={{ fontSize: '0.9rem' }}>
              {mismatch.missingEnding ? (
                <>
                  <strong>Chưa có đuôi câu kết thúc:</strong> Ngữ pháp bạn chọn (trợ từ / cấu trúc
                  bổ trợ) cần đi kèm ít nhất 1 đuôi câu như{' '}
                  <strong>-(스)ㅂ니다</strong>, <strong>-(스)ㅂ니까?</strong> hoặc{' '}
                  <strong>입니다</strong> để tạo thành câu hoàn chỉnh.
                </>
              ) : (
                <>
                  <strong>Chưa đủ câu phù hợp với bộ lọc hiện tại:</strong> Ngữ pháp bạn chọn thường
                  cần từ vựng từ <strong>{mismatch.requiredLabel}</strong> trở lên (hoặc cần thêm từ
                  vựng sơ cấp ngoài bài).
                </>
              )}
            </div>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {mismatch.missingEnding && mismatch.canFixByAddBaseEndings && (
              <button
                type="button"
                className="btn btn-primary"
                style={{ minHeight: 38, fontSize: '0.85rem' }}
                onClick={() =>
                  setSelectedGrammarIds((prev) => Array.from(new Set([...prev, ...BASE_ENDING_IDS])))
                }
              >
                Thêm đuôi câu cơ bản (Chương 1)
              </button>
            )}
            {mismatch.canFixByExpandScope && (
              <button
                type="button"
                className="btn btn-primary"
                style={{ minHeight: 38, fontSize: '0.85rem' }}
                onClick={() => setVocabScopeOrder(mismatch.requiredVocabOrder)}
              >
                Mở rộng từ vựng lên {mismatch.requiredLabel}
              </button>
            )}
            {mismatch.canFixByExtraVocab && (
              <button
                type="button"
                className="btn btn-soft"
                style={{ minHeight: 38, fontSize: '0.85rem', borderColor: 'var(--accent-warm)' }}
                onClick={() => setAllowExtraVocab(true)}
              >
                Tự bật Từ mới sơ cấp ngoài bài
              </button>
            )}
          </div>
        </div>
      )}

      {/* Main Practice Card */}
      {selectedGrammarIds.length > 0 && currentSentence && (
        <div className="card" style={{ display: 'grid', gap: 14 }}>
          {/* Status Row */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 8,
              flexWrap: 'wrap',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span style={{ fontSize: '0.84rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                Đã xem: {viewedIds.size} câu
              </span>
              {currentSentence.isAiGenerated && (
                <span
                  style={{
                    fontSize: '0.76rem',
                    fontWeight: 700,
                    padding: '2px 8px',
                    borderRadius: 999,
                    background: '#EEF4FF',
                    color: '#1D4ED8',
                  }}
                >
                  ✨ Câu do AI tạo
                </span>
              )}
            </div>

            <button
              type="button"
              className="btn btn-soft"
              style={{ minHeight: 34, padding: '4px 10px', fontSize: '0.82rem' }}
              onClick={handleShuffle}
              disabled={pool.length <= 1}
              title="Xáo trộn ngẫu nhiên danh sách câu"
            >
              <Shuffle size={15} />
              <span>Xáo trộn ngẫu nhiên</span>
            </button>
          </div>

          {/* Vietnamese Prompt */}
          <div
            style={{
              padding: '16px 14px',
              borderRadius: 12,
              background: 'var(--bg-soft)',
              border: '1px solid var(--border-light)',
            }}
          >
            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: 4 }}>
              Hãy tự suy nghĩ câu tiếng Hàn cho câu sau:
            </div>
            <div style={{ fontSize: '1.22rem', fontWeight: 700, lineHeight: 1.45 }}>
              {currentSentence.vietnamese}
            </div>
          </div>

          {/* Extra Vocab Hints (outside selected chapters) */}
          {currentSentence.extraVocab?.length > 0 && (
            <div
              style={{
                padding: '10px 12px',
                borderRadius: 10,
                background: '#FFFDF7',
                border: '1px solid #F3E2B3',
              }}
            >
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#9A630E', marginBottom: 8 }}>
                Từ mới gợi ý (dạng nguyên thể):
              </div>
              <div style={{ display: 'grid', gap: 6 }}>
                {currentSentence.extraVocab.map((w) => {
                  const saved = reviewSet?.has(w.korean);
                  return (
                    <div
                      key={w.korean}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: 8,
                        flexWrap: 'wrap',
                      }}
                    >
                      <div style={{ fontSize: '0.92rem' }}>
                        <span className="kr" style={{ fontWeight: 700 }}>
                          {w.korean}
                        </span>{' '}
                        <span style={{ color: 'var(--text-muted)' }}>— {w.meaning}</span>
                      </div>
                      <button
                        type="button"
                        className="btn btn-soft"
                        style={{ minHeight: 30, padding: '3px 9px', fontSize: '0.78rem' }}
                        onClick={() => onToggleReview?.({ korean: w.korean, meaning: w.meaning })}
                      >
                        {saved ? <BookmarkCheck size={14} color="var(--primary)" /> : <Bookmark size={14} />}
                        <span>{saved ? 'Đã lưu' : 'Lưu vào Sổ tay'}</span>
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Optional Korean Draft Input */}
          <div>
            <textarea
              rows={2}
              value={draftKorean}
              onChange={(e) => setDraftKorean(e.target.value)}
              placeholder="Ô gõ nháp tiếng Hàn (không bắt buộc — dùng để tự đối chiếu với đáp án)..."
              className="kr"
              style={{
                width: '100%',
                padding: '10px 12px',
                borderRadius: 10,
                border: '1px solid var(--border-light)',
                fontSize: '1rem',
                resize: 'vertical',
                boxSizing: 'border-box',
              }}
            />
          </div>

          {/* Primary Controls */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {!revealed && (
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleReveal}
                style={{ flex: '1 1 160px' }}
              >
                <Eye size={18} />
                <span>Xem kết quả</span>
              </button>
            )}
            <button
              type="button"
              className={`btn ${revealed ? 'btn-primary' : 'btn-soft'}`}
              onClick={handleNext}
              disabled={pool.length === 0}
              style={{ flex: '1 1 140px' }}
            >
              <span>Câu tiếp theo</span>
              <ArrowRight size={18} />
            </button>
            {aiEnabled && (
              <button
                type="button"
                className="btn btn-soft"
                onClick={handleGenerateAi}
                disabled={aiLoading}
                style={{ flex: '1 1 170px' }}
              >
                <Sparkles size={17} color="#1D4ED8" />
                <span>{aiLoading ? 'Đang tạo câu AI...' : 'Tạo câu mới (AI)'}</span>
              </button>
            )}
          </div>

          {aiError && (
            <div style={{ fontSize: '0.86rem', color: '#B42318' }}>{aiError}</div>
          )}

          {/* Answer Reveal Section */}
          {revealed && (
            <div
              style={{
                marginTop: 4,
                padding: 14,
                borderRadius: 12,
                background: '#F4FBF7',
                border: '1px solid #B7E4C7',
                display: 'grid',
                gap: 10,
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: 10,
                }}
              >
                <div>
                  <div style={{ fontSize: '0.78rem', color: '#1B6B42', fontWeight: 700 }}>
                    Đáp án tiếng Hàn:
                  </div>
                  <div className="kr" style={{ fontSize: '1.25rem', fontWeight: 700, marginTop: 2 }}>
                    {currentSentence.korean}
                  </div>
                </div>
                <AudioButton text={currentSentence.korean} label="Nghe" />
              </div>

              {appliedGrammarLabels.length > 0 && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, alignItems: 'center' }}>
                  <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>
                    Ngữ pháp áp dụng:
                  </span>
                  {appliedGrammarLabels.map((label) => (
                    <span
                      key={label}
                      style={{
                        fontSize: '0.78rem',
                        fontWeight: 600,
                        padding: '2px 8px',
                        borderRadius: 999,
                        background: '#fff',
                        border: '1px solid #B7E4C7',
                        color: 'var(--primary-dark)',
                      }}
                    >
                      {label}
                    </span>
                  ))}
                </div>
              )}

              {currentSentence.explanation && (
                <div style={{ fontSize: '0.9rem', lineHeight: 1.5 }}>
                  <strong>Giải thích ngắn:</strong> {currentSentence.explanation}
                </div>
              )}

              {currentSentence.alternatives?.length > 0 && (
                <div style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                  <strong>Cách nói đúng khác:</strong>{' '}
                  <span className="kr">{currentSentence.alternatives.join(' · ')}</span>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* If mismatch + AI enabled, still allow generating AI sentence directly */}
      {selectedGrammarIds.length > 0 && !currentSentence && aiEnabled && (
        <div className="card" style={{ textAlign: 'center' }}>
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleGenerateAi}
            disabled={aiLoading}
          >
            <Sparkles size={17} />
            <span>{aiLoading ? 'Đang tạo câu AI...' : 'Tạo câu mới bằng AI ngay'}</span>
          </button>
          {aiError && <div style={{ marginTop: 8, fontSize: '0.86rem', color: '#B42318' }}>{aiError}</div>}
        </div>
      )}
    </div>
  );
}
