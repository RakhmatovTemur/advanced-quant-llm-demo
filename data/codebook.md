# Codebook for coding paragraphs of education policy texts (v2)

You will code short paragraphs taken from official education texts (laws, decrees, programmes, curriculum standards).
Each paragraph is one **unit**. Units are shuffled and anonymised; you do not see which document a unit comes from or when
it was written. Do not try to guess. Code only what the paragraph itself says.

Each unit has: `uid` (opaque id), `part` (what kind of paragraph the translator judged it to be: preamble, goal, principle,
task, target, structure, definition), and `text` (an English translation; Uzbek terms are kept in [brackets], e.g.
"spirituality [ma'naviyat]", "upbringing [tarbiya]", "cadres [kadrlar]").

## General rules
1. **Multi-label.** In each layer, give every code that clearly applies. Separate codes with `;`.
2. **Clearly applies** = the paragraph states it, or names it as an aim, a task, a principle or a justification. Do not code
   what is merely implied, and do not code from a single generic word (e.g. "development" alone is not economic need).
3. **Nothing applies → write the layer's 0-code** (A0, B0, C0, D0). Never leave a layer empty.
4. Code the **content of education purposes and measures**. A paragraph that only says who signs, who controls, or when
   the act enters into force gets A0, B0, C0 (or X5 if it is about governance), D0, N.
5. Lists: if a paragraph is one list item ("— being able to read simple construction drawings"), code that item on its own.

## Layer A — the seven objectives of the 1918 U.S. *Cardinal Principles of Secondary Education*
| Code | Objective | Code it when the paragraph is about … |
|---|---|---|
| A1 | Health | physical health, physical education, sport, hygiene, nutrition, healthy lifestyle, medical care of pupils |
| A2 | Command of fundamental processes | literacy, numeracy, subject knowledge (maths, science, history as a subject, languages), computer literacy, thinking skills, competences, "knowledge, skills and abilities" |
| A3 | Worthy home-membership | family, parents' role, preparing for family life, respect for parents *as family life*, family–school cooperation |
| A4 | Vocation | preparing for an occupation, professional/vocational skills, career guidance, labour training, employment of graduates |
| A5 | Citizenship (civic education) | knowledge of the state, rights and laws, civic duty, social activity, patriotism / love of the homeland, legal culture |
| A6 | Worthy use of leisure | arts, music, culture, reading for pleasure, clubs and circles, extracurricular hobbies, recreation, museums, tourism |
| A7 | Ethical character | morality, virtues, manners, spirituality, honesty, discipline, moral upbringing of character |
| A0 | none of the above | |

## Layer B — three goals of education (Labaree 1997)
| Code | Goal | Code it when … |
|---|---|---|
| B1 | Democratic equality | schooling forms **citizens**, or the paragraph is about **equal access / equal treatment / inclusion / free and universal** education for all |
| B2 | Social efficiency | schooling supplies the **economy / state** with trained workers or cadres; matching training to labour-market or sector needs; human capital for national development |
| B3 | Social mobility | schooling as an **individual's** advantage: credentials, diplomas, competition for places, individual choice of track or school, selecting and rewarding the gifted/talented, individual career advancement |
| B0 | none | |

## Layer C — substantive codes for this corpus
| Code | Label | Code it when the paragraph mentions or aims at … |
|---|---|---|
| C1 | Loyalty and ideology | ideology; the "idea of national independence"; the "national idea"; devotion/loyalty to the Motherland, the people, the state or its leader; patriotism (also code A5); "ideological immunity"; protecting youth from "alien" or "destructive" ideas; study of the President's works |
| C2 | Spirituality and morality | spirituality [ma'naviyat]; enlightenment [ma'rifat] in the moral sense; spiritual-moral upbringing [tarbiya]; etiquette, manners; virtues; "spiritually mature / harmoniously developed" person **when the moral/spiritual side is explicit** |
| C3 | National identity and heritage | national values and traditions; the heritage of ancestors and great thinkers; national history and culture as identity; the state language as identity; "Renaissance"; Jadids (Jadidism) |
| C4 | Religion and secularism | secular character of education; religion, religious knowledge, history of religions; religious tolerance / inter-confessional harmony; religious extremism, fanaticism |
| C5 | Manpower | cadres [kadrlar]; personnel training; needs of the labour market, employers or sectors of the economy; production as the "customer" of training; quotas/plans for training specialists |
| C6 | International benchmarking | international standards; international ratings, rankings or indices; PISA, TIMSS, PIRLS, TALIS, ISCED; international accreditation; advanced foreign experience / best practice; recognition of diplomas abroad; international competitiveness; foreign partner institutions |
| C7 | Structure and tracking | length of schooling (years, grades), compulsory education, levels and stages, types of institutions (school, lyceum, college, technikum, university), tracks/profiles, admission and transition between levels |
| X1 | Quality of learning and curriculum | curriculum and textbook content, teaching methods, learning outcomes, assessment of pupils, quality of education |
| X2 | Teachers | teacher training, qualification, attestation, status, pay, workload, prestige |
| X3 | Access, equity, inclusion, infrastructure | coverage/enrolment, inclusive education, children with disabilities, rural/regional gaps, buildings, equipment, transport, meals |
| X4 | Digital | ICT, computers, internet, digital/e-learning platforms |
| X5 | Governance and finance | management, financing, autonomy, private/non-state provision, public–private partnership, monitoring and control bodies |
| X6 | Foreign languages | teaching or learning foreign languages (English etc.) |
| C0 | none | |

