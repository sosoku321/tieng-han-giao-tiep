import { useMemo, useState } from 'react';
import TabBar from '../components/TabBar';
import VocabCard from '../components/VocabCard';
import AudioButton from '../components/AudioButton';

export default function ChapterPage({
  data,
  reviewSet,
  onToggleReview,
  onOpenPractice,
  practiceHref,
  activeTab,
  onTabChange,
  getTabHref,
}) {
  const [localTab, setLocalTab] = useState('vocab');
  const tab = activeTab || localTab;
  const setTab = onTabChange || setLocalTab;
  const [showExtra, setShowExtra] = useState(false);
  const [showTrans, setShowTrans] = useState(true);

  const allVocab = data.vocabulary || [];
  const mainVocab = useMemo(
    () => allVocab.filter((v) => !v.extra && v.source !== 'ai_supplement'),
    [allVocab]
  );
  const visibleVocab = showExtra ? allVocab : mainVocab;

  const tabs = [
    { id: 'vocab', label: `Từ vựng (${visibleVocab.length})` },
    { id: 'grammar', label: `Ngữ pháp (${(data.grammar || []).length})` },
    { id: 'dialogue', label: 'Hội thoại' },
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, gap: 8, flexWrap: 'wrap' }}>
        <h2 className="kr" style={{ margin: 0, fontSize: '1.25rem', color: 'var(--primary-dark)' }}>
          {data.title}
        </h2>
        <a
          href={practiceHref || '#/practice'}
          className="btn btn-primary"
          onClick={(e) => {
            if (!e.ctrlKey && !e.metaKey && !e.shiftKey && e.button === 0) {
              e.preventDefault();
              onOpenPractice();
            }
          }}
        >
          Luyện tập & Quiz
        </a>
      </div>

      <TabBar tabs={tabs} activeId={tab} onChange={setTab} getHref={getTabHref} />

      {tab === 'vocab' && (
        <div style={{ display: 'grid', gap: 10 }}>
          {allVocab.length > mainVocab.length && (
            <label
              className="card"
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '12px 16px',
                cursor: 'pointer',
                background: 'var(--bg-soft)',
              }}
            >
              <span style={{ fontWeight: 600, fontSize: '0.95rem' }}>
                Hiện thêm từ mở rộng ({allVocab.length - mainVocab.length} từ)
              </span>
              <input
                type="checkbox"
                checked={showExtra}
                onChange={(e) => setShowExtra(e.target.checked)}
                style={{ width: 20, height: 20, accentColor: 'var(--primary)' }}
              />
            </label>
          )}

          {visibleVocab.map((item) => (
            <VocabCard
              key={item.korean}
              item={item}
              isSaved={reviewSet.has(item.korean)}
              onToggleReview={onToggleReview}
            />
          ))}
        </div>
      )}

      {tab === 'grammar' && (
        <div style={{ display: 'grid', gap: 12 }}>
          {(data.grammar || []).map((g, idx) => (
            <div key={idx} className="card">
              <div className="kr" style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
                {g.pattern}
              </div>
              <div style={{ fontWeight: 600, marginTop: 4 }}>{g.meaning}</div>
              {g.rule && (
                <div
                  style={{
                    marginTop: 8,
                    padding: '8px 12px',
                    borderRadius: 10,
                    background: 'var(--bg-soft)',
                    fontSize: '0.92rem',
                    color: 'var(--text-main)',
                  }}
                >
                  <strong>Quy tắc:</strong> {g.rule}
                </div>
              )}
              <div style={{ display: 'grid', gap: 8, marginTop: 12 }}>
                {(g.examples || []).map((ex, i) => (
                  <div
                    key={i}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      gap: 10,
                      padding: '8px 12px',
                      background: 'var(--bg-mint)',
                      borderRadius: 12,
                    }}
                  >
                    <div>
                      <div className="kr" style={{ fontWeight: 700, fontSize: '1.08rem' }}>{ex.korean}</div>
                      <div style={{ fontSize: '0.92rem', color: 'var(--text-muted)' }}>{ex.vietnamese}</div>
                    </div>
                    <AudioButton text={ex.korean} />
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'dialogue' && (
        <div style={{ display: 'grid', gap: 10 }}>
          <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
            <button type="button" className="btn btn-soft" onClick={() => setShowTrans((s) => !s)}>
              {showTrans ? 'Ẩn dịch tiếng Việt' : 'Hiện dịch tiếng Việt'}
            </button>
          </div>

          {(data.dialogue || []).map((line, idx) => {
            const isRight = idx % 2 === 1;
            return (
              <div
                key={idx}
                className="card"
                style={{
                  background: isRight ? 'var(--bg-mint)' : 'var(--bg-surface)',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: 12,
                }}
              >
                <div>
                  <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--primary)' }}>
                    {line.speaker}
                  </div>
                  <div className="kr" style={{ fontSize: '1.15rem', fontWeight: 700, marginTop: 2 }}>
                    {line.korean}
                  </div>
                  {showTrans && (
                    <div style={{ fontSize: '0.92rem', color: 'var(--text-muted)', marginTop: 4 }}>
                      {line.vietnamese}
                    </div>
                  )}
                </div>
                <div style={{ display: 'flex', gap: 6, flexShrink: 0 }}>
                  <AudioButton text={line.korean} rate={1.0} />
                  <AudioButton text={line.korean} rate={0.75} label="0.75x" size={14} />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
