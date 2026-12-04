import { useState } from 'react';
import TabBar from '../components/TabBar';
import VocabCard from '../components/VocabCard';
import AudioButton from '../components/AudioButton';

function splitWordAndMeaning(raw) {
  const str = String(raw || '').trim();
  const match = str.match(/^(.+?)\s*\(([^)]+)\)\s*$/);
  if (match) {
    return { korean: match[1].trim(), meaning: match[2].trim() };
  }
  return { korean: str, meaning: '' };
}

export default function ReviewChapterPage({
  data,
  combinedVocab,
  reviewSet,
  onToggleReview,
  onOpenPractice,
  practiceHref,
  activeTab,
  onTabChange,
  getTabHref,
}) {
  const [localTab, setLocalTab] = useState('pairs');
  const tab = activeTab || localTab;
  const setTab = onTabChange || setLocalTab;
  const [showMeaning, setShowMeaning] = useState(true);

  const tabs = [
    { id: 'pairs', label: `Cặp từ đối chiếu (${(data.review_pairs || []).length})` },
    { id: 'grammar', label: 'Tổng hợp ngữ pháp' },
    { id: 'vocab', label: `Từ vựng (${combinedVocab.length})` },
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, gap: 8, flexWrap: 'wrap' }}>
        <h2 style={{ margin: 0, fontSize: '1.25rem', color: 'var(--primary-dark)' }}>{data.title}</h2>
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
          Làm bài tổng hợp
        </a>
      </div>

      <TabBar tabs={tabs} activeId={tab} onChange={setTab} getHref={getTabHref} />

      {tab === 'pairs' && (
        <div style={{ display: 'grid', gap: 10 }}>
          <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
            <button type="button" className="btn btn-soft" onClick={() => setShowMeaning((s) => !s)}>
              {showMeaning ? 'Ẩn nghĩa tiếng Việt' : 'Hiện nghĩa tiếng Việt'}
            </button>
          </div>
          {(data.review_pairs || []).map((pair, idx) => {
            const w1 = splitWordAndMeaning(pair.word_1);
            const w2 = splitWordAndMeaning(pair.word_2);
            const badge = pair.type === 'antonym' ? 'Trái nghĩa' : 'Cặp nam / nữ';
            return (
              <div key={idx} className="card" style={{ display: 'grid', gap: 8 }}>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--primary)' }}>
                  {badge}
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                  {[w1, w2].map((w, i) => (
                    <div
                      key={i}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: 6,
                        padding: '8px 10px',
                        background: i === 0 ? 'var(--bg-soft)' : 'var(--bg-mint)',
                        borderRadius: 12,
                      }}
                    >
                      <div style={{ minWidth: 0 }}>
                        <div className="kr" style={{ fontSize: '1.1rem', fontWeight: 700 }}>{w.korean}</div>
                        {showMeaning && w.meaning && (
                          <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{w.meaning}</div>
                        )}
                      </div>
                      <AudioButton text={w.korean} size={16} />
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {tab === 'grammar' && (
        <div style={{ display: 'grid', gap: 12 }}>
          {(data.grammar_summary || []).map((g, idx) => (
            <div key={idx} className="card">
              <div className="kr" style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
                {g.pattern}
              </div>
              <div style={{ fontWeight: 600, marginTop: 4 }}>{g.usage || g.meaning}</div>
              {g.rule && (
                <div
                  style={{
                    marginTop: 8,
                    padding: '8px 12px',
                    borderRadius: 10,
                    background: 'var(--bg-soft)',
                    fontSize: '0.92rem',
                  }}
                >
                  <strong>Quy tắc:</strong> {g.rule}
                </div>
              )}
              {(g.examples || []).length > 0 && (
                <div style={{ display: 'grid', gap: 8, marginTop: 12 }}>
                  {g.examples.map((ex, i) => (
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
                        <div className="kr" style={{ fontWeight: 700, fontSize: '1.05rem' }}>{ex.korean}</div>
                        <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>{ex.vietnamese}</div>
                      </div>
                      <AudioButton text={ex.korean} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {tab === 'vocab' && (
        <div style={{ display: 'grid', gap: 10 }}>
          {combinedVocab.map((item) => (
            <VocabCard
              key={item.korean}
              item={item}
              isSaved={reviewSet.has(item.korean)}
              onToggleReview={onToggleReview}
            />
          ))}
        </div>
      )}
    </div>
  );
}
