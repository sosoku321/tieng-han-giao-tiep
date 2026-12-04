import { useMemo, useState } from 'react';
import TabBar from '../components/TabBar';
import HangeulCanvas from '../components/HangeulCanvas';
import VocabCard from '../components/VocabCard';
import AudioButton from '../components/AudioButton';
import { playKorean } from '../services/audioPlayer';

const CONSONANT_CODE = {
  ㄱ: 0, ㄲ: 1, ㄴ: 2, ㄷ: 3, ㄸ: 4, ㄹ: 5, ㅁ: 6, ㅂ: 7, ㅃ: 8,
  ㅅ: 9, ㅆ: 10, ㅇ: 11, ㅈ: 12, ㅉ: 13, ㅊ: 14, ㅋ: 15, ㅌ: 16, ㅍ: 17, ㅎ: 18,
};
const VOWEL_CODE = {
  ㅏ: 0, ㅐ: 1, ㅑ: 2, ㅒ: 3, ㅓ: 4, ㅔ: 5, ㅕ: 6, ㅖ: 7, ㅗ: 8, ㅘ: 9,
  ㅙ: 10, ㅚ: 11, ㅛ: 12, ㅜ: 13, ㅝ: 14, ㅞ: 15, ㅟ: 16, ㅠ: 17, ㅡ: 18, ㅢ: 19, ㅣ: 20,
};

function combineHangul(c, v) {
  const ci = CONSONANT_CODE[c];
  const vi = VOWEL_CODE[v];
  if (ci === undefined || vi === undefined) return '';
  return String.fromCharCode(0xac00 + ci * 21 * 28 + vi * 28);
}

