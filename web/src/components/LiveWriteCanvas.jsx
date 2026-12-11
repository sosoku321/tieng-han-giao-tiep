import { forwardRef, useEffect, useImperativeHandle, useRef, useState } from 'react';
import {
  ChevronLeft,
  ChevronRight,
  Eraser,
  Maximize2,
  Minimize2,
  PenTool,
  RotateCcw,
  Send,
  Trash2,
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

  const [tool, setTool] = useState('pen'); // 'pen' | 'eraser'
  const [strokeWidth, setStrokeWidth] = useState(7);
  const [hasInk, setHasInk] = useState(false);
  const [scrollRatio, setScrollRatio] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);

  const redrawCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

    const allStrokes = activeStrokeRef.current
      ? [...strokesRef.current, activeStrokeRef.current]
      : strokesRef.current;

    for (const stroke of allStrokes) {
      if (!stroke.points.length) continue;
      ctx.save();
      if (stroke.tool === 'eraser') {
        ctx.globalCompositeOperation = 'destination-out';
        ctx.strokeStyle = 'rgba(0,0,0,1)';
      } else {
        ctx.globalCompositeOperation = 'source-over';
        ctx.strokeStyle = '#1F4E5F';
      }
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
    setTool('pen');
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
    const nextHasInk = strokesRef.current.some((s) => s.tool !== 'eraser');
    setHasInk(nextHasInk);
    redrawCanvas();
    onChange?.(nextHasInk);
  };

  const exportImageData = () => {
    const penStrokes = strokesRef.current.filter((s) => s.tool !== 'eraser');
    if (!penStrokes.length || !canvasRef.current) return '';

    // Tìm khung bao quanh các nét bút để cắt gọn lề thừa
    let minX = CANVAS_WIDTH;
    let minY = CANVAS_HEIGHT;
    let maxX = 0;
    let maxY = 0;

    for (const stroke of penStrokes) {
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
    octx.drawImage(canvasRef.current, cropX, cropY, cropW, cropH, 0, 0, outW, outH);

    return outCanvas.toDataURL('image/png');
  };

  useImperativeHandle(ref, () => ({
    clear,
    exportImageData,
    hasInk: () => strokesRef.current.some((s) => s.tool !== 'eraser'),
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
    activeStrokeRef.current = {
      tool,
      width: tool === 'eraser' ? 24 : strokeWidth,
      points: [pt],
    };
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
      const nextHasInk = strokesRef.current.some((s) => s.tool !== 'eraser');
      setHasInk(nextHasInk);
      onChange?.(nextHasInk);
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
        padding: '6px 10px',
        display: 'flex',
        flexDirection: 'column',
        gap: 6,
        overflow: 'hidden',
      }
    : {};

  const compactBtnStyle = isFullscreen
    ? { minHeight: 32, padding: '3px 8px', fontSize: '0.8rem' }
    : { minHeight: 36, padding: '4px 10px', fontSize: '0.84rem' };

  return (
    <div style={wrapperStyle}>
      {/* Thanh công cụ phía trên */}
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 6,
          marginBottom: isFullscreen ? 0 : 8,
          flexShrink: 0,
        }}
      >
        <div style={{ display: 'flex', gap: 5, alignItems: 'center', flexWrap: 'wrap' }}>
          <button
            type="button"
            className={`btn ${tool === 'pen' && strokeWidth === 5 ? 'btn-primary' : 'btn-soft'}`}
            style={compactBtnStyle}
            onClick={() => {
              setTool('pen');
              setStrokeWidth(5);
            }}
          >
            <PenTool size={14} /> Mảnh
          </button>
          <button
            type="button"
            className={`btn ${tool === 'pen' && strokeWidth === 8 ? 'btn-primary' : 'btn-soft'}`}
            style={compactBtnStyle}
            onClick={() => {
              setTool('pen');
              setStrokeWidth(8);
            }}
          >
            <PenTool size={14} /> Vừa
          </button>
          <button
            type="button"
            className={`btn ${tool === 'eraser' ? 'btn-primary' : 'btn-soft'}`}
            style={compactBtnStyle}
            onClick={() => setTool((t) => (t === 'eraser' ? 'pen' : 'eraser'))}
            title="Bôi xóa chỗ viết sai"
          >
            <Eraser size={14} /> Tẩy
          </button>
        </div>

        <div style={{ display: 'flex', gap: 5, alignItems: 'center', flexWrap: 'wrap' }}>
          <button
            type="button"
            className="btn btn-soft"
            style={compactBtnStyle}
            onClick={undo}
            disabled={!strokesRef.current.length}
          >
            <RotateCcw size={14} /> Hoàn tác
          </button>
          <button
            type="button"
            className="btn btn-soft"
            style={compactBtnStyle}
            onClick={clear}
            disabled={!strokesRef.current.length}
          >
            <Trash2 size={14} /> Xóa hết
          </button>
          <button
            type="button"
            className="btn btn-soft"
            style={compactBtnStyle}
            onClick={() => setIsFullscreen((v) => !v)}
            title={isFullscreen ? 'Thu nhỏ' : 'Mở toàn màn hình (tiện xoay ngang)'}
          >
            {isFullscreen ? <Minimize2 size={14} /> : <Maximize2 size={14} />}
            {isFullscreen ? 'Thu nhỏ' : 'Toàn màn hình'}
          </button>
          {isFullscreen && onSubmit && (
            <button
              type="button"
              className="btn btn-primary"
              style={compactBtnStyle}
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

      {/* Khung bảng viết rộng ngang (tự co giãn hết chiều cao còn lại khi Toàn màn hình) */}
      <div
        ref={scrollRef}
        onScroll={syncScrollRatio}
        style={{
          width: '100%',
          flex: isFullscreen ? 1 : undefined,
          minHeight: isFullscreen ? 0 : undefined,
          display: isFullscreen ? 'flex' : 'block',
          overflowX: 'auto',
          overflowY: 'hidden',
          border: '2px solid var(--border-light)',
          borderRadius: 12,
          backgroundColor: '#ffffff',
          // Đường kẻ ngang mờ kiểu vở viết bằng CSS để Cục tẩy không xóa mất đường kẻ
          backgroundImage:
            'linear-gradient(to bottom, transparent 49.5%, rgba(43,91,108,0.12) 49.5%, rgba(43,91,108,0.12) 50.5%, transparent 50.5%), linear-gradient(to bottom, transparent 79.5%, rgba(43,91,108,0.08) 79.5%, rgba(43,91,108,0.08) 80.5%, transparent 80.5%)',
          boxShadow: 'inset 0 1px 4px rgba(0,0,0,0.04)',
        }}
      >
        <canvas
          ref={canvasRef}
          width={CANVAS_WIDTH}
          height={CANVAS_HEIGHT}
          style={{
            display: 'block',
            width: isFullscreen ? 'auto' : '1100px',
            height: isFullscreen ? '100%' : '220px',
            aspectRatio: isFullscreen ? '1400 / 280' : undefined,
            touchAction: 'none',
            cursor: tool === 'eraser' ? 'cell' : 'crosshair',
            flexShrink: 0,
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
          marginTop: isFullscreen ? 0 : 8,
          padding: isFullscreen ? '2px 6px' : '4px 8px',
          background: 'var(--bg-soft)',
          borderRadius: 10,
          flexShrink: 0,
        }}
      >
        <button
          type="button"
          className="btn btn-soft"
          style={{ minHeight: isFullscreen ? 28 : 32, padding: '2px 8px' }}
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
          style={{ minHeight: isFullscreen ? 28 : 32, padding: '2px 8px' }}
          onClick={() => panBy(220)}
          aria-label="Kéo bảng sang phải"
        >
          <ChevronRight size={16} />
        </button>
      </div>

      {/* Ẩn dòng Mẹo khi ở chế độ Toàn màn hình để nhường tối đa chỗ viết */}
      {!isFullscreen && (
        <div className="muted" style={{ fontSize: '0.78rem', marginTop: 4, textAlign: 'center' }}>
          Mẹo: Kéo thanh trượt bên dưới để viết câu dài; bấm <strong>Toàn màn hình</strong> và xoay
          ngang điện thoại để viết thoải mái hơn.
        </div>
      )}
    </div>
  );
});

export default LiveWriteCanvas;
