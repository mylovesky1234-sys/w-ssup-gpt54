/* PICK 2차 실험 알고리즘 (기존 R1·R2는 pick-engine.js 그대로 유지)
 * - BM25: 자연어 교육 요구 ↔ 과정명 텍스트 적합도(문자 2-gram, 비교군)
 * - R3 하이브리드: S(c) = α·S_tag + β·S_history + γ·S_text (α+β+γ=1, 쓸 수 없는 요소는 빼고 나머지 가중치를 다시 1로 맞춤)
 * 과정 데이터에는 과정 설명이 없으므로 텍스트 적합도는 과정명만 사용한다.
 * 브라우저(window.SSUPPickR3)와 Node(vm) 양쪽에서 동작한다. */
(function (g) {
  var STOP = ['싶음', '싶다', '싶어', '싶고', '배우고', '하고', '알고', '제대로', '방법', '수준', '직접', '있음', '하는', '해야', '함', '중', '처음', '막'];

  function norm(s) { return String(s || '').toLowerCase().replace(/[()\[\]{}.,·:;!?'"\/&+\-~]/g, ' '); }
  // 문자 2-gram(한글) + 영문·숫자 단어 토큰
  function tokens(s, isQuery) {
    var out = [];
    norm(s).split(/\s+/).forEach(function (w) {
      if (!w || (isQuery && STOP.indexOf(w) >= 0)) return;
      if (/^[a-z0-9]+$/.test(w)) { if (w.length > 1) out.push(w); return; }
      if (w.length === 1) { out.push(w); return; }
      for (var i = 0; i < w.length - 1; i++) out.push(w.slice(i, i + 2));
    });
    return out;
  }

  function filterIndustry(courses, industry) {
    if (industry && industry !== '제조업') return courses.filter(function (c) { return c.ind === '공통'; });
    return courses;
  }

  // BM25 인덱스(과정명). 같은 과정 목록이면 다시 만들지 않는다.
  var _idx = null, _idxSrc = null;
  function index(courses) {
    if (_idxSrc === courses && _idx) return _idx;
    var df = {}, docs = {}, total = 0;
    courses.forEach(function (c) {
      var t = tokens(c.title), tf = {};
      t.forEach(function (x) { tf[x] = (tf[x] || 0) + 1; });
      Object.keys(tf).forEach(function (x) { df[x] = (df[x] || 0) + 1; });
      docs[c.code] = { tf: tf, len: t.length }; total += t.length;
    });
    _idx = { df: df, docs: docs, N: courses.length, avg: total / Math.max(1, courses.length) }; _idxSrc = courses;
    return _idx;
  }
  function bm25(courses, query) {
    var ix = index(courses), q = tokens(query, true), k1 = 1.2, b = 0.75, out = {};
    var qtf = {}; q.forEach(function (x) { qtf[x] = 1; });
    courses.forEach(function (c) {
      var d = ix.docs[c.code], s = 0, hit = [];
      Object.keys(qtf).forEach(function (t) {
        var f = d.tf[t]; if (!f) return;
        var idf = Math.log(1 + (ix.N - ix.df[t] + 0.5) / (ix.df[t] + 0.5));
        s += idf * (f * (k1 + 1)) / (f + k1 * (1 - b + b * d.len / ix.avg)); hit.push(t);
      });
      out[c.code] = { s: s, hit: hit };
    });
    return out;
  }

  function candidates(courses, user, opts) {
    var ex = (opts && opts.exclude) || user.history || [];
    var exTitles = courses.filter(function (c) { return ex.indexOf(c.code) >= 0; }).map(function (c) { return c.title; });
    var allow = opts && opts.allow; // 선택: 추천 후보 제한(예: 특화과정 제외). 수강이력·BM25 통계는 전체 과정 기준 유지
    return filterIndustry(courses, user.industry).filter(function (c) { return ex.indexOf(c.code) < 0 && exTitles.indexOf(c.title) < 0 && (!allow || allow(c)); });
  }

  // 텍스트 비교군(BM25만)
  function recommendByText(courses, user, opts) {
    opts = opts || {};
    var pool = candidates(courses, user, opts), sc = bm25(courses, user.need || '');
    return pool.map(function (c) { return { course: c, score: sc[c.code].s, basis: { method: 'BM25', terms: sc[c.code].hit } }; })
      .filter(function (x) { return x.score > 0; })
      .sort(function (a, b) { return (b.score - a.score) || (a.course.tags.length - b.course.tags.length) || (a.course.code < b.course.code ? -1 : 1); })
      .slice(0, opts.n || 5);
  }

  // 요소 점수(0~1). 쓸 수 없는 요소는 null.
  function components(courses, user, pool) {
    var U = user.jobs || [];
    var taken = courses.filter(function (c) { return (user.history || []).indexOf(c.code) >= 0; });
    var vec = {}, vn = 0;
    taken.forEach(function (c) { c.tags.forEach(function (t) { vec[t] = (vec[t] || 0) + 1; }); });
    Object.keys(vec).forEach(function (t) { vn += vec[t] * vec[t]; }); vn = Math.sqrt(vn);
    var tx = user.need ? bm25(courses, user.need) : null, txMax = 0;
    if (tx) pool.forEach(function (c) { txMax = Math.max(txMax, tx[c.code].s); });
    return pool.map(function (c) {
      var m = U.filter(function (t) { return c.tags.indexOf(t) >= 0; });
      var sTag = U.length && c.tags.length ? m.length / Math.sqrt(U.length * c.tags.length) : null;
      var dot = 0; c.tags.forEach(function (t) { dot += vec[t] || 0; });
      var sHist = vn && c.tags.length ? dot / (vn * Math.sqrt(c.tags.length)) : null;
      var sText = tx && txMax > 0 ? tx[c.code].s / txMax : null;
      return { course: c, tag: sTag, hist: sHist, text: sText, matchedTags: m, histTags: c.tags.filter(function (t) { return vec[t]; }), terms: tx ? tx[c.code].hit : [] };
    });
  }

  // R3. weights = {a: α, b: β, g: γ}. 쓸 수 있는 요소만으로 가중치를 다시 정규화한다.
  function recommendHybrid(courses, user, opts) {
    opts = opts || {};
    var w = opts.weights || { a: 0.4, b: 0.3, g: 0.3 };
    var pool = candidates(courses, user, opts), comp = components(courses, user, pool);
    var avail = { a: comp.some(function (x) { return x.tag !== null; }) ? w.a : 0, b: comp.some(function (x) { return x.hist !== null; }) ? w.b : 0, g: comp.some(function (x) { return x.text !== null; }) ? w.g : 0 };
    var sum = avail.a + avail.b + avail.g;
    if (!sum) return [];
    var ea = avail.a / sum, eb = avail.b / sum, eg = avail.g / sum;
    return comp.map(function (x) {
      var s = ea * (x.tag || 0) + eb * (x.hist || 0) + eg * (x.text || 0);
      return { course: x.course, score: s, fit: Math.round(100 * s),
        basis: { method: 'R3', weights: { a: ea, b: eb, g: eg }, tag: x.tag, hist: x.hist, text: x.text, matchedTags: x.matchedTags, histTags: x.histTags, terms: x.terms } };
    }).filter(function (x) { return x.score > 0; })
      // 동점 처리: 코드순 대신 텍스트 적합도 → 태그 적합도 → 태그가 적은(더 특화된) 과정 순
      .sort(function (a, b) { return (b.score - a.score) || ((b.basis.text || 0) - (a.basis.text || 0)) || ((b.basis.tag || 0) - (a.basis.tag || 0)) || (a.course.tags.length - b.course.tags.length) || (a.course.code < b.course.code ? -1 : 1); })
      .slice(0, opts.n || 5);
  }

  // 실제 점수 산출 근거로 만든 추천 이유(사람이 읽는 문장)
  function reason(item) {
    var b = item.basis, parts = [];
    if (b.method === 'BM25') return b.terms.length ? '요구 문장과 과정명이 겹치는 표현: ' + b.terms.slice(0, 4).join(', ') : '';
    if (b.tag) parts.push('직무 태그 일치(' + b.matchedTags.join(', ') + ') ' + Math.round(b.tag * 100) + '점×' + b.weights.a.toFixed(2));
    if (b.hist) parts.push('수강이력과 비슷한 분야(' + b.histTags.join(', ') + ') ' + Math.round(b.hist * 100) + '점×' + b.weights.b.toFixed(2));
    if (b.text) parts.push('교육 요구와 과정명 일치(' + b.terms.slice(0, 4).join(', ') + ') ' + Math.round(b.text * 100) + '점×' + b.weights.g.toFixed(2));
    return parts.join(' / ');
  }

  // 화면 표시용: 실제로 점수에 반영된 토큰(hit)을 포함하는 사용자 문장 속 단어를 과정명과 겹치는 부분만 잘라 보여 준다.
  function matchWords(need, title, hit) {
    var out = [];
    String(need || '').split(/[^0-9A-Za-z가-힣]+/).forEach(function (w) {
      for (var L = w.length; L >= 2; L--) {
        var pre = w.slice(0, L), low = pre.toLowerCase();
        if (title.toLowerCase().indexOf(low) >= 0) {
          if ((hit || []).some(function (h) { return low.indexOf(h) >= 0; }) && out.indexOf(pre) < 0) out.push(pre);
          break;
        }
      }
    });
    return out;
  }

  g.SSUPPickR3 = { matchWords: matchWords, tokens: tokens, bm25: bm25, candidates: candidates, recommendByText: recommendByText, recommendHybrid: recommendHybrid, components: components, reason: reason };
})(typeof window !== 'undefined' ? window : globalThis);
