import { useMemo, useState } from 'react';
import { Bot, Mic, MicOff, Send, Sparkles } from 'lucide-react';
import AudioButton from '../components/AudioButton';
import { playKorean } from '../services/audioPlayer';
import { sendAiChat } from '../services/sheetApi';
import { isPlainLeftClick } from '../services/router';

const BASE_SCENARIOS = [
  {
    id: 'ch1_reflex',
    title: 'Chương 1: Chào hỏi & Cảm ơn (4 lượt)',
    steps: [
      {
        bot: '안녕하십니까? 처음 뵙겠습니다.',
        vi: 'Xin chào. Lần đầu gặp mặt.',
        keywords: ['안녕하십니까', '반갑습니다', '뵙겠습니다'],
        suggestions: ['안녕하십니까? 만나서 반갑습니다.', '네, 안녕하십니까?'],
      },
      {
        bot: '만나서 반갑습니다. 책이 있습니까?',
        vi: 'Rất vui được gặp bạn. Bạn có sách không?',
        keywords: ['있습니다', '없습니다', '책'],
        suggestions: ['네, 책이 있습니다.', '아니요, 책이 없습니다.'],
      },
      {
        bot: '감사합니다!',
        vi: 'Cảm ơn bạn!',
        keywords: ['괜찮습니다', '아니에요', '천만에요'],
        suggestions: ['괜찮습니다.', '아니에요.'],
      },
      {
        bot: '안녕히 가십시오.',
        vi: 'Tạm biệt (bạn đi bình an nhé).',
        keywords: ['안녕히', '계십시오', '가십시오'],
        suggestions: ['안녕히 계십시오.', '네, 안녕히 계십시오.'],
      },
    ],
  },
  {
    id: 'ch2_reflex',
    title: 'Chương 2: Giới thiệu bản thân (4 lượt)',
    steps: [
      {
        bot: '안녕하십니까? 저는 민수입니다. 이름이 무엇입니까?',
        vi: 'Xin chào. Tôi là Minsu. Tên bạn là gì?',
        keywords: ['저는', '제 이름은', '입니다'],
        suggestions: ['저는 학생입니다.', '안녕하십니까? 저는 ...입니다.'],
      },
      {
        bot: '어느 나라 사람입니까?',
        vi: 'Bạn là người nước nào?',
        keywords: ['베트남', '한국', '사람', '입니다'],
        suggestions: ['저는 베트남 사람입니다.', '베트남 사람입니다.'],
      },
      {
        bot: '직업이 무엇입니까? 학생입니까?',
        vi: 'Nghề nghiệp của bạn là gì? Bạn là học sinh phải không?',
        keywords: ['학생', '회사원', '선생님', '의사', '입니다'],
        suggestions: ['네, 저는 학생입니다.', '아니요, 저는 회사원입니다.'],
      },
    ],
  },
  {
    id: 'ch3_reflex',
    title: 'Chương 3: Trường học & Vị trí (3 lượt)',
    steps: [
      {
        bot: '실례합니다. 여기가 어디입니까?',
        vi: 'Xin lỗi. Đây là đâu vậy ạ?',
        keywords: ['여기는', '학교', '교실', '도서관', '식당', '입니다'],
        suggestions: ['여기는 학교입니다.', '여기는 도서관입니다.'],
      },
      {
        bot: '도서관이 어디에 있습니까?',
        vi: 'Thư viện ở đâu vậy ạ?',
        keywords: ['여기', '거기', '저기', '에', '있습니다'],
        suggestions: ['도서관이 저기에 있습니다.', '저기에 있습니다.'],
      },
      {
        bot: '교실에 무엇이 있습니까?',
        vi: 'Trong phòng học có gì?',
        keywords: ['책상', '의자', '칠판', '가방', '책', '있습니다'],
        suggestions: ['교실에 책상과 의자가 있습니다.', '책상이 있습니다.'],
      },
    ],
  },
  {
    id: 'ch4_reflex',
    title: 'Chương 4: Gia đình & Hành động (3 lượt)',
    steps: [
      {
        bot: '이분이 누구입니까?',
        vi: 'Vị này là ai vậy ạ?',
        keywords: ['어머니', '아버지', '선생님', '친구', '언니', '오빠', '누나', '형', '입니다', '이십니다'],
        suggestions: ['우리 어머니입니다.', '제 친구입니다.', '선생님이십니다.'],
      },
      {
        bot: '지금 어디에서 무엇을 합니까?',
        vi: 'Bây giờ bạn đang làm gì ở đâu?',
        keywords: ['에서', '공부합니다', '읽습니다', '먹습니다', '만납니다', '운동합니다'],
        suggestions: ['도서관에서 한국어를 공부합니다.', '집에서 책을 읽습니다.'],
      },
      {
        bot: '같이 도서관에 갑시다!',
        vi: 'Chúng ta cùng đi thư viện nhé!',
        keywords: ['좋습니다', '갑시다', '도서관'],
        suggestions: ['네, 좋습니다. 같이 갑시다!', '네, 갑시다.'],
      },
    ],
  },
  {
    id: 'final_review_reflex',
    title: 'Ôn thi cuối khóa: Hỏi đáp tổng hợp (4 lượt)',
    steps: [
      {
        bot: '안녕하십니까? 혹시 선생님입니까?',
        vi: 'Xin chào. Cho hỏi bạn là giáo viên phải không?',
        keywords: ['아니요', '아닙니다', '학생', '회사원', '요리사', '선생님'],
        suggestions: ['아니요, 선생님이 아닙니다. 학생입니다.', '아니요, 저는 회사원입니다.'],
      },
      {
        bot: '가방에 무엇이 있습니까? 그리고 그것은 누구 책입니까?',
        vi: 'Trong cặp có gì vậy? Và đó là sách của ai?',
        keywords: ['책', '공책', '연필', '휴대전화', '핸드폰', '열쇠', '제', '있습니다'],
        suggestions: ['가방에 책과 공책, 연필이 있습니다. 제 책입니다.', '책과 핸드폰이 있습니다.'],
      },
      {
        bot: '교실에 누가 없습니까? 민수 씨는 무엇을 합니까?',
        vi: 'Trong phòng học có ai vắng không? Minsu đang làm gì?',
        keywords: ['없습니다', '기숙사', '기다립니다', '공부합니다', '읽습니다', '갑니다'],
        suggestions: ['민수 씨가 없습니다. 민수 씨는 기숙사에 갑니다.', '교실에 왕핑 씨가 없습니다.'],
      },
      {
        bot: '가족은 모두 어디에 있습니까? 부모님은 무슨 일을 하십니까?',
        vi: 'Cả gia đình bạn đang ở đâu? Bố mẹ làm nghề gì?',
        keywords: ['모두', '베트남', '호주', '회사', '학교', '요리사', '선생님', '에서', '있습니다'],
        suggestions: ['가족은 모두 베트남에 있습니다. 어머니는 프랑스어 선생님입니다.', '아버지는 회사에서 일하십니다.'],
      },
    ],
  },
];

