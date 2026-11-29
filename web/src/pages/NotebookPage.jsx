import { useState } from 'react';
import { CheckCircle2, Trash2 } from 'lucide-react';
import AudioButton from '../components/AudioButton';
import FlashcardGame from '../games/FlashcardGame';

export default function NotebookPage({
  notebookItems,
  learnedSet,
  reviewSet,
  onRemoveItem,
  onMarkLearnedAndRemove,
}) {
  const [practiceMode, setPracticeMode] = useState(false);

  return (
    <div style={{ display: 'grid', gap: 14 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
        <div>
          <h2 style={{ margin: 0, fontSize: '1.25rem', color: 'var(--primary-dark)' }}>
            Sổ tay từ hay quên ({notebookItems.length})
          </h2>
          <p style={{ margin: '4px 0 0', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
            Tự động gom các từ bạn đánh dấu hoặc làm sai. Bấm "Đã thuộc" để gỡ khỏi sổ tay.
          </p>
        </div>

        {notebookItems.length > 0 && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => setPracticeMode((m) => !m)}
          >
            {practiceMode ? 'Xem danh sách' : 'Ôn nhanh bằng Flashcard'}
          </button>
        )}
      </div>

      {notebookItems.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: 28, color: 'var(--text-muted)' }}>
          Sổ tay hiện đang trống. Khi học từ vựng hoặc làm Quiz, các từ bạn đánh dấu "Cần ôn lại" hoặc trả lời sai sẽ hiện ở đây.
        </div>
      ) : practiceMode ? (
        <FlashcardGame
          words={notebookItems}
          learnedSet={learnedSet}
          reviewSet={reviewSet}
          onMarkLearned={(item) => onMarkLearnedAndRemove(item)}
          onMarkReview={() => {}}
        />
      ) : (
        <div style={{ display: 'grid', gap: 10 }}>
          {notebookItems.map((item) => (
            <div
              key={item.korean}
              className="card"
              style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}
            >
              <div>
                <div className="kr" style={{ fontSize: '1.3rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
                  {item.korean}
                </div>
                <div style={{ color: 'var(--text-main)' }}>{item.meaning}</div>
              </div>
              <div style={{ display: 'flex', gap: 6, flexShrink: 0 }}>
                <AudioButton text={item.korean} />
                <button
                  type="button"
                  className="btn btn-soft"
                  style={{ color: 'var(--success)', borderColor: 'var(--success)' }}
                  onClick={() => onMarkLearnedAndRemove(item)}
                  title="Đánh dấu đã thuộc & gỡ khỏi sổ tay"
                >
                  <CheckCircle2 size={18} />
                </button>
                <button
                  type="button"
                  className="btn btn-soft"
                  style={{ color: 'var(--accent-alert)' }}
                  onClick={() => onRemoveItem(item.korean)}
                  title="Xóa khỏi sổ tay"
                >
                  <Trash2 size={18} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
