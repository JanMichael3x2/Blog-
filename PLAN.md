# Editorial plan

What the daily run writes next. The blog opened on 23 December 2026 and publishes one post a day. The task "Weekly search check" keeps the queue in step with what people type into Google (README, "Weekly search check").

## Rules for every post

1. Facts and numbers are checked before the post is written. A claim that cannot be checked is left out.
2. Hair loss and scalp posts describe cuts and care only, and send medical questions to a doctor.
3. No photos of celebrities, nothing copied from Pinterest or other sites. Covers are drawn with `tools/paint.py`, with no hands and no close-up faces.
4. No post repeats a topic already published. Check `src/data/posts.json` before writing.
5. Every post is written in all 12 languages, in the same plain, practical voice as the posts already in `src/content/posts/en/`. Aim for 300 to 450 words in English.
6. The queue's "Search phrase" is what people really type into Google, taken from the weekly search report. Start the English `seoTitle` with it, use it once in `description` and in the opening lines, and make it the first of the `keywords`. In the other languages, use the words a reader of that language would type, not a word-for-word translation.

## Themes

| Theme | `section` | What it covers | Cover: `--like` |
|---|---|---|---|
| The right cut for your face | `face` | One face shape per post: how to recognise it, the cuts that balance it, the cuts to avoid | `face-shape` |
| Cut of the week | `cut` | One named haircut: what it is, who it suits, how to ask for it | `fade` or `taper` |
| Styling at home | `styling` | Products, blow-drying and daily routines that keep the cut looking the way it left the chair | `products` or `hair-type` |
| Style in a man's life | `life` | What a good haircut does for confidence, work, weddings and first impressions | `confidence` |
| Beard and face | `beard` | Beard shapes and lines that work with the haircut and the face | `beard` |
| Hair and scalp care | `care` | Hair types, washing, thinning hair, heat and climate | `hair-type` or `how-often` |
| In the barber's chair | `chair` | How to brief a barber, how often to cut, what the tools and terms mean | `briefing` or `clippers` |

## Already written (posts 1 to 32)

how-often-to-get-a-haircut, find-your-face-shape (the cover story), clipper-guard-numbers, low-mid-high-fade, taper-vs-fade, clay-wax-pomade-gel, why-a-good-haircut-matters, match-beard-to-haircut, know-your-hair-type, how-to-brief-your-barber, low-taper-fade (queue No. 11), new-haircuts-for-men-2027 (queue No. 12), burst-fade (queue No. 13, written on 31 December 2026; it waits as post 30, after the feature series), buzz-cut (queue No. 14, written on 1 January 2027; it waits as post 31, after burst-fade), slick-back (queue No. 15, written on 2 January 2027; it waits as post 32, after buzz-cut).

The feature series, queue lines 20 to 36, is written in English and waits as posts 13 to 29: big-nose-small-nose (28), what-haircut-suits-me (20), beard-for-shaved-head (21), big-forehead-high-hairline (22), haircut-for-your-hair-type (23), chubby-face-slim-face-cheekbones (24), products-for-thin-hair (25), receding-hairline-cuts (26), look-taller-younger-sharper (27), washing-habits-damage-tests (29), ears-that-stick-out (30), patchy-beard (31), glasses-eyebrows-eyes (32), does-a-cap-make-you-bald (33), head-shape-haircut (34), haircuts-for-a-long-face (35), hairline-shapes (36). Each goes out once its other eleven languages are in (`publish_next.py` passes over a post that is missing one); the daily run keeps writing lines 16 to 19 meanwhile.

## Queue: write these next, in this order

Take the first line that has no post yet. The titles are working titles: give the post a sharper headline, and start `seoTitle` with the search phrase (rule 6).

A line with a date under "Added" came from search data: a style or a question that people type into Google and that the blog had no post for. These lines stand first and are written oldest first; the weekly search check puts its new lines under them (README, "Weekly search check", step 3). The lines without a date are the standing plan, one theme after another. The lines dated 2026-12-29 are the exception: they came from Kai's research into the questions men ask about their own features (forehead, nose, ears, head shape, hairline, glasses) rather than from the search report. They stand with the dated lines and are written in the same way; their briefs are at the end of this file.