export default function HangeulPage({
  data,
  reviewSet,
  onToggleReview,
  onOpenPractice,
  practiceHref,
  activeTab,
  onTabChange,
  getTabHref,
}) {
  const [localTab, setLocalTab] = useState('alphabet');
  const tab = activeTab || localTab;
  const setTab = onTabChange || setLocalTab;
  const [selectedC, setSelectedC] = useState('ㄱ');
  const [selectedV, setSelectedV] = useState('ㅏ');

  const combinedChar = combineHangul(selectedC, selectedV);

  const traceChars = useMemo(() => {
    const alpha = data.alphabet || {};
    const vowels = (alpha.basic_vowels || []).map((v) => ({
      char: v.char,
      label: v.roman,
      audioText: v.syllable || v.char,
    }));
    const cons = [];
    (alpha.consonant_triplets || []).forEach((t) => {
      cons.push({ char: t.plain, label: t.sound });
      cons.push({ char: t.aspirated, label: t.sound });
      cons.push({ char: t.tense, label: t.sound });
    });
    (alpha.other_consonants || []).forEach((c) => {
      cons.push({ char: c.char, label: c.sound });
    });
    return [...vowels, ...cons];
  }, [data]);

  const tabs = [
    { id: 'alphabet', label: 'Bảng chữ cái' },
    { id: 'combiner', label: 'Ghép âm' },
    { id: 'write', label: 'Tập viết' },
    { id: 'batchim', label: 'Batchim' },
    { id: 'vocab', label: `Từ vựng (${(data.vocabulary || []).length})` },
  ];

  const alpha = data.alphabet || {};
  const allConsonants = Object.keys(CONSONANT_CODE);
  const allVowels = (alpha.basic_vowels || []).map((v) => v.char);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, gap: 8, flexWrap: 'wrap' }}>
        <h2 style={{ margin: 0, fontSize: '1.25rem', color: 'var(--primary-dark)' }}>{data.title}</h2>
        <a
          href={practiceHref || '#/practice'}
          className="btn btn-primary"
          onClick={(e) => {
            if (!e.ctrlKey && !e.metaKey && !e.shiftKey && e.button === 0) {
              e.preventDefault();
              onOpenPractice();
            }
          }}
        >
          Luyện tập & Quiz
        </a>
      </div>

      <TabBar tabs={tabs} activeId={tab} onChange={setTab} getHref={getTabHref} />

      {tab === 'alphabet' && (
        <div style={{ display: 'grid', gap: 14 }}>
          <div className="card">
            <h3 style={{ marginTop: 0 }}>Nguyên âm cơ bản (chạm để nghe)</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(92px, 1fr))', gap: 8 }}>
              {(alpha.basic_vowels || []).map((v) => (
                <button
                  key={v.char}
                  type="button"
                  className="btn btn-soft"
                  style={{ flexDirection: 'column', padding: 10, height: 'auto' }}
                  onClick={() => playKorean(v.syllable || v.char)}
                >
                  <span className="kr" style={{ fontSize: '1.8rem', color: 'var(--primary-dark)' }}>{v.char}</span>
                  <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{v.roman}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="card">
            <h3 style={{ marginTop: 0 }}>Nguyên âm ghép</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(92px, 1fr))', gap: 8 }}>
              {(alpha.compound_vowels || []).map((v) => (
                <button
                  key={v.char}
                  type="button"
                  className="btn btn-soft"
                  style={{ flexDirection: 'column', padding: 10, height: 'auto' }}
                  onClick={() => playKorean(v.syllable || v.char)}
                >
                  <span className="kr" style={{ fontSize: '1.7rem', color: 'var(--primary-dark)' }}>{v.char}</span>
                  <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{v.roman}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="card">
            <h3 style={{ marginTop: 0 }}>Phụ âm (Thường – Bật hơi – Căng)</h3>
            <div style={{ display: 'grid', gap: 8, marginBottom: 14 }}>
              {(alpha.consonant_triplets || []).map((t) => (
                <div
                  key={t.plain}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: 8,
                    padding: '8px 10px',
                    background: 'var(--bg-soft)',
                    borderRadius: 12,
                    flexWrap: 'wrap',
                  }}
                >
                  <div style={{ display: 'flex', gap: 8 }}>
                    {[t.plain, t.aspirated, t.tense].map((ch) => (
                      <button
                        key={ch}
                        type="button"
                        className="btn"
                        style={{ background: '#fff', border: '1px solid var(--border-light)', minWidth: 52 }}
                        onClick={() => playKorean(ch)}
                      >
                        <span className="kr" style={{ fontSize: '1.5rem', color: 'var(--primary-dark)' }}>{ch}</span>
                      </button>
                    ))}
                  </div>
                  <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>{t.sound}</span>
                </div>
              ))}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(110px, 1fr))', gap: 8 }}>
              {(alpha.other_consonants || []).map((c) => (
                <button
                  key={c.char}
                  type="button"
                  className="btn btn-soft"
                  style={{ flexDirection: 'column', padding: 10, height: 'auto' }}
                  onClick={() => playKorean(c.char)}
                >
                  <span className="kr" style={{ fontSize: '1.6rem', color: 'var(--primary-dark)' }}>{c.char}</span>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{c.sound}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === 'combiner' && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Bảng ghép Phụ âm + Nguyên âm</h3>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 16,
              padding: 18,
              background: 'var(--bg-mint)',
              borderRadius: 16,
              marginBottom: 16,
            }}
          >
            <span className="kr" style={{ fontSize: '2rem', color: 'var(--text-muted)' }}>
              {selectedC} + {selectedV} =
            </span>
            <span className="kr" style={{ fontSize: '3.2rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
              {combinedChar}
            </span>
            <AudioButton text={combinedChar} label="Đọc" />
          </div>

          <div style={{ fontWeight: 600, marginBottom: 8 }}>1. Chọn Phụ âm:</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 14 }}>
            {allConsonants.map((c) => (
              <button
                key={c}
                type="button"
                className={`btn ${selectedC === c ? 'btn-primary' : 'btn-soft'}`}
                style={{ minWidth: 46, padding: '6px 10px' }}
                onClick={() => {
                  setSelectedC(c);
                  playKorean(combineHangul(c, selectedV));
                }}
              >
                <span className="kr" style={{ fontSize: '1.2rem' }}>{c}</span>
              </button>
            ))}
          </div>

          <div style={{ fontWeight: 600, marginBottom: 8 }}>2. Chọn Nguyên âm cơ bản:</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {allVowels.map((v) => (
              <button
                key={v}
                type="button"
                className={`btn ${selectedV === v ? 'btn-primary' : 'btn-soft'}`}
                style={{ minWidth: 46, padding: '6px 10px' }}
                onClick={() => {
                  setSelectedV(v);
                  playKorean(combineHangul(selectedC, v));
                }}
              >
                <span className="kr" style={{ fontSize: '1.2rem' }}>{v}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {tab === 'write' && <HangeulCanvas chars={traceChars} />}

      {tab === 'batchim' && (
        <div style={{ display: 'grid', gap: 10 }}>
          {(data.batchim_rules || []).map((rule, idx) => (
            <div key={idx} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
              <div>
                <div className="kr" style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary-dark)' }}>
                  {rule.letters.join(' · ')} → <span style={{ color: 'var(--accent-alert)' }}>{rule.pronunciation}</span>
                </div>
                <div style={{ marginTop: 4, color: 'var(--text-muted)' }}>Ví dụ: {rule.example}</div>
              </div>
              <AudioButton text={rule.example.split('(')[0].trim()} />
            </div>
          ))}
        </div>
      )}

      {tab === 'vocab' && (
        <div style={{ display: 'grid', gap: 10 }}>
          {(data.vocabulary || []).map((item) => (
            <VocabCard
              key={item.korean}
              item={item}
              isSaved={reviewSet.has(item.korean)}
              onToggleReview={onToggleReview}
            />
          ))}
        </div>
      )}
    </div>
  );
}
