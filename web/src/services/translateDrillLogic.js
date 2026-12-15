export const VOCAB_SCOPES = [
  { order: 1, label: 'Chương 1', lessonIds: ['chapter_1'] },
  { order: 2, label: 'Đến Chương 2 (Ch. 1–2)', lessonIds: ['chapter_1', 'chapter_2'] },
  { order: 3, label: 'Đến Chương 3 (Ch. 1–3)', lessonIds: ['chapter_1', 'chapter_2', 'chapter_3'] },
  { order: 4, label: 'Đến Chương 4 (Ch. 1–4)', lessonIds: ['chapter_1', 'chapter_2', 'chapter_3', 'chapter_4'] },
  { order: 5, label: 'Tất cả (gồm Mở rộng)', lessonIds: ['chapter_1', 'chapter_2', 'chapter_3', 'chapter_4', 'extension'] },
];

export const BASE_ENDING_IDS = ['ch1_s_mnikka', 'ch1_s_mnida', 'ch1_imnida'];
export const ENDING_GRAMMAR_IDS = [
  'ch1_s_mnikka',
  'ch1_s_mnida',
  'ch1_imnida',
  'ch2_eusipsio',
  'ch3_eupsida',
  'ext_animnida',
];
export const CHAPTER_GROUPS = [
  { chapterId: 'chapter_1', label: 'Chương 1' },
  { chapterId: 'chapter_2', label: 'Chương 2' },
  { chapterId: 'chapter_3', label: 'Chương 3' },
  { chapterId: 'chapter_4', label: 'Chương 4' },
  { chapterId: 'extension', label: 'Mở rộng' },
];

/**
 * Collect cumulative vocabulary up to vocabScopeOrder, including extra words.
 */
export function getCumulativeVocab(lessonDataMap, vocabScopeOrder) {
  const scope = VOCAB_SCOPES.find((s) => s.order === vocabScopeOrder) || VOCAB_SCOPES[0];
  const seen = new Set();
  const list = [];

  scope.lessonIds.forEach((lessonId) => {
    const data = lessonDataMap?.[lessonId];
    if (!data || !Array.isArray(data.vocabulary)) return;
    data.vocabulary.forEach((v) => {
      const korean = String(v.korean || '').trim();
      if (!korean || seen.has(korean)) return;
      seen.add(korean);
      list.push({
        korean,
        meaning: String(v.meaning || '').trim(),
      });
    });
  });

  return list;
}

/**
 * Filter sentences using OR logic across selected grammars, prioritizing
 * sentences that match more selected grammars.
 */
export function filterAndRankSentences({
  sentences,
  selectedGrammarIds,
  vocabScopeOrder,
  allowExtraVocab,
}) {
  if (!Array.isArray(sentences) || !selectedGrammarIds.length) return [];
  const selectedSet = new Set(selectedGrammarIds);

  const scored = [];
  sentences.forEach((s, index) => {
    const gIds = s.grammarIds || [];
    if (!gIds.length) return;
    if ((s.minVocabOrder || 1) > vocabScopeOrder) return;
    if (!allowExtraVocab && s.hasExtraVocab) return;

    // Strict subset: NEVER include a sentence that uses an unselected grammar
    const allAllowed = gIds.every((gid) => selectedSet.has(gid));
    if (!allAllowed) return;

    scored.push({ sentence: s, matchCount: gIds.length, index });
  });

  scored.sort((a, b) => b.matchCount - a.matchCount || a.index - b.index);
  return scored.map((item) => item.sentence);
}

/**
 * Detect vocabulary-grammar mismatch or missing base sentence endings
 * when filtered static sentences are empty.
 */
export function detectMismatch({
  grammars,
  sentences,
  selectedGrammarIds,
  vocabScopeOrder,
  allowExtraVocab,
}) {
  if (!selectedGrammarIds.length) {
    return { hasMismatch: false };
  }

  const currentMatches = filterAndRankSentences({
    sentences,
    selectedGrammarIds,
    vocabScopeOrder,
    allowExtraVocab,
  });

  if (currentMatches.length > 0) {
    return { hasMismatch: false };
  }

  const selectedSet = new Set(selectedGrammarIds);
  const selectedGrammars = (grammars || []).filter((g) => selectedSet.has(g.id));
  const hasEndingGrammar = selectedGrammarIds.some((id) => ENDING_GRAMMAR_IDS.includes(id));

  const requiredVocabOrder = Math.max(
    vocabScopeOrder,
    ...selectedGrammars.map((g) => g.minVocabOrder || 1)
  );

  const expandedMatches =
    requiredVocabOrder > vocabScopeOrder
      ? filterAndRankSentences({
          sentences,
          selectedGrammarIds,
          vocabScopeOrder: requiredVocabOrder,
          allowExtraVocab,
        })
      : [];

  const extraMatches = !allowExtraVocab
    ? filterAndRankSentences({
        sentences,
        selectedGrammarIds,
        vocabScopeOrder,
        allowExtraVocab: true,
      })
    : [];

  const withEndingsIds = Array.from(new Set([...selectedGrammarIds, ...BASE_ENDING_IDS]));
  const endingsMatches = !hasEndingGrammar
    ? filterAndRankSentences({
        sentences,
        selectedGrammarIds: withEndingsIds,
        vocabScopeOrder,
        allowExtraVocab,
      })
    : [];

  const requiredScope = VOCAB_SCOPES.find((s) => s.order === requiredVocabOrder);

  return {
    hasMismatch: true,
    missingEnding: !hasEndingGrammar,
    requiredVocabOrder,
    requiredLabel: requiredScope ? requiredScope.label : `Chương ${requiredVocabOrder}`,
    canFixByExpandScope: expandedMatches.length > 0,
    canFixByExtraVocab: extraMatches.length > 0,
    canFixByAddBaseEndings: endingsMatches.length > 0 || !hasEndingGrammar,
  };
}

/**
 * Fisher-Yates shuffle that avoids keeping the same current sentence at index 0.
 */
export function shuffleSentences(list, currentId = null) {
  const copy = [...list];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  if (copy.length > 1 && currentId && copy[0].id === currentId) {
    [copy[0], copy[1]] = [copy[1], copy[0]];
  }
  return copy;
}

/**
 * Normalize AI drill payload into the standard sentence card structure.
 */
export function normalizeAiDrill(drill) {
  if (!drill || !drill.vietnamese || !drill.korean) {
    return null;
  }
  return {
    id: `ai_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
    isAiGenerated: true,
    vietnamese: String(drill.vietnamese).trim(),
    korean: String(drill.korean).trim(),
    extraVocab: Array.isArray(drill.extraVocab)
      ? drill.extraVocab
          .filter((v) => v && v.korean)
          .map((v) => ({
            korean: String(v.korean).trim(),
            meaning: String(v.meaning || '').trim(),
          }))
      : [],
    grammarPatterns: Array.isArray(drill.grammarPatterns) ? drill.grammarPatterns : [],
    explanation: String(drill.explanation || '').trim(),
    alternatives: Array.isArray(drill.alternatives) ? drill.alternatives.filter(Boolean) : [],
  };
}