The post "New haircuts for men in 2027" lists the styles named most under "People looking for a style" in the week's search report (`git fetch origin search-data`, then `git show origin/search-data:report.md`) and describes each cut. Its only claim about fashion is that men in the UAE are searching for these styles.

| No. | Theme | English working title | Search phrase | Arabic working title | Added |
|---|---|---|---|---|---|
| 11 | cut | The low taper fade: what it is and how to ask for it | `low taper fade` | اللو تيبر فيد: ما هو وكيف تطلبه | 2026-12-24 |
| 12 | cut | New haircuts for men in 2027: the styles men are searching for | `new haircut for men 2027` | قصّات شعر رجالية جديدة في 2027: ما الذي يبحث عنه الرجال | 2026-12-24 |
| 13 | cut | The burst fade: what it is, who it suits and how to ask for it | `burst fade` | البيرست فيد: ما هو ولمن يناسب وكيف تطلبه | 2026-12-24 |
| 14 | cut | The buzz cut: who it suits and how to ask for it | `buzz cut` | قصّة الباز كت: لمن تناسب وكيف تطلبها | 2026-12-24 |
| 15 | styling | The slick back: what it needs and how to style it | `slick back hairstyle` | تسريحة الشعر إلى الخلف: ماذا تحتاج وكيف تصفّفها | 2026-12-24 |
| 16 | beard | How to grow a beard: what to do in the first weeks | `how to grow a beard` | كيف تربّي لحيتك: ماذا تفعل في الأسابيع الأولى | 2026-12-24 |
| 17 | cut | The modern mullet: who it suits and how to ask for it | `mullet haircut` | قصّة المولِت العصرية: لمن تناسب وكيف تطلبها | 2026-12-27 |
| 18 | beard | The beard fade: what it is and how to ask for it | `beard fade` | تدريج اللحية: ما هو وكيف تطلبه | 2026-12-27 |
| 19 | care | Hair colour for men: what to know before you book | `hair color for men` | صبغة شعر رجالي: ما يجب أن تعرفه قبل الحجز | 2026-12-27 |
| 20 | face | What haircut suits me? The four-step check: forehead, cheekbones, jaw and the back of the head | `what haircut suits me` | أي قصّة تناسبني؟ فحص من أربع خطوات: الجبهة والوجنتان والفك ومؤخرة الرأس | 2026-12-29 |
| 21 | beard | Beard styles for a shaved head | `beard styles for bald men` | أشكال اللحية للرأس المحلوق | 2026-12-29 |
| 22 | face | Big forehead or high hairline: the cuts that balance it | `haircut for men with big forehead` | الجبهة العريضة وخطّ الشعر المرتفع: القصّات التي توازنهما | 2026-12-29 |
| 23 | cut | The right haircut for your hair type: straight, wavy, curly, coily, thin or thick | none found yet | القصّة المناسبة لنوع شعرك: ناعم أو مموّج أو مجعّد أو شديد التجعّد أو خفيف أو كثيف | 2026-12-29 |
| 24 | face | Chubby face, slim face or sharp cheekbones: the cut for each | `haircut for men for chubby face` | وجه ممتلئ أو نحيل أو وجنتان بارزتان: القصّة المناسبة لكلٍّ منها | 2026-12-29 |
| 25 | styling | Styling products that make thin hair look fuller | none found yet | منتجات التصفيف التي تجعل الشعر الخفيف يبدو أكثف | 2026-12-29 |
| 26 | care | Receding hairline: the cuts that work and how to ask for them | `haircut for men with receding hairline` | خطّ الشعر المتراجع: القصّات المناسبة وكيف تطلبها | 2026-12-29 |
| 27 | life | Look taller, younger or sharper: what a haircut can change | none found yet | لتبدو أطول أو أصغر سنًّا أو أكثر حدّة: ما الذي يمكن أن تغيّره القصّة | 2026-12-29 |
| 28 | face | Big nose, small nose or long nose: the haircut that balances it | none found yet | أنف كبير أو صغير أو طويل: القصّة التي توازنه | 2026-12-29 |
| 29 | care | Three washing habits that break your hair, and two quick tests for damage | none found yet | ثلاث عادات في غسل الشعر تكسره، واختباران سريعان للتلف | 2026-12-29 |
| 30 | face | Ears that stick out: the cuts that cover them and the fade to avoid | none found yet | الأذنان البارزتان: القصّات التي تغطّيهما والفيد الذي تتجنّبه | 2026-12-29 |
| 31 | beard | Patchy beard: the styles that work | none found yet | اللحية المتفرّقة: الأشكال التي تناسبها | 2026-12-29 |
| 32 | face | Glasses, thick eyebrows or small eyes: where your hair should sit | none found yet | النظارة أو الحاجبان الكثيفان أو العينان الصغيرتان: أين يجب أن يقع شعرك | 2026-12-29 |
| 33 | care | Does a cap make you bald? What a tight hat really does to your hair | none found yet | هل القبّعة تسبّب الصلع؟ ما الذي تفعله القبّعة الضيّقة بشعرك فعلًا | 2026-12-29 |
| 34 | face | Your head shape counts too: wide, long, flat on top or pointed | none found yet | شكل رأسك مهمّ أيضًا: عريض أو طويل أو مسطّح من الأعلى أو مدبّب | 2026-12-29 |
| 35 | face | The best haircuts for a long face | none found yet | أفضل قصّات الشعر للوجه الطويل | 2026-12-29 |
| 36 | face | Widow's peak, uneven or straight: how to wear your hair for your hairline shape | none found yet | خطّ شعر مدبّب أو غير منتظم أو مستقيم: كيف تصفّف شعرك حسب شكل خطّ شعرك | 2026-12-29 |
| 37 | face | The best haircuts for a round face | `haircut for round face men` | أفضل قصّات الشعر للوجه الدائري | |
| 38 | cut | The crew cut: who it suits and how to ask for it | `crew cut` | قصّة الكرو كت: لمن تناسب وكيف تطلبها | |
| 39 | styling | How to blow-dry your hair for volume | `how to blow dry men's hair for volume` | كيف تجفّف شعرك بالمجفّف ليبدو أكثف | |
| 40 | life | The right haircut for a job interview | `haircut for interview men` | القصّة المناسبة لمقابلة العمل | |
| 41 | beard | The right beard for each face shape | `beard styles for face shape` | اللحية المناسبة لكل شكل وجه | |
| 42 | care | How often should a man wash his hair? | `how often should men wash their hair` | كم مرة يغسل الرجل شعره في الأسبوع؟ | |
| 43 | chair | Barbershop terms every man should know | `barber terms` | مصطلحات الحلاقة التي يجب أن يعرفها كل رجل | |
| 44 | face | The best haircuts for a square face | `haircut for square face men` | أفضل قصّات الشعر للوجه المربّع | |
| 45 | cut | The side part: a classic that still works | `side part haircut men` | الفرق الجانبي: قصّة كلاسيكية لا تفقد أناقتها | |
| 46 | styling | A five-minute morning hair routine | `mens hair routine` | روتين صباحي للشعر في خمس دقائق | |
| 47 | life | The groom's guide: when to cut before the wedding | `groom haircut before wedding` | دليل العريس: متى تقصّ شعرك قبل الزفاف؟ | |
| 48 | beard | How to keep a sharp beard line between visits | `beard line up` | كيف تحافظ على تحديد لحيتك بين زيارة وأخرى | |
| 49 | care | Thinning hair: cuts that make it look fuller | `haircuts for thinning hair men` | الشعر الخفيف: قصّات تجعله يبدو أكثف | |
| 50 | chair | Square, rounded or tapered: choosing your neckline | `neckline haircut men` | مربّع أم دائري أم متدرّج: كيف تختار حدّ الرقبة؟ | |
| 51 | face | The best haircuts for an oval face | `haircut for oval face men` | أفضل قصّات الشعر للوجه البيضاوي | |
| 52 | cut | The textured crop: short, modern and easy to keep | `textured crop` | قصّة التكستشر كروب: قصيرة وعصرية وسهلة العناية | |
| 53 | styling | How to style curly hair without frizz | `how to style curly hair men` | كيف تصفّف الشعر المجعّد من دون هيشان | |
| 54 | life | First impressions: what your hair says before you speak | none found yet | الانطباع الأول: ماذا يقول شعرك قبل أن تتكلم؟ | |
| 55 | beard | Short beard, full beard or clean shave: how to choose | `beard or clean shave` | لحية خفيفة أم كاملة أم حلاقة ناعمة: كيف تختار؟ | |
| 56 | care | Looking after your scalp in a hot climate | `scalp care for men` | العناية بفروة الرأس في الأجواء الحارة | |
| 57 | chair | Before your appointment: how to prepare for a good cut | `before a haircut should i wash my hair` | قبل موعدك: كيف تستعدّ لقصّة ناجحة | |

