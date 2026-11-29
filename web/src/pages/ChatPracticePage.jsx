import { useState } from 'react';
import { Bot, Mic, MicOff, Send, Sparkles } from 'lucide-react';
import AudioButton from '../components/AudioButton';
import { playKorean } from '../services/audioPlayer';
import { sendAiChat } from '../services/sheetApi';

const SCENARIOS = [
  {
    id: 'ch1',
    title: 'Chương 1: Chào hỏi lần đầu',
    steps: [
      {
        bot: '안녕하십니까? 처음 뵙겠습니다.',
        vi: 'Xin chào. Lần đầu gặp mặt.',
        suggestions: ['안녕하십니까? 만나서 반갑습니다.', '네, 안녕하십니까?'],
      },
      {
        bot: '만나서 반갑습니다. 감사합니다.',
        vi: 'Rất vui được gặp bạn. Cảm ơn bạn.',
        suggestions: ['저도 만나서 반갑습니다.', '아니에요. 괜찮습니다.'],
      },
      {
        bot: '안녕히 가십시오.',
        vi: 'Tạm biệt (bạn đi bình an nhé).',
        suggestions: ['안녕히 계십시오.', '네, 안녕히 계십시오.'],
      },
    ],
  },
  {
    id: 'ch2',
    title: 'Chương 2: Giới thiệu bản thân',
    steps: [
      {
        bot: '안녕하십니까? 저는 민수입니다. 이름이 무엇입니까?',
        vi: 'Xin chào. Tôi là Minsu. Tên bạn là gì?',
        suggestions: ['저는 학생입니다.', '안녕하십니까? 저는 ...입니다.'],
      },
      {
        bot: '학생입니까? 어느 나라 사람입니까?',
        vi: 'Bạn là học sinh phải không? Bạn là người nước nào?',
        suggestions: ['네, 학생입니다. 베트남 사람입니다.', '베트남 사람입니다.'],
      },
    ],
  },
  {
    id: 'ch3',
    title: 'Chương 3: Hỏi vị trí & Trường học',
    steps: [
      {
        bot: '실례합니다. 도서관이 어디에 있습니까?',
        vi: 'Xin lỗi. Thư viện ở đâu vậy ạ?',
        suggestions: ['도서관이 저기에 있습니다.', '저기에 있습니다.'],
      },
      {
        bot: '책상이 교실에 있습니까?',
        vi: 'Bàn học có ở trong phòng học không?',
        suggestions: ['네, 교실에 있습니다.', '아니요, 없습니다.'],
      },
    ],
  },
  {
    id: 'ch4',
    title: 'Chương 4: Gia đình & Hoạt động',
    steps: [
      {
        bot: '이분이 누구입니까?',
        vi: 'Vị này là ai vậy ạ?',
        suggestions: ['우리 어머니입니다.', '제 친구입니다.', '선생님입니다.'],
      },
      {
        bot: '지금 무엇을 합니까?',
        vi: 'Bây giờ bạn đang làm gì?',
        suggestions: ['한국어를 공부합니다.', '책을 읽습니다.'],
      },
    ],
  },
];

