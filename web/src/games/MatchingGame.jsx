import { useMemo, useState } from 'react';
import { ArrowLeftRight, RefreshCw } from 'lucide-react';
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
  const [viFirst, setViFirst] = useState(true);
  const [selectedLeft, setSelectedLeft] = useState(null);
  const [matched, setMatched] = useState([]);
  const [wrongPair, setWrongPair] = useState(false);

  const pairs = useMemo(() => {
    const pool = shuffle(words).slice(0, 6);
    const makeItem = (w, isKorean) => ({
      id: w.korean,
      text: isKorean ? w.korean : w.meaning,
      isKorean,
    });
    return {
      left: shuffle(pool.map((w) => makeItem(w, !viFirst))),
      right: shuffle(pool.map((w) => makeItem(w, viFirst))),
    };
  }, [words, round, viFirst]);

  if (words.length < 2) {
    return <div className="card">Cần ít nhất 2 từ vựng để chơi Ghép đôi.</div>;
  }

  const resetRound = (nextRound = true) => {
    setMatched([]);
    setSelectedLeft(null);
    setWrongPair(false);
    if (nextRound) setRound((r) => r + 1);
  };

  const handleLeftClick = (item) => {
    if (wrongPair) return;
    setSelectedLeft(item);
    if (item.isKorean) playKorean(item.text);
  };

  const handleRightClick = (item) => {
    if (!selectedLeft || matched.includes(item.id) || wrongPair) return;
    if (item.isKorean) playKorean(item.text);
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
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
        <strong>
          Nối {viFirst ? 'nghĩa Việt với tiếng Hàn' : 'tiếng Hàn với nghĩa đúng'} ({matched.length}/{pairs.left.length})
        </strong>
        <div style={{ display: 'flex', gap: 8 }}>
          <button
            type="button"
            className="btn btn-soft"
            title="Đổi chiều ghép đôi"
            onClick={() => {
              setViFirst((v) => !v);
              resetRound(false);
            }}
          >
            <ArrowLeftRight size={16} /> {viFirst ? 'Việt → Hàn' : 'Hàn → Việt'}
          </button>
          <button
            type="button"
            className="btn btn-soft"
            onClick={() => resetRound(true)}
          >
            <RefreshCw size={16} /> Ván mới
          </button>
        </div>
      </div>

      {isDone ? (
        <div style={{ textAlign: 'center', padding: 20 }}>
          <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--success)', marginBottom: 12 }}>
            Hoàn thành xuất sắc!
          </div>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => resetRound(true)}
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
                  className={`btn btn-soft${item.isKorean ? ' kr' : ''}`}
                  style={{
                    minHeight: 54,
                    opacity: isMatched ? 0.35 : 1,
                    borderColor: isSelected ? (wrongPair ? 'var(--accent-alert)' : 'var(--primary)') : undefined,
                    background: isSelected ? 'var(--bg-mint)' : undefined,
                    fontSize: item.isKorean ? '1.05rem' : '0.92rem',
                  }}
                  onClick={() => handleLeftClick(item)}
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
                  className={`btn btn-soft${item.isKorean ? ' kr' : ''}`}
                  style={{
                    minHeight: 54,
                    opacity: isMatched ? 0.35 : 1,
                    fontSize: item.isKorean ? '1.05rem' : '0.92rem',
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
