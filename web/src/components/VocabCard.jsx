import { Bookmark, BookmarkCheck } from 'lucide-react';
import AudioButton from './AudioButton';

export default function VocabCard({ item, isSaved, onToggleReview }) {
  const isExtra = Boolean(item.extra || item.source === 'ai_supplement');

  return (
    <div
      className="card"
      style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: 12,
        padding: '14px 16px',
      }}
    >
      <div style={{ minWidth: 0, flex: 1 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
          <span className="kr" style={{ fontSize: '1.35rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
            {item.korean}
          </span>
          {isExtra && (
            <span
              style={{
                fontSize: '0.72rem',
                padding: '2px 8px',
                borderRadius: 99,
                background: 'var(--bg-soft)',
                color: 'var(--text-muted)',
              }}
            >
              Mở rộng
            </span>
          )}
        </div>
        <div style={{ color: 'var(--text-main)', marginTop: 4 }}>{item.meaning}</div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexShrink: 0 }}>
        <AudioButton text={item.korean} rate={1.0} />
        <AudioButton text={item.korean} rate={0.75} label="0.75x" size={15} />
        {onToggleReview && (
          <button
            type="button"
            className="btn btn-soft"
            onClick={() => onToggleReview(item)}
            style={{
              minHeight: 40,
              padding: '6px 10px',
              borderColor: isSaved ? 'var(--accent-warm)' : 'var(--border-light)',
              backgroundColor: isSaved ? '#FFF6E5' : 'var(--bg-soft)',
            }}
            title={isSaved ? 'Đã lưu vào Sổ tay từ hay quên' : 'Lưu vào Sổ tay từ hay quên'}
          >
            {isSaved ? (
              <BookmarkCheck size={18} color="var(--accent-warm)" />
            ) : (
              <Bookmark size={18} color="var(--text-muted)" />
            )}
          </button>
        )}
      </div>
    </div>
  );
}
