/* 과정추천 엔진: 태그 매칭(R1) + 수강 이력 기반 예측(R2). 학습 데이터 없이 규칙과 점수만으로 추천한다. */
(function (g) {
  var YEAR = 2026;

  function sessionStart(s) { return new Date(YEAR, s[0] - 1, Math.max(s[1], 1)); }

  function sessionLabel(s) {
    if (!s[1]) return s[0] + '월 (일정 미정)';
    return s[0] + '월 ' + s[1] + '일~' + (s[2] === s[0] ? '' : s[2] + '월 ') + s[3] + '일';
  }

  // today 이후 시작하는 가장 이른 개강 일정. 없으면 null.
  function nextSession(course, today) {
    var t = today || new Date();
    var t0 = new Date(t.getFullYear(), t.getMonth(), t.getDate());
    for (var i = 0; i < course.sessions.length; i++) {
      if (sessionStart(course.sessions[i]) >= t0) return { start: sessionStart(course.sessions[i]), label: sessionLabel(course.sessions[i]), session: course.sessions[i] };
    }
    return null;
  }

  function monthsLabel(course) {
    var seen = [];
    course.sessions.forEach(function (s) { if (seen.indexOf(s[0]) < 0) seen.push(s[0]); });
    return seen.map(function (m) { return m + '월'; }).join(', ');
  }

  function intersect(a, b) { return a.filter(function (t) { return b.indexOf(t) >= 0; }); }

  function byCodeThenSession(x, y) { return x.course.code < y.course.code ? -1 : 1; }

  // 업종 조건: 제조업이 아니면 제조업 전용 과정은 후보에서 제외하고 공통 과정만 남긴다.
  function filterIndustry(courses, industry) {
    if (industry && industry !== '제조업') return courses.filter(function (c) { return c.ind === '공통'; });
    return courses;
  }

  // 개강 예정 과정이 충분하면 그것만, 아니면 전체를 대상으로 한다.
  function preferUpcoming(scored, n, today) {
    var up = scored.filter(function (x) { return nextSession(x.course, today); });
    return up.length >= n ? up : scored;
  }

  // R1. 점수 = |U ∩ Tc|, 동점이면 |U ∩ Tc| / |Tc| 가 높은 과정을 앞에 둔다.
  function recommendByTags(courses, user, opts) {
    opts = opts || {};
    var n = opts.n || 3, U = user.jobs || [], exclude = opts.exclude || [];
    if (!U.length) return [];
    var scored = filterIndustry(courses, user.industry)
      .filter(function (c) { return exclude.indexOf(c.code) < 0 && c.tags.length && (!opts.allow || opts.allow(c)); })
      .map(function (c) {
        var m = intersect(U, c.tags);
        return {
          course: c, score: m.length, ratio: m.length / c.tags.length, matched: m, fit: Math.round(100 * m.length / U.length),
          basis: { method: 'R1', userTags: U, courseTags: c.tags, matched: m, score: m.length, ratio: m.length / c.tags.length,
                   industryRule: user.industry && user.industry !== '제조업' ? '제조업이 아니므로 "공통" 과정만 후보로 사용' : null }
        };
      })
      .filter(function (x) { return x.score > 0; })
      .sort(function (a, b) { return (b.score - a.score) || (b.ratio - a.ratio) || byCodeThenSession(a, b); });
    return (opts.upcomingOnly === false ? scored : preferUpcoming(scored, n, opts.today)).slice(0, n);
  }

  // R2. 들은 과정의 태그로 관심 벡터를 만들고, 아직 안 들은 과정과 코사인 유사도가 높은 순으로 추천한다.
  function recommendByHistory(courses, takenCodes, opts) {
    opts = opts || {};
    var n = opts.n || 3;
    var taken = courses.filter(function (c) { return takenCodes.indexOf(c.code) >= 0; });
    var takenTitles = taken.map(function (c) { return c.title; });
    var vec = {}, norm = 0;
    taken.forEach(function (c) { c.tags.forEach(function (t) { vec[t] = (vec[t] || 0) + 1; }); });
    Object.keys(vec).forEach(function (t) { norm += vec[t] * vec[t]; });
    norm = Math.sqrt(norm);
    if (!norm) return [];
    var scored = filterIndustry(courses, opts.industry)
      .filter(function (c) { return takenCodes.indexOf(c.code) < 0 && takenTitles.indexOf(c.title) < 0 && c.tags.length && (!opts.allow || opts.allow(c)); })
      .map(function (c) {
        var dot = 0;
        c.tags.forEach(function (t) { dot += vec[t] || 0; });
        var cos = dot / (norm * Math.sqrt(c.tags.length));
        return {
          course: c, score: cos, ratio: cos, matched: c.tags.filter(function (t) { return vec[t]; }), fit: Math.round(100 * cos),
          basis: { method: 'R2', vec: vec, norm: norm, dot: dot, cos: cos, courseTags: c.tags, nTc: c.tags.length,
                   matched: c.tags.filter(function (t) { return vec[t]; }),
                   industryRule: opts.industry && opts.industry !== '제조업' ? '제조업이 아니므로 "공통" 과정만 후보로 사용' : null }
        };
      })
      .filter(function (x) { return x.score > 0; })
      .sort(function (a, b) { return (b.score - a.score) || byCodeThenSession(a, b); });
    return (opts.upcomingOnly === false ? scored : preferUpcoming(scored, n, opts.today)).slice(0, n);
  }

  function mulberry32(seed) {
    return function () {
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // 가상 수강 이력: 제조업 학습자를 가정하고 직무 태그를 차례로 배정한 뒤,
  // 그 직무와 관련된 과정 중 3개를 고정 시드로 무작위 추출해 2개는 수강 이력, 1개는 숨김 과정으로 쓴다.
  function makeVirtualLearners(courses, jobTags, count, seed) {
    var rand = mulberry32(seed == null ? 2026 : seed), out = [];
    for (var i = 0; i < (count || 18); i++) {
      var job = jobTags[i % jobTags.length];
      var pool = courses.filter(function (c) { return c.tags.indexOf(job) >= 0; });
      var seen = {}, uniq = [];
      pool.forEach(function (c) { if (!seen[c.title]) { seen[c.title] = 1; uniq.push(c); } });
      for (var k = uniq.length - 1; k > 0; k--) {
        var j = Math.floor(rand() * (k + 1)), tmp = uniq[k]; uniq[k] = uniq[j]; uniq[j] = tmp;
      }
      if (uniq.length < 3) continue;
      out.push({ id: i + 1, job: job, industry: '제조업', history: [uniq[0].code, uniq[1].code], hidden: uniq[2].code });
    }
    return out;
  }

  // 숨긴 과정이 상위 K개 추천에 들어가는 비율(HitRate@K). R0 는 무작위 K개를 뽑을 때의 기댓값.
  function evaluateVirtual(courses, learners, k) {
    var hitsR1 = 0, hitsR2 = 0, r0 = 0;
    learners.forEach(function (l) {
      var r1 = recommendByTags(courses, { industry: l.industry, jobs: [l.job] }, { n: k, exclude: l.history, upcomingOnly: false });
      var r2 = recommendByHistory(courses, l.history, { n: k, industry: l.industry, upcomingOnly: false });
      if (r1.some(function (x) { return x.course.code === l.hidden; })) hitsR1++;
      if (r2.some(function (x) { return x.course.code === l.hidden; })) hitsR2++;
      r0 += k / (filterIndustry(courses, l.industry).length - l.history.length);
    });
    var N = learners.length;
    return { n: N, k: k, r1: hitsR1 / N, r2: hitsR2 / N, r0: r0 / N, hitsR1: hitsR1, hitsR2: hitsR2 };
  }

  // ── 비교 기준(Baseline) 과 평가 도구 ─────────────────────────────────────
  // B1. 과정명 글자 bigram 코사인 유사도 기반 추천 (태그를 쓰지 않는 독립된 비교 알고리즘)
  function bigramMap(text) {
    var t = String(text).toLowerCase().replace(/[^0-9a-z가-힣]/g, ''), m = {};
    for (var i = 0; i < t.length - 1; i++) { var b = t.slice(i, i + 2); m[b] = (m[b] || 0) + 1; }
    return m;
  }
  function cosMap(a, b) {
    var dot = 0, na = 0, nb = 0, k;
    for (k in a) { na += a[k] * a[k]; if (b[k]) dot += a[k] * b[k]; }
    for (k in b) nb += b[k] * b[k];
    return na && nb ? dot / Math.sqrt(na * nb) : 0;
  }
  function recommendByTitle(courses, takenCodes, opts) {
    opts = opts || {};
    var n = opts.n || 3;
    var taken = courses.filter(function (c) { return takenCodes.indexOf(c.code) >= 0; });
    var takenTitles = taken.map(function (c) { return c.title; });
    var profile = {};
    taken.forEach(function (c) { var m = bigramMap(c.title); for (var k in m) profile[k] = (profile[k] || 0) + m[k]; });
    var seen = {};
    var scored = filterIndustry(courses, opts.industry)
      .filter(function (c) { if (takenCodes.indexOf(c.code) >= 0 || takenTitles.indexOf(c.title) >= 0 || seen[c.title]) return false; seen[c.title] = 1; return true; })
      .map(function (c) { var s = cosMap(profile, bigramMap(c.title)); return { course: c, score: s, ratio: s, matched: [], fit: Math.round(100 * s) }; })
      .filter(function (x) { return x.score > 0; })
      .sort(function (a, b) { return (b.score - a.score) || byCodeThenSession(a, b); });
    return scored.slice(0, n);
  }

  function uniqByTitle(list) { var seen = {}; return list.filter(function (c) { if (seen[c.title]) return false; seen[c.title] = 1; return true; }); }
  function shuffle(arr, rand) {
    for (var k = arr.length - 1; k > 0; k--) { var j = Math.floor(rand() * (k + 1)), t = arr[k]; arr[k] = arr[j]; arr[j] = t; }
    return arr;
  }

  // 정답 기준 A (태그형): 같은 직무 태그를 가진 과정에서 이력 2개 + 숨김 1개를 뽑는다. → 태그 기반 알고리즘에 유리한 기준
  function makeLearnersTagTruth(courses, jobTags, count, seed) {
    return makeVirtualLearners(courses, jobTags, count, seed).map(function (l) { return Object.assign({ truth: 'tag' }, l); });
  }
  // 정답 기준 B (제목 유사형): 과정명이 비슷한 과정끼리 "같은 시리즈/주제"라고 보고, 태그를 전혀 쓰지 않고 뽑는다.
  //   임의의 과정 A → A와 제목이 가장 비슷한 상위 5개 중 2개 → 이력(A, 1개)과 숨김(다른 1개). → 제목 유사도 알고리즘에 유리한 기준
  function makeLearnersTitleTruth(courses, count, seed) {
    var rand = mulberry32(seed == null ? 2026 : seed), pool = uniqByTitle(courses), out = [], guard = 0;
    var bm = pool.map(function (c) { return bigramMap(c.title); });
    while (out.length < count && guard++ < count * 20) {
      var ai = Math.floor(rand() * pool.length);
      var sims = pool.map(function (c, i) { return { i: i, s: i === ai ? -1 : cosMap(bm[ai], bm[i]) }; }).sort(function (x, y) { return y.s - x.s; });
      if (sims[2].s < 0.2) continue;
      var pick = shuffle([sims[0].i, sims[1].i, sims[2].i], rand);
      out.push({ id: out.length + 1, truth: 'title', job: null, industry: '제조업', history: [pool[ai].code, pool[pick[0]].code], hidden: pool[pick[1]].code });
    }
    return out;
  }

  // Wilson 95% 신뢰구간
  function wilson(k, n) {
    if (!n) return [0, 0];
    var z = 1.96, p = k / n, d = 1 + z * z / n;
    var c = (p + z * z / (2 * n)) / d, h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
    return [Math.max(0, c - h), Math.min(1, c + h)];
  }

  // 추천 방식 × 정답 기준 교차 평가. 같은 학습자 집합에 모든 알고리즘을 똑같이 적용한다.
  //  R0 무작위(기댓값) / R1 태그 매칭(이력 과정의 태그 합집합을 조건으로 사용) / R2 이력 코사인 / B1 과정명 유사도
  function evaluateMatrix(courses, jobTags, opts) {
    opts = opts || {};
    var k = opts.k || 5, N = opts.n || 200, seed = opts.seed == null ? 2026 : opts.seed;
    var truths = { tag: makeLearnersTagTruth(courses, jobTags, N, seed), title: makeLearnersTitleTruth(courses, N, seed) };
    var res = { k: k, seed: seed, truths: {} };
    Object.keys(truths).forEach(function (tk) {
      var L = truths[tk], hits = { R1: 0, R2: 0, B1: 0 }, r0 = 0;
      L.forEach(function (l) {
        var U = [];
        courses.filter(function (c) { return l.history.indexOf(c.code) >= 0; }).forEach(function (c) { c.tags.forEach(function (t) { if (U.indexOf(t) < 0) U.push(t); }); });
        var has = function (list) { return list.some(function (x) { return x.course.code === l.hidden || (courseTitleOf(courses, l.hidden) === x.course.title); }); };
        if (has(recommendByTags(courses, { industry: l.industry, jobs: U }, { n: k, exclude: l.history, upcomingOnly: false }))) hits.R1++;
        if (has(recommendByHistory(courses, l.history, { n: k, industry: l.industry, upcomingOnly: false }))) hits.R2++;
        if (has(recommendByTitle(courses, l.history, { n: k, industry: l.industry }))) hits.B1++;
        r0 += k / (uniqByTitle(filterIndustry(courses, l.industry)).length - l.history.length);
      });
      var n = L.length;
      res.truths[tk] = { n: n, R0: { rate: r0 / n }, R1: rate(hits.R1, n), R2: rate(hits.R2, n), B1: rate(hits.B1, n) };
    });
    function rate(h, n) { var ci = wilson(h, n); return { hits: h, rate: n ? h / n : 0, ci: ci }; }
    return res;
  }
  function courseTitleOf(courses, code) { for (var i = 0; i < courses.length; i++) if (courses[i].code === code) return courses[i].title; return null; }

  g.SSUPPick = {
    nextSession: nextSession, monthsLabel: monthsLabel, sessionLabel: sessionLabel,
    recommendByTags: recommendByTags, recommendByHistory: recommendByHistory, recommendByTitle: recommendByTitle,
    makeVirtualLearners: makeVirtualLearners, evaluateVirtual: evaluateVirtual,
    makeLearnersTagTruth: makeLearnersTagTruth, makeLearnersTitleTruth: makeLearnersTitleTruth, evaluateMatrix: evaluateMatrix, wilson: wilson
  };
})(typeof globalThis !== 'undefined' ? globalThis : window);
