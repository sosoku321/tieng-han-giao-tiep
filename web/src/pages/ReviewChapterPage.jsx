import { useState } from 'react';
import TabBar from '../components/TabBar';
import VocabCard from '../components/VocabCard';
import AudioButton from '../components/AudioButton';

export default function ReviewChapterPage({ data, combinedVocab, reviewSet, onToggleReview, onOpenPractice }) {
  const [tab, setTab] = useState('pairs');
  const [showMeaning, setShowMeaning] = useState(true);

  const tabs = [
    { id: 'pairs', label: `Hỏi – Đáp (${(data.review_pairs || []).length})` },
    { id: 'grammar', label: 'Tổng hợp ngữ pháp' },
    { id: 'vocab', label: `Từ vựng (${combinedVocab.length})` },
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, gap: 8, flexWrap: 'wrap' }}>
        <h2 style={{ margin: 0, fontSize: '1.25rem', color: 'var(--primary-dark)' }}>{data.title}</h2>
        <button type="button" className="btn btn-primary" onClick={onOpenPractice}>
          Làm bài tổng hợp
        </button>
      </div>

      <TabBar tabs={tabs} activeId={tab} onChange={setTab} />

      {tab === 'pairs' && (
        <div style={{ display: 'grid', gap: 10 }}>
          <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
            <button type="button" className="btn btn-soft" onClick={() => setShowMeaning((s) => !s)}>
              {showMeaning ? 'Ẩn nghĩa' : 'Hiện nghĩa'}
            </button>
          </div>
          {(data.review_pairs || []).map((pair, idx) => (
            <div key={idx} className="card" style={{ display: 'grid', gap: 8 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <div>
                  <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--primary)' }}>Hỏi: </span>
                  <span className="kr" style={{ fontSize: '1.1rem', fontWeight: 700 }}>{pair.question}</span>
                </div>
                <AudioButton text={pair.question} />
              </div>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: 8,
                  padding: '8px 12px',
                  background: 'var(--bg-mint)',
                  borderRadius: 12,
                }}
              >
                <div>
                  <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--success)' }}>Đáp: </span>
                  <span className="kr" style={{ fontSize: '1.1rem', fontWeight: 700 }}>{pair.answer}</span>
                  {showMeaning && pair.meaning && (
                    <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginTop: 2 }}>
                      {pair.meaning}
                    </div>
                  )}
                </div>
                <AudioButton text={pair.answer} />
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'grammar' && (
        <div style={{ display: 'grid', gap: 12 }}>
          {(data.grammar_summary || []).map((g, idx) => (
            <div key={idx} className="card">
              <div className="kr" style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
                {g.pattern}
              </div>
              <div style={{ marginTop: 4 }}>{g.usage || g.meaning}</div>
              {g.note && (
                <div style={{ marginTop: 6, fontSize: '0.9rem', color: 'var(--text-muted)' }}>{g.note}</div>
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
