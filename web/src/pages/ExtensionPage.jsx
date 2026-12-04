import { useState } from 'react';
import TabBar from '../components/TabBar';
import VocabCard from '../components/VocabCard';
import AudioButton from '../components/AudioButton';

export default function ExtensionPage({
  data,
  reviewSet,
  onToggleReview,
  onOpenPractice,
  practiceHref,
  activeTab,
  onTabChange,
  getTabHref,
}) {
  const [localTab, setLocalTab] = useState('grammar');
  const tab = activeTab || localTab;
  const setTab = onTabChange || setLocalTab;

  const tabs = [
    { id: 'grammar', label: `Ngữ pháp thêm (${(data.grammar || []).length})` },
    { id: 'vocab', label: `Từ vựng hay dùng (${(data.vocabulary || []).length})` },
    { id: 'compare', label: 'Phân biệt dễ nhầm' },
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
          Luyện tập & Quiz
        </a>
      </div>

      <TabBar tabs={tabs} activeId={tab} onChange={setTab} getHref={getTabHref} />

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

      {tab === 'vocab' && (
        <div style={{ display: 'grid', gap: 10 }}>
          {(data.vocabulary || []).map((item) => (
            <VocabCard
              key={item.korean}
              item={item}
              isSaved={reviewSet.has(item.korean)}
              onToggleReview={onToggleReview}
            />
          ))}
        </div>
      )}

      {tab === 'compare' && (
        <div style={{ display: 'grid', gap: 12 }}>
          {(data.comparisons || []).map((group, idx) => (
            <div key={idx} className="card" style={{ display: 'grid', gap: 10 }}>
              <h3 style={{ margin: 0, fontSize: '1.08rem', color: 'var(--primary-dark)' }}>
                {group.title}
              </h3>
              {(group.points || []).map((pt, i) => (
                <div
                  key={i}
                  style={{
                    padding: '10px 12px',
                    borderRadius: 12,
                    background: i % 2 === 0 ? 'var(--bg-soft)' : 'var(--bg-mint)',
                  }}
                >
                  <div className="kr" style={{ fontWeight: 700, color: 'var(--primary)' }}>
                    {pt.label}
                  </div>
                  <div style={{ fontSize: '0.92rem', marginTop: 2 }}>{pt.desc}</div>
                  <div className="kr" style={{ fontSize: '0.95rem', marginTop: 4, fontWeight: 600 }}>
                    Ví dụ: {pt.example}
                  </div>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