When the queue is used up, add seven new lines to it, one per theme in the same order, on topics not yet covered, each with a search phrase from the week's search report when it has one, and carry on.

## Briefs for the lines dated 2026-12-29

These posts explain; they do not just list rules. Each one keeps the pattern of the series (one feature, each case it can take, one plain instruction per case) and adds, every time:

1. **Why it works**, in plain words: the eye compares, so a big feature is balanced with height or coverage elsewhere, a small one gets a clean, simple frame, and a strong one is shown rather than hidden.
2. **"Find your case in 30 seconds"**: a mirror or side-photo check (eye level, daylight, phone at arm's length) that tells the reader which case is his, and what to do when he is two cases at once.
3. **Every cut name explained** in a few words the first time it appears: a quiff is hair pushed up and back at the front; a French crop is short sides with the top falling onto the forehead.
4. **What to avoid** for each case, not only what to ask for.
5. **A quick table**: your feature, ask for, avoid.
6. **The UAE angle** where it matters: heat and humidity flatten height by the afternoon; sweat and caps; what to use instead of wet-look gel.
7. **A short FAQ**, "Questions men ask": three or four questions a reader really has about that feature, each answered in two or three sentences, including what to do when two rules clash.
8. **Short sentences and everyday words**, because most readers read English as a second language, and the other eleven languages are translated from it.
9. Then "Say it at the chair".

For this series aim for 600 to 900 words in English, not the 300 to 450 of rule 5: the table and the FAQ need the room. These are barbering conventions, not facts to prove; any study or number that comes up is checked first (rule 1) or left out. The sample post `big-nose-small-nose` on the branch `preview/feature-series` (English and Arabic) shows the shape.

- **What haircut suits me (four-step check):** Forehead: big → fringe, no slick-back; small → keep it uncovered; wide but not long → curtains. Cheekbones: wide → tight sides and height on top; narrow → keep width on the sides, no high fade. Jaw: sharp → tight sides and volume on top; soft or round → short sides and a square top. Back of the head: flat → leave length there; round → keep it short. Balanced face: most cuts work.
- **Beard styles for a shaved head:** when hair is going everywhere, a buzz cut or a clean shave with a beard frames the face; a beard fade and a clean neckline keep it sharp; patchy growth stays at stubble.
- **Big forehead or high hairline:** big forehead → fringe, or a side part that falls across, never slicked back; short forehead → push it back or buzz it; wide forehead → curtains; high all the way across → keep the top short. Twists or coils → let them hang forward; a line-up is never pushed back.
- **Hair type:** straight → textured crop; wavy → curtains; curly → curly fringe with a taper; coily → afro taper with a clean line-up; thin → crew cut; very thick → quiff.
- **Face fullness:** chubby → tight sides, add height; slim → leave the sides longer; sharp cheekbones → short sides to show them; hollow cheeks → skip the high fade; double chin → do not cut the beard line too high.
- **Products for thin hair:** thinning at the front → matte clay; crown → hair fibres; widening part → texture powder at the roots; flat all over → sea-salt spray. Shiny gel clumps the hair and shows the scalp.
- **Receding hairline:** corners going back → textured crop pushed forward, or a messy front that falls forward; crown → crew cut with a tight fade; thin at the front → French crop; widening part → messy fringe, no part; one corner worse → side part combed over it; everywhere → buzz cut and a beard. At the chair: leave the front longer, keep the fade low so it does not run into thin temples, one guard all over if it is thin everywhere, and never let the barber push the hairline back to line it up. A cut hides thinning, it does not treat it; medical questions go to a doctor (rule 2).
- **Look taller, younger or sharper:** taller → quiff; already tall → textured crop; older → slick back; younger → messy fringe; sharper jaw → high fade with a square top; least effort → buzz cut.
- **Nose:** big → add volume on top; small → short and clean; long → do not slick back, bring some hair forward; wide → volume on top; crooked → no middle part; bump → let some hair fall at the front.
- **Washing habits and damage tests:** shampoo goes on the scalp, not scrubbed through the lengths; wrap in a towel and air-dry, never rub; a wide-tooth comb on wet hair, not a brush; very hot water dries hair until it snaps. Tests: a wet strand should stretch and spring back (snapping or staying stretched means damage); hair that soaks up water at once and dries much faster than it used to has a damaged outer layer.
- **Ears:** big or sticking out → let the sides cover the tops of the ears, a low taper rather than a skin fade, nothing too tight around them; small ears → a skin fade works.
- **Patchy beard:** keep it at stubble rather than growing it out; full cheeks → short beard sides; soft jaw → longer at the corners; small chin → a beard adds presence; big chin → shave it.
- **Glasses, eyebrows, eyes:** small eyes → hair off the face; big eyes → a fringe; thick eyebrows → hair off them so they stand out; thin eyebrows → hair sitting just above them; uneven eyebrows → sweep to one side; glasses → hair must not touch the frames.
- **Caps:** a cap that fits does not cause hair loss; only one tight enough to pull at the roots every day can (traction). The check: a red line or soreness after taking it off → go up a size. Hair found in the cap is normal daily shedding. Any study quoted is checked first (rule 1); a hairline that keeps moving is a question for a doctor (rule 2).
- **Head shape:** wide → tight sides, height on top; long → skip the height, fuller sides; flat on top → texture to round it; pointed → leave more hair around the point, do not buzz it; sticks out at the back → low taper, not a high fade; big head → tight sides; small head → some length on the sides.
- **Long face:** keep the top short, less height, fuller sides; a fringe shortens the face; no tall quiff.
- **Hairline shapes:** M shape → keep the front messy and let it fall forward; high all across → keep the top short; uneven → leave it textured, do not line it up; widow's peak → push it back and show it; straight → almost anything works.

The same research adds pairs to lines already in the queue:

- **The right beard for each face shape:** small chin → grow it; big chin → shave; soft jaw → longer at the corners; full cheeks → short sides.
- **How often should a man wash his hair:** by hair type: straight gets oily fastest and can be washed daily; wavy two or three times a week; curly about once a week; coily every one to two weeks; curly and coily hair gets conditioner through the lengths, not only the ends.
- **Thinning hair, cuts that make it look fuller:** by zone (as in the receding-hairline brief) and by hair type: curly and thinning → short sides, the curls build volume on top; thin straight hair → matte paste, styled messy; wavy with a widening part → a little longer and a side part; thick hair with receding temples → textured crop pushed forward; thin everywhere → short all over.
- **Choosing your neckline:** thick neck → tapered neckline; long neck → squared off, straight across; flat at the back → leave a little weight; ears that stick out → not too tight around them; a swirl at the crown → keep some length on it; bumps on the neck → no razor.
- **Curly hair without frizz:** curls look right wet because water holds them together; leave-in goes on soaking-wet hair, then gel scrunched in, water squeezed out with a T-shirt not a towel, and no touching until it is fully dry.

## Tuned posts

Posts whose search title the weekly search check has changed, with the date. A post is not tuned again within 90 days.

None yet.
