import { forwardRef, useEffect, useImperativeHandle, useRef, useState } from 'react';
import {
  ChevronLeft,
  ChevronRight,
  Eraser,
  Maximize2,
  Minimize2,
  RotateCcw,
  Send,
} from 'lucide-react';

const CANVAS_WIDTH = 1400;
const CANVAS_HEIGHT = 280;

const LiveWriteCanvas = forwardRef(function LiveWriteCanvas(
  { onChange, onSubmit, submitting = false, submitLabel = 'Nộp bài' },
  ref
) {
  const canvasRef = useRef(null);
  const scrollRef = useRef(null);
  const strokesRef = useRef([]);
  const activeStrokeRef = useRef(null);
  const drawingRef = useRef(false);

  const [strokeWidth, setStrokeWidth] = useState(7);
  const [hasInk, setHasInk] = useState(false);
  const [scrollRatio, setScrollRatio] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);

  const redrawCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

    // Đường kẻ ngang mờ kiểu vở viết (không chia ô âm tiết)
    ctx.save();
    ctx.strokeStyle = 'rgba(43, 91, 108, 0.14)';
    ctx.lineWidth = 2;
    ctx.setLineDash([8, 8]);
    ctx.beginPath();
    ctx.moveTo(0, CANVAS_HEIGHT * 0.5);
    ctx.lineTo(CANVAS_WIDTH, CANVAS_HEIGHT * 0.5);
    ctx.stroke();

    ctx.setLineDash([]);
    ctx.strokeStyle = 'rgba(43, 91, 108, 0.09)';
    ctx.beginPath();
    ctx.moveTo(0, CANVAS_HEIGHT * 0.8);
    ctx.lineTo(CANVAS_WIDTH, CANVAS_HEIGHT * 0.8);
    ctx.stroke();
    ctx.restore();

    // Vẽ lại tất cả các nét đã lưu
    const allStrokes = activeStrokeRef.current
      ? [...strokesRef.current, activeStrokeRef.current]
      : strokesRef.current;

    for (const stroke of allStrokes) {
      if (!stroke.points.length) continue;
      ctx.save();
      ctx.strokeStyle = '#1F4E5F';
      ctx.lineWidth = stroke.width;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(stroke.points[0].x, stroke.points[0].y);
      for (let i = 1; i < stroke.points.length; i++) {
        ctx.lineTo(stroke.points[i].x, stroke.points[i].y);
      }
      if (stroke.points.length === 1) {
        ctx.lineTo(stroke.points[0].x + 0.1, stroke.points[0].y + 0.1);
      }
      ctx.stroke();
      ctx.restore();
    }
  };

  useEffect(() => {
    redrawCanvas();
  }, [isFullscreen]);

  const clear = () => {
    strokesRef.current = [];
    activeStrokeRef.current = null;
    drawingRef.current = false;
    setHasInk(false);
    if (scrollRef.current) {
      scrollRef.current.scrollLeft = 0;
      setScrollRatio(0);
    }
    redrawCanvas();
    onChange?.(false);
  };

  const undo = () => {
    if (!strokesRef.current.length) return;
    strokesRef.current.pop();
    const nextHasInk = strokesRef.current.length > 0;
    setHasInk(nextHasInk);
    redrawCanvas();
    onChange?.(nextHasInk);
  };

  const exportImageData = () => {
    if (!strokesRef.current.length) return '';

    // Tìm khung bao quanh các nét mực để cắt gọn lề thừa
    let minX = CANVAS_WIDTH;
    let minY = CANVAS_HEIGHT;
    let maxX = 0;
    let maxY = 0;

    for (const stroke of strokesRef.current) {
      const pad = stroke.width;
      for (const pt of stroke.points) {
        if (pt.x - pad < minX) minX = pt.x - pad;
        if (pt.y - pad < minY) minY = pt.y - pad;
        if (pt.x + pad > maxX) maxX = pt.x + pad;
        if (pt.y + pad > maxY) maxY = pt.y + pad;
      }
    }

    const margin = 20;
    const cropX = Math.max(0, Math.floor(minX - margin));
    const cropY = Math.max(0, Math.floor(minY - margin));
    const cropRight = Math.min(CANVAS_WIDTH, Math.ceil(maxX + margin));
    const cropBottom = Math.min(CANVAS_HEIGHT, Math.ceil(maxY + margin));
    const cropW = Math.max(120, cropRight - cropX);
    const cropH = Math.max(80, cropBottom - cropY);

    // Thu nhỏ về chiều cao tối đa 160px để ảnh sắc nét nhưng dung lượng rất nhẹ (~5-15KB)
    const scale = Math.min(1, 160 / cropH);
    const outW = Math.round(cropW * scale);
    const outH = Math.round(cropH * scale);

    const outCanvas = document.createElement('canvas');
    outCanvas.width = outW;
    outCanvas.height = outH;
    const octx = outCanvas.getContext('2d');
    octx.fillStyle = '#FFFFFF';
    octx.fillRect(0, 0, outW, outH);

    for (const stroke of strokesRef.current) {
      if (!stroke.points.length) continue;
      octx.save();
      octx.strokeStyle = '#111827';
      octx.lineWidth = Math.max(2, stroke.width * scale);
      octx.lineCap = 'round';
      octx.lineJoin = 'round';
      octx.beginPath();
      octx.moveTo((stroke.points[0].x - cropX) * scale, (stroke.points[0].y - cropY) * scale);
      for (let i = 1; i < stroke.points.length; i++) {
        octx.lineTo((stroke.points[i].x - cropX) * scale, (stroke.points[i].y - cropY) * scale);
      }
      if (stroke.points.length === 1) {
        octx.lineTo(
          (stroke.points[0].x - cropX) * scale + 0.1,
          (stroke.points[0].y - cropY) * scale + 0.1
        );
      }
      octx.stroke();
      octx.restore();
    }

    return outCanvas.toDataURL('image/png');
  };

  useImperativeHandle(ref, () => ({
    clear,
    exportImageData,
    hasInk: () => strokesRef.current.length > 0,
  }));

  const getPoint = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    return {
      x: ((clientX - rect.left) / rect.width) * CANVAS_WIDTH,
      y: ((clientY - rect.top) / rect.height) * CANVAS_HEIGHT,
    };
  };

  const handleStart = (e) => {
    if (e.button && e.button !== 0) return;
    e.preventDefault();
    const pt = getPoint(e);
    activeStrokeRef.current = { width: strokeWidth, points: [pt] };
    drawingRef.current = true;
    redrawCanvas();
  };

  const handleMove = (e) => {
    if (!drawingRef.current || !activeStrokeRef.current) return;
    e.preventDefault();
    const pt = getPoint(e);
    activeStrokeRef.current.points.push(pt);
    redrawCanvas();
  };

  const handleEnd = () => {
    if (!drawingRef.current) return;
    drawingRef.current = false;
    if (activeStrokeRef.current && activeStrokeRef.current.points.length > 0) {
      strokesRef.current.push(activeStrokeRef.current);
      setHasInk(true);
      onChange?.(true);
    }
    activeStrokeRef.current = null;
    redrawCanvas();
  };

  const syncScrollRatio = () => {
    const el = scrollRef.current;
    if (!el) return;
    const maxScroll = el.scrollWidth - el.clientWidth;
    setScrollRatio(maxScroll > 0 ? el.scrollLeft / maxScroll : 0);
  };

  const panBy = (delta) => {
    const el = scrollRef.current;
    if (!el) return;
    el.scrollBy({ left: delta, behavior: 'smooth' });
  };

  const handleRangeScroll = (e) => {
    const el = scrollRef.current;
    if (!el) return;
    const ratio = Number(e.target.value);
    const maxScroll = el.scrollWidth - el.clientWidth;
    el.scrollLeft = ratio * maxScroll;
    setScrollRatio(ratio);
  };

  const wrapperStyle = isFullscreen
    ? {
        position: 'fixed',
        inset: 0,
        zIndex: 100,
        background: '#faf8f5',
        padding: 12,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }
    : {};

  return (
    <div style={wrapperStyle}>
      {/* Thanh công cụ phía trên */}
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 8,
          marginBottom: 8,
        }}
      >
        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          <button
            type="button"
            className={`btn ${strokeWidth === 5 ? 'btn-primary' : 'btn-soft'}`}
            style={{ minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' }}
            onClick={() => setStrokeWidth(5)}
          >
            Nét mảnh
          </button>
          <button
            type="button"
            className={`btn ${strokeWidth === 8 ? 'btn-primary' : 'btn-soft'}`}
            style={{ minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' }}
            onClick={() => setStrokeWidth(8)}
          >
            Nét vừa
          </button>
        </div>

        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          <button
            type="button"
            className="btn btn-soft"
            style={{ minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' }}
            onClick={undo}
            disabled={!hasInk}
          >
            <RotateCcw size={15} /> Hoàn tác
          </button>
          <button
            type="button"
            className="btn btn-soft"
            style={{ minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' }}
            onClick={clear}
            disabled={!hasInk}
          >
            <Eraser size={15} /> Xóa hết
          </button>
          <button
            type="button"
            className="btn btn-soft"
            style={{ minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' }}
            onClick={() => setIsFullscreen((v) => !v)}
            title={isFullscreen ? 'Thu nhỏ' : 'Mở toàn màn hình (tiện xoay ngang)'}
          >
            {isFullscreen ? <Minimize2 size={15} /> : <Maximize2 size={15} />}
            {isFullscreen ? 'Thu nhỏ' : 'Toàn màn hình'}
          </button>
          {isFullscreen && onSubmit && (
            <button
              type="button"
              className="btn btn-primary"
              style={{ minHeight: 36, padding: '4px 12px', fontSize: '0.84rem' }}
              onClick={async () => {
                await onSubmit();
                setIsFullscreen(false);
              }}
              disabled={submitting || !hasInk}
            >
              <Send size={14} />
              {submitting ? 'Đang gửi...' : submitLabel}
            </button>
          )}
        </div>
      </div>

      {/* Khung bảng viết rộng ngang */}
      <div
        ref={scrollRef}
        onScroll={syncScrollRatio}
        style={{
          width: '100%',
          overflowX: 'auto',
          border: '2px solid var(--border-light)',
          borderRadius: 14,
          background: '#ffffff',
          boxShadow: 'inset 0 1px 4px rgba(0,0,0,0.04)',
        }}
      >
        <canvas
          ref={canvasRef}
          width={CANVAS_WIDTH}
          height={CANVAS_HEIGHT}
          style={{
            display: 'block',
            width: isFullscreen ? '1400px' : '1100px',
            height: isFullscreen ? '280px' : '220px',
            touchAction: 'none',
            cursor: 'crosshair',
          }}
          onMouseDown={handleStart}
          onMouseMove={handleMove}
          onMouseUp={handleEnd}
          onMouseLeave={handleEnd}
          onTouchStart={handleStart}
          onTouchMove={handleMove}
          onTouchEnd={handleEnd}
          onTouchCancel={handleEnd}
        />
      </div>

      {/* Thanh trượt vùng viết tách riêng để không vẽ nhầm */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 8,
          marginTop: 8,
          padding: '4px 8px',
          background: 'var(--bg-soft)',
          borderRadius: 10,
        }}
      >
        <button
          type="button"
          className="btn btn-soft"
          style={{ minHeight: 32, padding: '2px 8px' }}
          onClick={() => panBy(-220)}
          aria-label="Kéo bảng sang trái"
        >
          <ChevronLeft size={16} />
        </button>
        <input
          type="range"
          min={0}
          max={1}
          step={0.01}
          value={scrollRatio}
          onChange={handleRangeScroll}
          style={{ flex: 1, accentColor: 'var(--primary)' }}
          aria-label="Thanh trượt vùng viết ngang"
        />
        <button
          type="button"
          className="btn btn-soft"
          style={{ minHeight: 32, padding: '2px 8px' }}
          onClick={() => panBy(220)}
          aria-label="Kéo bảng sang phải"
        >
          <ChevronRight size={16} />
        </button>
      </div>
      <div className="muted" style={{ fontSize: '0.78rem', marginTop: 4, textAlign: 'center' }}>
        Mẹo: Kéo thanh trượt bên dưới để viết câu dài; bấm <strong>Toàn màn hình</strong> và xoay ngang điện thoại để viết thoải mái hơn.
      </div>
    </div>
  );
});

export default LiveWriteCanvas;