## Layer D — legitimation: the reason the paragraph itself gives
Code only a reason **stated** in the paragraph ("in order to …", "in accordance with …", "taking into account …",
"in connection with …", "as noted by the President …", a preamble's statement of a problem or achievement). A purpose
stated as an aim ("to bring up a harmoniously developed generation") is a purpose, not a legitimation — code it in A–C.
| Code | Reason given | Examples |
|---|---|---|
| D1 | The leader | the President's words, initiatives, addresses, works, or instructions |
| D2 | History, ancestors, tradition | the nation's history, ancestors' heritage, traditions as the reason |
| D3 | International practice | international standards, experience, rankings or commitments as the reason |
| D4 | Economic need | needs of the economy, labour market, modernisation, development, investment |
| D5 | Evidence or diagnosis | data, statistics, assessment results, inspections, or a concrete stated shortcoming/problem ("cases when teachers fail attestation …") |
| D6 | Legal mandate | carrying out another law, decree, programme or the Constitution ("in pursuance of …", "in accordance with the Law …") |
| D7 | Threat or security | extremism, terrorism, "alien"/destructive ideas, ideological threats, dangers of globalisation, protection of youth or of stability |
| D0 | no reason given | the paragraph only says what is to be done or how |

## Layer T — quantified targets
| Code | When |
|---|---|
| L | a quantified, externally checkable **learning-outcome** target (score, rank in an assessment, share of pupils reaching a level, pass rate) |
| O | another quantified target (coverage %, number of schools built, salary level, share of teachers with a degree, a ranking of universities, etc.) with a number |
| N | no quantified target |

## Output format (strict)
A CSV with header `uid,A,B,C,D,T` and one row per unit, in the order given. Multi-codes joined with `;` and no spaces,
e.g. `u4f2a91,A2;A7,B0,C2;X1,D0,N`. Use only the codes above. Every uid exactly once.

## Decision rules added after the pilot (v3) — apply these exactly
1. **Stubs and headings.** An empty stem or locator ("3. Establish that:", "d) in colleges:") → A0,B0,C0,D0,N. A heading that names a topic ("Article 20. Inclusive education") → code that topic in C (and A/B only if the heading itself states a purpose); D0, N.
2. **Units outside education** (income status, medical care, social protection unrelated to schooling) → all 0-codes. A unit that only says who controls/monitors something → X5.
3. **Cadres.** Any mention of cadres/personnel training → C5. Add **B2** only when training is framed as supplying the economy, a sector or the state. Add **A4** when the unit is about preparing people for an occupation (incl. retraining and advanced training), not when "training of cadres" is just a label for higher education in general. Teacher cadres → X2 and C5.
4. **A2 vs X1.** A learning-outcome item ("being able to read drawings") → A2;X1. Curriculum, textbook or method design without a stated outcome → X1 only.
5. **C2 needs explicit moral or spiritual wording** (ma'naviyat, morality, spiritual-moral, etiquette, virtues). A bare "upbringing [tarbiya]" or "personal qualities" → not C2 (use A7 only if character/ethics is explicit).
6. **C3.** The Uzbek language as a school subject → not C3. Love of / respect for the state language, preserving national language and culture, ancestors, traditions → C3.
7. **C7 only when structure is the subject** (duration, levels, types, tracks, admission/transition), not when a level is merely the setting.
8. **Patriotism** → A5 and C1 (not B1 unless equal citizenship/access is stated).
9. **B1** → free/universal education, the right to education, access for left-out groups (remote areas, disabilities, girls, minors not covered). Not canteens, dormitories or general facilities.
10. **D: purpose vs reason.** "with the aim of / in order to [purpose]" → that is a purpose: D0 unless the stated aim is itself one of D1–D7. "In accordance with / on the basis of / taking into account X" → code X's category (international requirements → D3; labour-market needs → D4; another law/decree/programme → D6). A reference to the same act's annex, or "in this connection", → D0. A description ("corresponds to international standards") is not a reason → D0. A preamble statement of achievements or problems → D5.
11. **T.** Deadlines, durations, structural numbers ("two-year", "grade IX"), curricular quantities ("recite 4–5 texts") → N. Table rows with baseline/target values, and explicit numeric targets → O (or L if the number is a learning outcome).
