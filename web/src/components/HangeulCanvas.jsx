import { useEffect, useRef, useState } from 'react';
import { ChevronLeft, ChevronRight, Eraser, Eye, EyeOff } from 'lucide-react';
import AudioButton from './AudioButton';

export default function HangeulCanvas({ chars }) {
  const [index, setIndex] = useState(0);
  const [showGuide, setShowGuide] = useState(true);
  const canvasRef = useRef(null);
  const drawingRef = useRef(false);

  const current = chars[index] || { char: 'ㅏ', label: 'a' };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  };

  useEffect(() => {
    clearCanvas();
  }, [index]);

  const getPoint = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    return {
      x: ((clientX - rect.left) / rect.width) * canvas.width,
      y: ((clientY - rect.top) / rect.height) * canvas.height,
    };
  };

  const startDraw = (e) => {
    e.preventDefault();
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const pt = getPoint(e);
    ctx.strokeStyle = '#1F4E5F';
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(pt.x, pt.y);
    drawingRef.current = true;
  };

  const draw = (e) => {
    if (!drawingRef.current) return;
    e.preventDefault();
    const ctx = canvasRef.current.getContext('2d');
    const pt = getPoint(e);
    ctx.lineTo(pt.x, pt.y);
    ctx.stroke();
  };

  const endDraw = () => {
    drawingRef.current = false;
  };

  return (
    <div className="card" style={{ textAlign: 'center' }}>
      <div
        style={{
          display: 'flex',
          gap: 6,
          overflowX: 'auto',
          paddingBottom: 8,
          marginBottom: 10,
          scrollbarWidth: 'none',
        }}
      >
        {chars.map((c, i) => (
          <button
            key={`${c.char}-${i}`}
            type="button"
            className={`btn kr ${i === index ? 'btn-primary' : 'btn-soft'}`}
            style={{ minWidth: 42, minHeight: 38, padding: '4px 8px', flexShrink: 0 }}
            onClick={() => setIndex(i)}
          >
            {c.char}
          </button>
        ))}
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <button
          type="button"
          className="btn btn-soft"
          onClick={() => setIndex((i) => (i - 1 + chars.length) % chars.length)}
        >
          <ChevronLeft size={20} /> Trước
        </button>

        <div>
          <span className="kr" style={{ fontSize: '1.6rem', fontWeight: 700, color: 'var(--primary)' }}>
            {current.char}
          </span>
          <span style={{ marginLeft: 8, color: 'var(--text-muted)' }}>({current.label})</span>
        </div>

        <button
          type="button"
          className="btn btn-soft"
          onClick={() => setIndex((i) => (i + 1) % chars.length)}
        >
          Sau <ChevronRight size={20} />
        </button>
      </div>

      <div
        style={{
          position: 'relative',
          width: '100%',
          maxWidth: 300,
          aspectRatio: '1 / 1',
          margin: '0 auto 14px',
          background: '#FAF8F5',
          border: '2px dashed var(--border-light)',
          borderRadius: 16,
          overflow: 'hidden',
          touchAction: 'none',
        }}
      >
        {/* Crosshair guide lines */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            pointerEvents: 'none',
            backgroundImage:
              'linear-gradient(to right, transparent 49.5%, #e6dfd5 49.5%, #e6dfd5 50.5%, transparent 50.5%), linear-gradient(to bottom, transparent 49.5%, #e6dfd5 49.5%, #e6dfd5 50.5%, transparent 50.5%)',
          }}
        />
        {showGuide && (
          <div
            className="kr"
            style={{
              position: 'absolute',
              inset: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 160,
              fontWeight: 700,
              color: 'rgba(43, 91, 108, 0.14)',
              pointerEvents: 'none',
              userSelect: 'none',
            }}
          >
            {current.char}
          </div>
        )}
        <canvas
          ref={canvasRef}
          width={320}
          height={320}
          style={{ position: 'relative', width: '100%', height: '100%', display: 'block' }}
          onMouseDown={startDraw}
          onMouseMove={draw}
          onMouseUp={endDraw}
          onMouseLeave={endDraw}
          onTouchStart={startDraw}
          onTouchMove={draw}
          onTouchEnd={endDraw}
        />
      </div>

      <div style={{ display: 'flex', justifyContent: 'center', gap: 8, flexWrap: 'wrap' }}>
        <AudioButton text={current.audioText || current.char} label="Nghe âm" />
        <button type="button" className="btn btn-soft" onClick={() => setShowGuide((s) => !s)}>
          {showGuide ? <EyeOff size={18} /> : <Eye size={18} />}
          {showGuide ? 'Ẩn chữ mẫu' : 'Hiện chữ mẫu'}
        </button>
        <button type="button" className="btn btn-soft" onClick={clearCanvas}>
          <Eraser size={18} /> Xóa viết lại
        </button>
      </div>
    </div>
  );
}