function buildCurriculumContext(lessonDataMap) {
  const parts = [];
  const hangeul = lessonDataMap?.hangeul;
  if (hangeul) {
    const batchim = (hangeul.batchim_rules || [])
      .map((b) => `${b.letters.join(',')}->${b.pronunciation}`)
      .join('; ');
    const hVocab = (hangeul.vocabulary || []).map((v) => v.korean).join(', ');
    parts.push(`- Bài 0 (Hangeul): Quy tắc Batchim (${batchim}). Từ vựng Hangeul: ${hVocab}`);
  }

  ['chapter_1', 'chapter_2', 'chapter_3', 'chapter_4', 'chapter_5', 'extension'].forEach((id) => {
    const d = lessonDataMap?.[id];
    if (!d) return;
    const vocab = (d.vocabulary || [])
      .filter((v) => !v.extra)
      .map((v) => v.korean)
      .join(', ');
    const grammar = (d.grammar || d.grammar_summary || [])
      .map((g) => g.pattern)
      .join(', ');
    parts.push(`- ${d.title}: Từ vựng [${vocab}] | Ngữ pháp [${grammar}]`);
  });

  return parts.join('\n');
}

function buildTextbookDialogueScenarios(lessonDataMap) {
  const FILLERS = new Set(['네', '아니요', '제', '저는']);
  const list = [];
  ['chapter_1', 'chapter_2', 'chapter_3', 'chapter_4'].forEach((id, idx) => {
    const d = lessonDataMap?.[id];
    const lines = d?.dialogue || [];
    if (lines.length < 2) return;
    const steps = [];
    for (let i = 0; i < lines.length; i += 2) {
      const botLine = lines[i];
      const userLine = lines[i + 1];
      const meaningfulTokens = userLine
        ? userLine.korean
            .split(/\s+/)
            .map((t) => t.replace(/[?.!,]/g, ''))
            .filter((t) => t.length >= 2 && !FILLERS.has(t))
        : [];
      steps.push({
        bot: `${botLine.speaker}: ${botLine.korean}`,
        audioText: botLine.korean,
        vi: botLine.vietnamese,
        keywords: meaningfulTokens.slice(0, 3),
        suggestions: userLine ? [userLine.korean] : ['네, 감사합니다.'],
      });
    }
    list.push({
      id: `${id}_dialogue`,
      title: `Hội thoại giáo trình Chương ${idx + 1}`,
      steps,
    });
  });
  return list;
}