export default function ChatPracticePage({ aiEnabled }) {
  const [mode, setMode] = useState('script'); // 'script' | 'ai'
  const [scenarioId, setScenarioId] = useState(SCENARIOS[0].id);
  const [stepIdx, setStepIdx] = useState(0);
  const [messages, setMessages] = useState([
    { role: 'bot', text: SCENARIOS[0].steps[0].bot, vi: SCENARIOS[0].steps[0].vi },
  ]);
  const [input, setInput] = useState('');
  const [listening, setListening] = useState(false);
  const [loadingAi, setLoadingAi] = useState(false);

  const scenario = SCENARIOS.find((s) => s.id === scenarioId) || SCENARIOS[0];
  const currentStep = scenario.steps[stepIdx];

  const switchScenario = (newId) => {
    const sc = SCENARIOS.find((s) => s.id === newId) || SCENARIOS[0];
    setScenarioId(newId);
    setStepIdx(0);
    setMessages([{ role: 'bot', text: sc.steps[0].bot, vi: sc.steps[0].vi }]);
    playKorean(sc.steps[0].bot);
  };

  const switchMode = (newMode) => {
    setMode(newMode);
    if (newMode === 'script') {
      switchScenario(scenarioId);
    } else {
      const greeting = '안녕하십니까? 저는 한국어 AI 친구입니다. 무엇이든 물어보십시오!';
      setMessages([
        {
          role: 'bot',
          text: greeting,
          vi: 'Xin chào! Tôi là bạn AI tiếng Hàn. Hãy nhắn hoặc nói tiếng Hàn với tôi nhé!',
        },
      ]);
      playKorean(greeting);
    }
  };

  const startVoice = () => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      alert('Trình duyệt trên máy này chưa hỗ trợ Micro nhận diện giọng nói. Bạn hãy gõ chữ nhé.');
      return;
    }
    const rec = new SpeechRec();
    rec.lang = 'ko-KR';
    rec.interimResults = false;
    setListening(true);
    rec.onresult = (e) => {
      const transcript = e.results[0][0].transcript;
      setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
    };
    rec.onerror = () => setListening(false);
    rec.onend = () => setListening(false);
    rec.start();
  };

  const handleSend = async (textOverride) => {
    const text = String(textOverride ?? input).trim();
    if (!text || loadingAi) return;
    setInput('');

    const nextMsgs = [...messages, { role: 'user', text }];
    setMessages(nextMsgs);

    if (mode === 'script') {
      const hasHangul = /[가-힣]/.test(text);
      if (!hasHangul) {
        setMessages((prev) => [
          ...prev,
          {
            role: 'bot',
            text: '한국어로 대답해 보십시오!',
            vi: 'Hãy trả lời bằng tiếng Hàn (hoặc chạm vào gợi ý bên dưới) nhé!',
          },
        ]);
        return;
      }

      const nextIdx = stepIdx + 1;
      if (nextIdx < scenario.steps.length) {
        const nextStep = scenario.steps[nextIdx];
        setStepIdx(nextIdx);
        setTimeout(() => {
          setMessages((prev) => [...prev, { role: 'bot', text: nextStep.bot, vi: nextStep.vi }]);
          playKorean(nextStep.bot);
        }, 350);
      } else {
        setTimeout(() => {
          setMessages((prev) => [
            ...prev,
            { role: 'bot', text: '잘했습니다!', vi: 'Bạn làm tốt lắm! Hãy chọn chủ đề khác để luyện tiếp nhé.' },
          ]);
          playKorean('잘했습니다!');
        }, 350);
      }
      return;
    }

    // Mode AI Gemini via Apps Script
    setLoadingAi(true);
    try {
      const res = await sendAiChat({
        message: text,
        history: nextMsgs.map((m) => ({ role: m.role === 'user' ? 'user' : 'model', text: m.text })),
        topic: scenario.title,
      });
      if (res.fallback) {
        setMessages((prev) => [
          ...prev,
          {
            role: 'bot',
            text: 'Chế độ AI chưa được gắn Gemini API Key.',
            vi: 'Giáo viên chưa gắn API Key trong Google Apps Script. Bạn hãy dùng Chế độ Kịch bản chuẩn ở bên trái nhé!',
          },
        ]);
      } else {
        setMessages((prev) => [...prev, { role: 'bot', text: res.reply }]);
        const koreanOnly = res.reply.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
        playKorean(koreanOnly || res.reply);
      }
    } catch (err) {
      setMessages((prev) => [...prev, { role: 'bot', text: 'Lỗi kết nối: ' + err.message }]);
    } finally {
      setLoadingAi(false);
    }
  };

  return (
    <div style={{ display: 'grid', gap: 12 }}>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
        <button
          type="button"
          className={`btn ${mode === 'script' ? 'btn-primary' : 'btn-soft'}`}
          onClick={() => switchMode('script')}
        >
          <Bot size={18} /> Kịch bản chuẩn
        </button>
        <button
          type="button"
          className={`btn ${mode === 'ai' ? 'btn-primary' : 'btn-soft'}`}
          onClick={() => switchMode('ai')}
        >
          <Sparkles size={18} /> AI Tự do {aiEnabled ? '' : '(Cần Key)'}
        </button>
      </div>

      <select
        value={scenarioId}
        onChange={(e) => switchScenario(e.target.value)}
        style={{
          width: '100%',
          minHeight: 42,
          padding: '8px 12px',
          borderRadius: 12,
          border: '1.5px solid var(--border-light)',
          fontFamily: 'inherit',
          background: '#fff',
        }}
      >
        {SCENARIOS.map((s) => (
          <option key={s.id} value={s.id}>{s.title}</option>
        ))}
      </select>

      <div className="card" style={{ display: 'grid', gap: 10, minHeight: 280, maxHeight: 420, overflowY: 'auto' }}>
        {messages.map((m, i) => {
          const isUser = m.role === 'user';
          return (
            <div
              key={i}
              style={{
                justifySelf: isUser ? 'end' : 'start',
                maxWidth: '86%',
                padding: '10px 14px',
                borderRadius: 16,
                background: isUser ? 'var(--primary)' : 'var(--bg-mint)',
                color: isUser ? '#FAF8F5' : 'var(--text-main)',
              }}
            >
              <div className="kr" style={{ fontWeight: 600, whiteSpace: 'pre-wrap' }}>{m.text}</div>
              {m.vi && (
                <div style={{ fontSize: '0.85rem', opacity: 0.85, marginTop: 4 }}>{m.vi}</div>
              )}
              {!isUser && (
                <div style={{ marginTop: 6 }}>
                  <AudioButton text={m.text.split('(')[0].trim()} size={15} label="Nghe lại" />
                </div>
              )}
            </div>
          );
        })}
        {loadingAi && <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>AI đang trả lời...</div>}
      </div>

      {mode === 'script' && currentStep?.suggestions && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {currentStep.suggestions.map((sug) => (
            <button
              key={sug}
              type="button"
              className="btn btn-soft kr"
              style={{ minHeight: 36, padding: '6px 12px', fontSize: '0.88rem' }}
              onClick={() => handleSend(sug)}
            >
              {sug}
            </button>
          ))}
        </div>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        style={{ display: 'flex', gap: 8 }}
      >
        <button
          type="button"
          className="btn btn-soft"
          style={{
            minWidth: 48,
            background: listening ? '#FDECE8' : undefined,
            borderColor: listening ? 'var(--accent-alert)' : undefined,
          }}
          onClick={startVoice}
          title="Nói tiếng Hàn"
        >
          {listening ? <MicOff size={20} color="var(--accent-alert)" /> : <Mic size={20} color="var(--primary)" />}
        </button>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Nhập hoặc bấm Micro nói tiếng Hàn..."
          className="kr"
          style={{
            flex: 1,
            minHeight: 46,
            padding: '8px 14px',
            borderRadius: 14,
            border: '1.5px solid var(--border-light)',
            fontSize: '1rem',
            background: '#fff',
          }}
        />
        <button type="submit" className="btn btn-primary" disabled={loadingAi} style={{ minWidth: 52 }}>
          <Send size={18} />
        </button>
      </form>
    </div>
  );
}
