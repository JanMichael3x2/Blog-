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

## Already written (posts 1 to 11)

how-often-to-get-a-haircut, find-your-face-shape (the cover story), clipper-guard-numbers, low-mid-high-fade, taper-vs-fade, clay-wax-pomade-gel, why-a-good-haircut-matters, match-beard-to-haircut, know-your-hair-type, how-to-brief-your-barber, low-taper-fade (queue No. 11).

## Queue: write these next, in this order

Take the first line that has no post yet. The titles are working titles: give the post a sharper headline, and start `seoTitle` with the search phrase (rule 6).

A line with a date under "Added" came from search data: a style or a question that people type into Google and that the blog had no post for. These lines stand first and are written oldest first; the weekly search check puts its new lines under them (README, "Weekly search check", step 3). The lines without a date are the standing plan, one theme after another.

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
| 20 | face | The best haircuts for a round face | `haircut for round face men` | أفضل قصّات الشعر للوجه الدائري | |
| 21 | cut | The crew cut: who it suits and how to ask for it | `crew cut` | قصّة الكرو كت: لمن تناسب وكيف تطلبها | |
| 22 | styling | How to blow-dry your hair for volume | `how to blow dry men's hair for volume` | كيف تجفّف شعرك بالمجفّف ليبدو أكثف | |
| 23 | life | The right haircut for a job interview | `haircut for interview men` | القصّة المناسبة لمقابلة العمل | |
| 24 | beard | The right beard for each face shape | `beard styles for face shape` | اللحية المناسبة لكل شكل وجه | |
| 25 | care | How often should a man wash his hair? | `how often should men wash their hair` | كم مرة يغسل الرجل شعره في الأسبوع؟ | |
| 26 | chair | Barbershop terms every man should know | `barber terms` | مصطلحات الحلاقة التي يجب أن يعرفها كل رجل | |
| 27 | face | The best haircuts for a square face | `haircut for square face men` | أفضل قصّات الشعر للوجه المربّع | |
| 28 | cut | The side part: a classic that still works | `side part haircut men` | الفرق الجانبي: قصّة كلاسيكية لا تفقد أناقتها | |
| 29 | styling | A five-minute morning hair routine | `mens hair routine` | روتين صباحي للشعر في خمس دقائق | |
| 30 | life | The groom's guide: when to cut before the wedding | `groom haircut before wedding` | دليل العريس: متى تقصّ شعرك قبل الزفاف؟ | |
| 31 | beard | How to keep a sharp beard line between visits | `beard line up` | كيف تحافظ على تحديد لحيتك بين زيارة وأخرى | |
| 32 | care | Thinning hair: cuts that make it look fuller | `haircuts for thinning hair men` | الشعر الخفيف: قصّات تجعله يبدو أكثف | |
| 33 | chair | Square, rounded or tapered: choosing your neckline | `neckline haircut men` | مربّع أم دائري أم متدرّج: كيف تختار حدّ الرقبة؟ | |
| 34 | face | The best haircuts for an oval face | `haircut for oval face men` | أفضل قصّات الشعر للوجه البيضاوي | |
| 35 | cut | The textured crop: short, modern and easy to keep | `textured crop` | قصّة التكستشر كروب: قصيرة وعصرية وسهلة العناية | |
| 36 | styling | How to style curly hair without frizz | `how to style curly hair men` | كيف تصفّف الشعر المجعّد من دون هيشان | |
| 37 | life | First impressions: what your hair says before you speak | none found yet | الانطباع الأول: ماذا يقول شعرك قبل أن تتكلم؟ | |
| 38 | beard | Short beard, full beard or clean shave: how to choose | `beard or clean shave` | لحية خفيفة أم كاملة أم حلاقة ناعمة: كيف تختار؟ | |
| 39 | care | Looking after your scalp in a hot climate | `scalp care for men` | العناية بفروة الرأس في الأجواء الحارة | |
| 40 | chair | Before your appointment: how to prepare for a good cut | `before a haircut should i wash my hair` | قبل موعدك: كيف تستعدّ لقصّة ناجحة | |

When the queue is used up, add seven new lines to it, one per theme in the same order, on topics not yet covered, each with a search phrase from the week's search report when it has one, and carry on.

## Tuned posts

Posts whose search title the weekly search check has changed, with the date. A post is not tuned again within 90 days.

None yet.
