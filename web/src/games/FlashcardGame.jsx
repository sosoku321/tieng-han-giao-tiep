import { useState } from 'react';
import { Bookmark, CheckCircle2, RotateCw } from 'lucide-react';
import AudioButton from '../components/AudioButton';

export default function FlashcardGame({ words, learnedSet, reviewSet, onMarkLearned, onMarkReview }) {
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);

  if (!words.length) {
    return <div className="card">Chưa có từ vựng nào cho phần này.</div>;
  }

  const card = words[index % words.length];
  const isLearned = learnedSet.has(card.korean);
  const isReview = reviewSet.has(card.korean);

  const next = () => {
    setFlipped(false);
    setIndex((i) => (i + 1) % words.length);
  };

  return (
    <div style={{ display: 'grid', gap: 14 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '0.92rem' }}>
        <span>Thẻ {(index % words.length) + 1} / {words.length}</span>
        <span>Chạm vào thẻ để lật</span>
      </div>

      <div
        className="card"
        onClick={() => setFlipped((f) => !f)}
        style={{
          minHeight: 220,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          cursor: 'pointer',
          background: flipped ? 'var(--bg-mint)' : 'var(--bg-surface)',
          gap: 12,
        }}
      >
        {!flipped ? (
          <>
            <div className="kr" style={{ fontSize: '2.2rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
              {card.korean}
            </div>
            <AudioButton text={card.korean} label="Nghe phát âm" />
          </>
        ) : (
          <>
            <div className="kr" style={{ fontSize: '1.3rem', color: 'var(--text-muted)' }}>
              {card.korean}
            </div>
            <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
              {card.meaning}
            </div>
          </>
        )}
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: '0.85rem', color: 'var(--text-muted)' }}>
          <RotateCw size={14} /> {flipped ? 'Bấm để xem tiếng Hàn' : 'Bấm để xem nghĩa'}
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
        <button
          type="button"
          className="btn btn-soft"
          style={{
            borderColor: isReview ? 'var(--accent-warm)' : undefined,
            background: isReview ? '#FFF6E5' : undefined,
          }}
          onClick={() => {
            onMarkReview(card);
            next();
          }}
        >
          <Bookmark size={18} color="var(--accent-warm)" /> Cần ôn lại
        </button>
        <button
          type="button"
          className="btn btn-primary"
          style={{ background: isLearned ? 'var(--success)' : undefined }}
          onClick={() => {
            onMarkLearned(card);
            next();
          }}
        >
          <CheckCircle2 size={18} /> Đã thuộc
        </button>
      </div>
    </div>
  );
}
