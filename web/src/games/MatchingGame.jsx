import { useMemo, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { playKorean } from '../services/audioPlayer';

function shuffle(arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export default function MatchingGame({ words }) {
  const [round, setRound] = useState(0);
  const [selectedLeft, setSelectedLeft] = useState(null);
  const [matched, setMatched] = useState([]);
  const [wrongPair, setWrongPair] = useState(false);

  const pairs = useMemo(() => {
    const pool = shuffle(words).slice(0, 6);
    return {
      left: shuffle(pool.map((w) => ({ id: w.korean, text: w.korean }))),
      right: shuffle(pool.map((w) => ({ id: w.korean, text: w.meaning }))),
    };
  }, [words, round]);

  if (words.length < 2) {
    return <div className="card">Cần ít nhất 2 từ vựng để chơi Ghép đôi.</div>;
  }

  const handleRightClick = (item) => {
    if (!selectedLeft || matched.includes(item.id)) return;
    if (selectedLeft.id === item.id) {
      setMatched((m) => [...m, item.id]);
      setSelectedLeft(null);
      setWrongPair(false);
    } else {
      setWrongPair(true);
      setTimeout(() => {
        setSelectedLeft(null);
        setWrongPair(false);
      }, 500);
    }
  };

  const isDone = matched.length === pairs.left.length && pairs.left.length > 0;

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <strong>Nối tiếng Hàn với nghĩa đúng ({matched.length}/{pairs.left.length})</strong>
        <button
          type="button"
          className="btn btn-soft"
          onClick={() => {
            setMatched([]);
            setSelectedLeft(null);
            setRound((r) => r + 1);
          }}
        >
          <RefreshCw size={16} /> Ván mới
        </button>
      </div>

      {isDone ? (
        <div style={{ textAlign: 'center', padding: 20 }}>
          <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--success)', marginBottom: 12 }}>
            Hoàn thành xuất sắc!
          </div>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => {
              setMatched([]);
              setRound((r) => r + 1);
            }}
          >
            Chơi tiếp ván mới
          </button>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
          <div style={{ display: 'grid', gap: 8 }}>
            {pairs.left.map((item) => {
              const isMatched = matched.includes(item.id);
              const isSelected = selectedLeft?.id === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  disabled={isMatched}
                  className="btn btn-soft kr"
                  style={{
                    minHeight: 54,
                    opacity: isMatched ? 0.35 : 1,
                    borderColor: isSelected ? (wrongPair ? 'var(--accent-alert)' : 'var(--primary)') : undefined,
                    background: isSelected ? 'var(--bg-mint)' : undefined,
                    fontSize: '1.05rem',
                  }}
                  onClick={() => {
                    setSelectedLeft(item);
                    playKorean(item.text);
                  }}
                >
                  {item.text}
                </button>
              );
            })}
          </div>

          <div style={{ display: 'grid', gap: 8 }}>
            {pairs.right.map((item) => {
              const isMatched = matched.includes(item.id);
              return (
                <button
                  key={item.id}
                  type="button"
                  disabled={isMatched}
                  className="btn btn-soft"
                  style={{
                    minHeight: 54,
                    opacity: isMatched ? 0.35 : 1,
                    fontSize: '0.92rem',
                  }}
                  onClick={() => handleRightClick(item)}
                >
                  {item.text}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
