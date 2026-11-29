import { useMemo, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import AudioButton from '../components/AudioButton';

function shuffle(arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export default function ListeningGame({ words, onWrongWord }) {
  const [seed, setSeed] = useState(0);
  const [idx, setIdx] = useState(0);
  const [picked, setPicked] = useState(null);
  const [score, setScore] = useState(0);

  const questions = useMemo(() => {
    if (words.length < 4) return [];
    return shuffle(words)
      .slice(0, Math.min(10, words.length))
      .map((target) => {
        const distractors = shuffle(words.filter((w) => w.korean !== target.korean)).slice(0, 3);
        return {
          target,
          options: shuffle([target, ...distractors]),
        };
      });
  }, [words, seed]);

  if (!questions.length) {
    return <div className="card">Cần ít nhất 4 từ vựng để luyện Nghe & Chọn.</div>;
  }

  const finished = idx >= questions.length;
  const current = questions[idx];

  if (finished) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: 24 }}>
        <h3 style={{ marginTop: 0 }}>Kết quả Nghe & Chọn</h3>
        <div style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--primary)' }}>
          {score} / {questions.length}
        </div>
        <button
          type="button"
          className="btn btn-primary"
          style={{ marginTop: 14 }}
          onClick={() => {
            setIdx(0);
            setScore(0);
            setPicked(null);
            setSeed((s) => s + 1);
          }}
        >
          <RefreshCw size={18} /> Luyện lượt mới
        </button>
      </div>
    );
  }

  const choose = (opt) => {
    if (picked) return;
    setPicked(opt.korean);
    if (opt.korean === current.target.korean) {
      setScore((s) => s + 1);
    } else if (onWrongWord) {
      onWrongWord(current.target);
    }
  };

  return (
    <div className="card" style={{ display: 'grid', gap: 14 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)' }}>
        <span>Câu {idx + 1} / {questions.length}</span>
        <span>Đúng: {score}</span>
      </div>

      <div style={{ textAlign: 'center', padding: '12px 0' }}>
        <div style={{ marginBottom: 10, fontWeight: 600 }}>Bấm nghe rồi chọn từ đúng:</div>
        <div style={{ display: 'flex', justifyContent: 'center', gap: 8 }}>
          <AudioButton text={current.target.korean} label="Nghe bình thường" />
          <AudioButton text={current.target.korean} rate={0.75} label="Nghe chậm" />
        </div>
      </div>

      <div style={{ display: 'grid', gap: 8 }}>
        {current.options.map((opt) => {
          const isPicked = picked === opt.korean;
          const isCorrect = opt.korean === current.target.korean;
          let bg = 'var(--bg-soft)';
          let border = 'var(--border-light)';
          if (picked) {
            if (isCorrect) {
              bg = '#E8F6EE';
              border = 'var(--success)';
            } else if (isPicked) {
              bg = '#FDECE8';
              border = 'var(--accent-alert)';
            }
          }
          return (
            <button
              key={opt.korean}
              type="button"
              className="btn btn-soft"
              style={{ justifyContent: 'space-between', background: bg, borderColor: border }}
              onClick={() => choose(opt)}
            >
              <span className="kr" style={{ fontSize: '1.15rem', fontWeight: 700 }}>{opt.korean}</span>
              {picked && <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>{opt.meaning}</span>}
            </button>
          );
        })}
      </div>

      {picked && (
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => {
            setPicked(null);
            setIdx((i) => i + 1);
          }}
        >
          Câu tiếp theo
        </button>
      )}
    </div>
  );
}
