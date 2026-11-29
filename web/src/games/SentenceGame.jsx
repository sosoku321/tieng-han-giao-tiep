import { useMemo, useState } from 'react';
import { RefreshCw, RotateCcw } from 'lucide-react';
import AudioButton from '../components/AudioButton';

function shuffle(arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export default function SentenceGame({ sentences = [] }) {
  const [idx, setIdx] = useState(0);
  const [selectedIndices, setSelectedIndices] = useState([]);
  const [checked, setChecked] = useState(null); // true | false | null

  const usable = useMemo(
    () => sentences.filter((s) => s.korean && s.korean.trim().split(/\s+/).length >= 2),
    [sentences]
  );

  const current = usable[idx % Math.max(usable.length, 1)];
  const tokens = useMemo(() => {
    if (!current) return [];
    return shuffle(current.korean.trim().split(/\s+/).map((word, i) => ({ word, id: i })));
  }, [current, idx]);

  if (!usable.length) {
    return <div className="card">Bài học này chưa có câu ghép phù hợp (hãy thử ở Chương 1–5).</div>;
  }

  const builtSentence = selectedIndices.map((i) => tokens[i].word).join(' ');
  const isAllPicked = selectedIndices.length === tokens.length;

  const handleCheck = () => {
    setChecked(builtSentence.trim() === current.korean.trim());
  };

  const next = () => {
    setSelectedIndices([]);
    setChecked(null);
    setIdx((i) => (i + 1) % usable.length);
  };

  return (
    <div className="card" style={{ display: 'grid', gap: 14 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '0.92rem' }}>
        <span>Câu {(idx % usable.length) + 1} / {usable.length}</span>
        <span>Chạm từ để ghép câu</span>
      </div>

      <div style={{ padding: 12, borderRadius: 12, background: 'var(--bg-soft)' }}>
        <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Nghĩa tiếng Việt:</div>
        <div style={{ fontWeight: 700, fontSize: '1.05rem', marginTop: 2 }}>{current.vietnamese}</div>
      </div>

      <div
        style={{
          minHeight: 64,
          padding: 12,
          borderRadius: 14,
          border: '2px dashed var(--border-light)',
          display: 'flex',
          flexWrap: 'wrap',
          gap: 8,
          alignItems: 'center',
          background: checked === true ? '#E8F6EE' : checked === false ? '#FDECE8' : '#FAF8F5',
        }}
      >
        {selectedIndices.length === 0 ? (
          <span style={{ color: 'var(--text-muted)', fontSize: '0.92rem' }}>
            Bấm các mảnh từ bên dưới để xếp thành câu đúng...
          </span>
        ) : (
          selectedIndices.map((tokIdx, pos) => (
            <button
              key={`${tokIdx}-${pos}`}
              type="button"
              className="btn btn-primary kr"
              style={{ minHeight: 38, padding: '6px 12px' }}
              onClick={() => {
                if (checked !== null) return;
                setSelectedIndices((prev) => prev.filter((_, p) => p !== pos));
              }}
            >
              {tokens[tokIdx].word}
            </button>
          ))
        )}
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
        {tokens.map((tok, tokIdx) => {
          const used = selectedIndices.includes(tokIdx);
          return (
            <button
              key={tok.id}
              type="button"
              disabled={used}
              className="btn btn-soft kr"
              style={{ minHeight: 40, padding: '6px 12px', opacity: used ? 0.3 : 1 }}
              onClick={() => setSelectedIndices((prev) => [...prev, tokIdx])}
            >
              {tok.word}
            </button>
          );
        })}
      </div>

      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        <button
          type="button"
          className="btn btn-soft"
          onClick={() => {
            setSelectedIndices([]);
            setChecked(null);
          }}
        >
          <RotateCcw size={16} /> Xếp lại
        </button>

        {isAllPicked && checked === null && (
          <button type="button" className="btn btn-primary" onClick={handleCheck}>
            Kiểm tra
          </button>
        )}

        {checked !== null && (
          <>
            <AudioButton text={current.korean} label="Nghe câu chuẩn" />
            <button type="button" className="btn btn-primary" onClick={next}>
              <RefreshCw size={16} /> Câu tiếp theo
            </button>
          </>
        )}
      </div>

      {checked === false && (
        <div style={{ fontSize: '0.95rem', color: 'var(--accent-alert)' }}>
          Đáp án đúng: <strong className="kr">{current.korean}</strong>
        </div>
      )}
    </div>
  );
}
