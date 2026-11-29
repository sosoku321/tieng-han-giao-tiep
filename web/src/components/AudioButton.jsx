import { Volume2 } from 'lucide-react';
import { playKorean } from '../services/audioPlayer';

export default function AudioButton({ text, rate = 1.0, label, size = 18 }) {
  return (
    <button
      type="button"
      className="btn btn-soft"
      onClick={(e) => {
        e.stopPropagation();
        playKorean(text, rate);
      }}
      style={{
        minHeight: 40,
        padding: label ? '6px 12px' : '6px 10px',
        fontSize: '0.9rem',
      }}
      title="Nghe phát âm"
    >
      <Volume2 size={size} color="var(--primary)" />
      {label && <span>{label}</span>}
    </button>
  );
}