export default function ChatPracticePage({
  aiEnabled,
  lessonDataMap = {},
  activeTab,
  onTabChange,
  getTabHref,
}) {
  const scenarios = useMemo(
    () => [...BASE_SCENARIOS, ...buildTextbookDialogueScenarios(lessonDataMap)],
    [lessonDataMap]
  );
  const curriculumContext = useMemo(
    () => buildCurriculumContext(lessonDataMap),
    [lessonDataMap]
  );

  const [localMode, setLocalMode] = useState('script'); // 'script' | 'ai'
  const mode = activeTab || localMode;
  const [scenarioId, setScenarioId] = useState(BASE_SCENARIOS[0].id);
  const [stepIdx, setStepIdx] = useState(0);
  const [finished, setFinished] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'bot',
      text: BASE_SCENARIOS[0].steps[0].bot,
      audioText: BASE_SCENARIOS[0].steps[0].audioText || BASE_SCENARIOS[0].steps[0].bot,
      vi: BASE_SCENARIOS[0].steps[0].vi,
    },
  ]);
  const [input, setInput] = useState('');
  const [listening, setListening] = useState(false);
  const [loadingAi, setLoadingAi] = useState(false);

  const scenario = scenarios.find((s) => s.id === scenarioId) || scenarios[0];
  const currentStep = scenario.steps[stepIdx];

  const switchScenario = (newId) => {
    const sc = scenarios.find((s) => s.id === newId) || scenarios[0];
    setScenarioId(newId);
    setStepIdx(0);
    setFinished(false);
    const first = sc.steps[0];
    setMessages([{ role: 'bot', text: first.bot, audioText: first.audioText || first.bot, vi: first.vi }]);
    playKorean(first.audioText || first.bot);
  };

  const switchMode = (newMode) => {
    setLocalMode(newMode);
    if (onTabChange) onTabChange(newMode);
    if (newMode === 'script') {
      switchScenario(scenarioId);
    } else {
      const greeting = '안녕하십니까? 저는 한국어 AI 친구입니다. 무엇이든 물어보십시오!';
      setMessages([
        {
          role: 'bot',
          text: greeting,
          audioText: greeting,
          vi: 'Xin chào! Tôi là bạn AI Sơ cấp 1 (chỉ dùng kiến thức Bài 0 – Chương 5). Hãy nhắn hoặc nói tiếng Hàn với tôi nhé!',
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
      if (finished) {
        setMessages((prev) => [
          ...prev,
          {
            role: 'bot',
            text: '이미 완료했습니다!',
            audioText: '이미 완료했습니다!',
            vi: 'Bạn đã hoàn thành chủ đề này rồi. Hãy chọn chủ đề khác ở danh sách phía trên nhé!',
          },
        ]);
        return;
      }

      const hasHangul = /[가-힣]/.test(text);
      const keywords = currentStep?.keywords || [];
      const matchesKeyword =
        keywords.length === 0 || keywords.some((kw) => text.includes(kw.replace(/[?.!,]/g, '')));

      if (!hasHangul || !matchesKeyword) {
        setMessages((prev) => [
          ...prev,
          {
            role: 'bot',
            text: '다시 한 번 대답해 보십시오!',
            audioText: '다시 한 번 대답해 보십시오!',
            vi: 'Câu trả lời chưa đúng ngữ cảnh câu hỏi. Bạn thử dùng từ khóa/gợi ý bên dưới để trả lời nhé!',
          },
        ]);
        return;
      }

      const nextIdx = stepIdx + 1;
      if (nextIdx < scenario.steps.length) {
        const nextStep = scenario.steps[nextIdx];
        setStepIdx(nextIdx);
        setTimeout(() => {
          setMessages((prev) => [
            ...prev,
            { role: 'bot', text: nextStep.bot, audioText: nextStep.audioText || nextStep.bot, vi: nextStep.vi },
          ]);
          playKorean(nextStep.audioText || nextStep.bot);
        }, 350);
      } else {
        setFinished(true);
        setTimeout(() => {
          setMessages((prev) => [
            ...prev,
            {
              role: 'bot',
              text: '잘했습니다!',
              audioText: '잘했습니다!',
              vi: 'Bạn làm tốt lắm! Hãy chọn chủ đề khác để luyện tiếp nhé.',
            },
          ]);
          playKorean('잘했습니다!');
        }, 350);
      }
      return;
    }

    // Mode AI Gemini via Apps Script (with full Ch 0 - Ch 5 curriculum injected)
    setLoadingAi(true);
    try {
      const res = await sendAiChat({
        message: text,
        history: nextMsgs.map((m) => ({ role: m.role === 'user' ? 'user' : 'model', text: m.text })),
        topic: 'Giao tiếp tổng hợp Sơ cấp 1 (Bài 0 – Chương 5)',
        curriculumContext,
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
        <a
          href={getTabHref ? getTabHref('script') : '#/chat?tab=script'}
          className={`btn ${mode === 'script' ? 'btn-primary' : 'btn-soft'}`}
          onClick={(e) => {
            if (isPlainLeftClick(e)) {
              e.preventDefault();
              switchMode('script');
            }
          }}
        >
          <Bot size={18} /> Kịch bản chuẩn
        </a>
        <a
          href={getTabHref ? getTabHref('ai') : '#/chat?tab=ai'}
          className={`btn ${mode === 'ai' ? 'btn-primary' : 'btn-soft'}`}
          onClick={(e) => {
            if (isPlainLeftClick(e)) {
              e.preventDefault();
              switchMode('ai');
            }
          }}
        >
          <Sparkles size={18} /> AI Tự do {aiEnabled ? '' : '(Cần Key)'}
        </a>
      </div>

      {mode === 'script' && (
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
          {scenarios.map((s) => (
            <option key={s.id} value={s.id}>{s.title}</option>
          ))}
        </select>
      )}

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
                  <AudioButton
                    text={m.audioText || m.text.replace(/\([^)]*\)/g, ' ').trim()}
                    size={15}
                    label="Nghe lại"
                  />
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
