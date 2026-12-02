# DzTSP — دليل المرحلة الثانية (ج)

## Simulated Annealing وTabu Search: الهروب من الحد الأدنى المحلي

> هذا الملف شرح عربي مفصل للمرحلة **2C** من مشروع **DzTSP**.
> وهو تكملة لدليل المرحلة الأولى `README_AR.md`، ودليل المرحلة 2A
> `README_PHASE2A_AR.md`، ودليل المرحلة 2B `README_PHASE2B_AR.md`.
>
> المرحلة 2C تضيف خوارزميتين جديدتين فوق الأساس المشترك:
>
> 1. **Simulated Annealing** (SA).
> 2. **Tabu Search**.
>
> الخوارزميتان تعيدان نفس بنية النتائج `SearchResult`، وتلتزمان بنفس طريقة
> عدّ التقييمات وتسجيل تاريخ التقارب. Simulated Annealing يستخدم **جار تبديل
> عشوائي واحد** في كل خطوة، بينما Tabu Search يفحص **الجوار الكامل** ثم
> يختار أفضل حركة مسموحة.
>
> أصبح لدينا الآن **خمس خوارزميات** من الخوارزميات الست المطلوبة. تبقى
> **الخوارزمية الجينية** (Genetic Algorithm)، وواجهة Dash/Plotly، ورسوم
> التقارب، وجلسات المقارنة **غير منجزة**.
>
> **تحديث المرحلة 5:** تم تنفيذ الخوارزمية الجينية. راجع
> [`README_PHASE5_AR.md`](README_PHASE5_AR.md) للشرح المفصل.

---

## المحتويات

1. نظرة عامة
2. ما تم إنجازه في هذه المرحلة
3. لماذا خوارزميتان جديدتان؟
4. الحد الأدنى المحلي والفكرة العامة
5. Simulated Annealing — الفكرة
6. معادلة القبول والمثال العددي
7. التبريد والتحقق من المعاملات
8. تدفق Simulated Annealing وشرح الكود
9. مثال يدوي وعدد التقييمات في SA
10. Tabu Search — الفكرة
11. قائمة Tabu للمسارات (FIFO)
12. اختيار أفضل جار مسموح (بدون Aspiration)
13. تدفق Tabu Search وشرح الكود
14. مثال يدوي وعدد التقييمات في Tabu
15. مقارنة الخوارزميات
16. عدّ التقييمات وسجل التقارب
17. التقدم وcallbacks
18. بنية النتائج وهيكل المشروع
19. شرح الملفات الجديدة والتصدير
20. الاستخدام العملي من Python
21. الاختبارات الآلية ونتائج التشغيل
22. قرارات التصميم والملاحظات والخلاصة

---

## 1. نظرة عامة

مشروع **DzTSP** يدرس مشكلة **بائع متجول** (Traveling Salesman Problem — TSP)
على **20 مدينة جزائرية**:

- البداية والنهاية ثابتتان عند **الجزائر العاصمة** (`Algiers`).
- كل مدينة أخرى تُزار **مرة واحدة فقط**.
- الهدف تصغير مجموع المسافات الكلي للدورة المغلقة.

تطور المشروع على النحو التالي:

| المرحلة | المحتوى |
|---|---|
| Phase 1 | الأساس: تحميل البيانات، المسافات، المصفوفة، تمثيل المسار والتحقق والتقييم. |
| Phase 2A | البحث العشوائي (Random Search) وبنية النتائج المشتركة. |
| Phase 2B | البحث المحلي (First Improvement) وتسلق التلال (Best Improvement). |
| **Phase 2C** | **Simulated Annealing وTabu Search.** |

أصبح لدينا الآن:

1. البحث العشوائي.
2. البحث المحلي.
3. تسلق التلال.
4. Simulated Annealing.
5. Tabu Search.

وتبقى:

6. الخوارزمية الجينية (Genetic Algorithm).

الهدف التعليمي من هذه المرحلة هو إظهار **كيف يمكن الخروج من الحد الأدنى
المحلي** الذي تتوقف عنده الخوارزميات الجشعة:

- Simulated Annealing يقبل أحيانًا حلولًا أسوأ، لكن باحتمال يقل مع انخفاض درجة
  الحرارة.
- Tabu Search يقبل أفضل حركة متاحة حتى لو كانت أسوأ، لكنه يمنع مؤقتًا
  عكس الحركات الأخيرة عبر قائمة Tabu.

---

## 2. ما تم إنجازه في هذه المرحلة

- [x] تنفيذ `simulated_annealing()` في
  `dztsp/algorithms/simulated_annealing.py`.
- [x] تنفيذ `tabu_search()` في `dztsp/algorithms/tabu_search.py`.
- [x] دعم مسار ابتدائي صريح `initial_route` في الخوارزميتين.
- [x] التحقق من المسار الابتدائي باستخدام `validate_route()`.
- [x] تحويل المسار الابتدائي إلى `tuple` دون تعديل مسار المستدعي.
- [x] توليد مسار عشوائي عند عدم توفير مسار ابتدائي.
- [x] استخدام `random.Random(seed)` محلي دون تغيير الحالة العشوائية العامة.
- [x] تسجيل `seed` في `SearchResult.seed`.
- [x] عدّ كل تقييم موضوعي وتخزين لقطة `SearchProgress` له.
- [x] ضمان أن أفضل مسافة لا تزيد أبدًا.
- [x] ضمان أن `history` يحتوي لقطة واحدة لكل تقييم.
- [x] دعم `progress_interval` و`progress_callback` مع ضمان إرسال التقييم
  الأخير **مرة واحدة**.
- [x] تنفيذ قواعد القبول والتبريد والتحقق الكامل في SA.
- [x] تنفيذ الجوار الكامل، وقائمة Tabu من نوع FIFO للمسارات (`tabu_routes`)،
  وبدون قاعدة الطموح (aspiration) في Tabu Search.
- [x] تصدير الخوارزميتين من `dztsp.algorithms` و`dztsp`.
- [x] كتابة **60 اختبارًا** للتبريد المحاكى و**43 اختبارًا** للبحث المحرّم.
- [x] تحديث `README.md` بالشرح الإنجليزي وجدول المقارنة.
- [x] هذا الدليل العربي المفصل.

**لم يتم إنجاز** ما يلي، وهو خارج النطاق:

- الخوارزمية الجينية.
- أي واجهة Dash أو غيرها.
- رسوم Plotly أو رسم التقارب.
- التحديث الحي للرسم.
- جلسات المقارنة.
- قاعدة بيانات أو تكامل خارجي.

**لم يتم تعديل**:

- `dztsp/algorithms/results.py`
- `dztsp/algorithms/neighborhood.py`
- `data/algeria_20_cities_xy.csv`
- `requirements.txt`

---

## 3. لماذا خوارزميتان جديدتان؟

البحث المحلي وتسلق التلال خوارزميات **جشعة**:

- لا تقبل حركة أسوأ.
- تتوقف عند أول حد أدنى محلي.
- قد يكون الحل النهائي بعيدًا عن الحل الأمثل العالمي.

مثال بسيط:

```text
المسار الحالي: 100 km
جيرانه المباشرون: 105, 110, 120
هناك مسار آخر في منطقة بعيدة: 70 km
```

الخوارزمية الجشعة ترى أن كل الجيران أسوأ، فتتوقف عند 100، ولا تصل أبدًا إلى
70. الحلان الجديدان يحاولان حل هذه المشكلة بطريقتين مختلفتين:

| الخوارزمية | طريقة الخروج من الحد الأدنى المحلي |
|---|---|
| Simulated Annealing | قبول حركة أسوأ باحتمال يعتمد على درجة الحرارة. |
| Tabu Search | قبول أفضل حركة متاحة حتى لو كانت أسوأ، مع منع عكس الحركات الأخيرة. |

الفرق المهم:

- SA عشوائي في اختيار الجار وفي قرار القبول.
- Tabu Search حتمي في اختيار الحركة عندما يكون المسار الابتدائي صريحًا؛
  العشوائية فيه تقتصر على توليد المسار الابتدائي عند غيابه.

---

## 4. الحد الأدنى المحلي والفكرة العامة

### 4.1 الجوار

الجار هو مسار ناتج عن تغيير صغير في المسار الحالي. في هذا المشروع نستخدم
**جوار التبديل** (Swap Neighborhood): نختار موضعين مختلفين ونبدل المدينتين
الموجودتين فيهما.

```python
route = (1, 2, 3, 4)
# تبديل الموضعين 0 و1:
neighbor = (2, 1, 3, 4)
```

المسار الحقيقي يحتوي 19 مدينة، لذلك عدد الجيران:

$$
\binom{19}{2} = \frac{19 \times 18}{2} = 171
$$

### 4.2 لماذا لا يكفي الجوار الكامل؟

حتى لو فحصنا كل الـ171 جارًا، فقد لا نجد أي تحسن. هذا يعني أننا عند **حد
أدنى محلي** بالنسبة لجوار التبديل، وليس بالضرورة عند الحل الأمثل العالمي.

### 4.3 دور الذاكرة والعشوائية

- **SA** لا يحتفظ بذاكرة حركات؛ يعتمد على درجة حرارة تتغير مع الوقت.
- **Tabu** يحتفظ بذاكرة قصيرة الأمد للحركات الأخيرة، ويستخدمها لتجنب الدوران
  حول نفس الحلول.

---

## 5. Simulated Annealing — الفكرة

### 5.1 التشبيه الفيزيائي

اسم الخوارزمية مستعار من **تبريد المعادن**:

- عند درجة حرارة عالية، الذرات تتحرك بحرية وتستكشف ترتيبات كثيرة.
- مع انخفاض الحرارة، تهدأ الحركة وتستقر المادة في بنية منظمة.
- التبريد السريع جدًا قد يجمّد المادة في بنية غير مثالية.

في TSP:

- **الحرارة العالية** = قبول كثير من الحركات الأسوأ لاستكشاف مساحة واسعة.
- **الحرارة المنخفضة** = سلوك شبه جشع يحافظ على التحسينات.
- **التبريد التدريجي** = توازن بين الاستكشاف والاستغلال.

### 5.2 خطوة واحدة

في كل خطوة:

1. نختار موضعين مختلفين عشوائيًا.
2. نبدل المدينتين لنحصل على **جار واحد**.
3. نقيّم الجار باستخدام `route_distance()`.
4. نحسب مقدار التحسّن:

$$
\Delta = D(R_{\text{current}}) - D(R_{\text{candidate}})
$$

5. إذا كان `Delta >= 0` نقبل الجار.
6. إذا كان `Delta < 0` نقبله باحتمال `exp(Delta/T)`.
7. نحدّث أفضل مسار فقط عند تحسن صارم.
8. بعد `iterations_per_temperature` خطوة، نخفض الحرارة.

### 5.3 لماذا نقبل الأسوأ؟

لو قبلنا التحسينات فقط، لتحولت الخوارزمية إلى بحث محلي جشع. قبول الأسوأ
أحيانًا يسمح بالمرور عبر "وادٍ" (valley) مؤقت للوصول إلى منطقة أفضل.

لكن القبول ليس عشوائيًا بالكامل:

- الحركة الأسوأ قليلًا تُقبل باحتمال مرتفع.
- الحركة الأسوأ كثيرًا تُقبل باحتمال منخفض.
- مع انخفاض الحرارة، يصبح القبول أصعب.

### 5.4 الفرق عن الخوارزميات السابقة

| الخوارزمية | اختيار الجار | قبول الأسوأ |
|---|---|---|
| Random Search | مسار عشوائي كامل | لا ينطبق |
| Local Search | أول جار أفضل | لا |
| Hill Climbing | أفضل جار في الجوار الكامل | لا |
| **Simulated Annealing** | **جار تبديل عشوائي واحد** | **نعم، باحتمال** |
| **Tabu Search** | **أفضل حركة مسموحة** | **نعم، دائمًا** |

---

## 6. معادلة القبول والمثال العددي

### 6.1 معادلة الاحتمال

$$
P(\text{accept}) =
\begin{cases}
1, & \Delta \ge 0,\\
e^{\Delta/T}, & \Delta < 0.
\end{cases}
$$

حيث:

- `Delta`: مقدار التحسّن بالكيلومترات؛ موجب يعني أن الجار أفضل، وصفر يعني
  تساويًا، وسالب يعني أن الجار أسوأ.
- `T`: درجة الحرارة الحالية، وهي عدد موجب.
- `e`: أساس اللوغاريتم الطبيعي.

ملاحظات مهمة:

- عندما `Delta = 0` نقبل فورًا، بدون سحب عدد عشوائي.
- عندما `Delta > 0` نقبل فورًا.
- عندما `Delta < 0` نسحب `r` من `[0, 1)` ونقبل فقط إذا كان
  `r < exp(Delta/T)`.

### 6.2 المثال العددي المطلوب

إذا كان الجار أسوأ بـ 2 كيلومتر، ودرجة الحرارة `T = 1`:

$$
P = e^{-2/1} = e^{-2} \approx 0.1353
$$

أي أن احتمال القبول حوالي **13.53%**.

إذا كان `r = 0.05`، فإن `0.05 < 0.1353`، لذلك **يُقبل** الجار.
إذا كان `r = 0.50`، فإن `0.50 > 0.1353`، لذلك **يُرفض**.

### 6.3 تأثير درجة الحرارة

| `Delta` | `T` | `exp(Delta/T)` | التفسير |
|---:|---:|---:|---|
| -2 | 1 | 0.1353 | احتمال منخفض |
| -2 | 10 | 0.8187 | احتمال مرتفع |
| -5 | 1 | 0.0067 | احتمال ضعيف جدًا |
| -0.5 | 10 | 0.9512 | شبه مقبول دائمًا |

كلما ارتفعت `T`، اقترب الاحتمال من 1. وكلما انخفضت، اقترب من 0.

### 6.4 لماذا لا تصبح الخوارزمية بحثًا عشوائيًا؟

لأن:

- الجار قريب من الحل الحالي، وليس مسارًا عشوائيًا كاملًا.
- التحسينات تُقبل دائمًا.
- الحرارة تنخفض تدريجيًا، فيصبح القبول الأسوأ نادرًا.
- أفضل مسار يُحفظ دائمًا، حتى لو تاه المسار الحالي في منطقة سيئة.

---

## 7. التبريد والتحقق من المعاملات

### 7.1 التبريد الهندسي

$$
T_{k+1} = \alpha \, T_k
$$

حيث `0 < alpha < 1`.

مثال بالقيم الافتراضية:

```text
T0 = 100.0
alpha = 0.95

100.0
 95.0
 90.25
 85.7375
 ...
  0.1029
```

بعد المستوى `0.1029` يصبح المستوى التالي:

```text
0.1029 × 0.95 ≈ 0.0978
```

وهو أقل من `minimum_temperature = 0.1`، لذلك تتوقف الخوارزمية. المستوى
`0.1029` نفسه يُقيَّم كاملًا قبل التوقف.

### 7.2 عدد مستويات الحرارة

عدد المستويات التي تحقق `T > 0.1` هو **135 مستوى**. مع
`iterations_per_temperature = 20`:

$$
1 + 135 \times 20 = 2701
$$

تقييمًا للمسار الحقيقي ذي 19 مدينة.

هذا العدد **لا يعتمد على البيانات**، لأنه ناتج عن جدول الحرارة فقط. في بيانات
المشروع، يحتوي المسار على 19 مدينة غير الجزائر، لذلك يوجد دائمًا جار للتبديل.

### 7.3 القيم الافتراضية

| المعامل | الافتراضي | المعنى |
|---|---:|---|
| `initial_temperature` | `100.0` | درجة الحرارة الابتدائية `T0` |
| `cooling_rate` | `0.95` | معامل التبريد `alpha` |
| `minimum_temperature` | `0.1` | حد التوقف |
| `iterations_per_temperature` | `20` | عدد الجيران العشوائيين لكل مستوى |
| `stagnation_fraction` | `None` | نسبة الميزانية المسموح بها دون تحسّن (`None` أو `0` = معطّل) |
| `seed` | `None` | بذرة المولّد العشوائي المحلي |
| `progress_interval` | `1` | فاصل إرسال التقدم |

### 7.4 التحقق

ترفض الخوارزمية:

- `initial_temperature` غير الموجبة أو غير المنتهية (`0`, `-1`, `inf`,
  `nan`).
- `minimum_temperature` غير الموجبة أو غير المنتهية.
- `minimum_temperature >= initial_temperature`.
- `cooling_rate <= 0` أو `cooling_rate >= 1`.
- `iterations_per_temperature` ليس عددًا صحيحًا موجبًا.
- `progress_interval` ليس عددًا صحيحًا موجبًا.
- `stagnation_fraction` خارج المجال `[0, 1)` (مع قبول `None`).
- القيم المنطقية `True` / `False` في أي معامل رقمي.

### 7.5 حماية من الحلقات اللانهائية

قد يحدث في الحساب العشري أن:

- يتحول `next_temperature` إلى صفر بسبب underflow.
- أو يصبح مساويًا للحرارة الحالية بسبب التقريب، فلا يحدث تبريد فعلي.

لذلك يوجد شرط توقف إضافي:

```python
next_temperature = temperature * cooling_rate

if (
    not math.isfinite(next_temperature)
    or next_temperature <= 0.0
    or next_temperature >= temperature
):
    break
```

### 7.6 شرط التوقف عند عدم التحسّن

عدد التقييمات يحدّده جدول الحرارة وحده، لذلك قد يستمر البحث بعد أن يستقرّ
أفضل مسار على قيمة واحدة. لقطع هذا الوقت الضائع نستخدم **نسبة** لا رقمًا
ثابتًا، حتى تتكيّف مع أي تغيير في `initial_temperature` أو `minimum_temperature`
أو `cooling_rate` أو `iterations_per_temperature`.

1. نحسب الميزانية الكبرى من الإعدادات نفسها:

$$
\text{budget} = 1 + L \times \text{iterations\_per\_temperature}
$$

حيث `L` عدد مستويات الحرارة التي تحقق `T > minimum_temperature`.

2. نحوّل النسبة إلى عدد تقييمات:

$$
\text{patience} =
\max\left(1,\ \text{round}(\text{stagnation\_fraction} \times \text{budget})\right)
$$

3. نتوقف إذا مرّت `patience` تقييمات متتالية دون تحسّن صارم في `best_distance`.

بالقيم الافتراضية: `L = 135` و`budget = 2701`، وعند `stagnation_fraction = 0.2`
يصبح `patience = 540` تقييمًا. لو غيّرنا `cooling_rate` إلى `0.9` أصبح
`budget = 1321` و`patience = 264` تلقائيًا، دون تعديل أي رقم يدويًا.

التوقف لا يغيّر **أفضل حل** لأن `best_distance` محفوظ مسبقًا؛ هو يقطع فقط
الاستكشاف الذي لم يُنتج تحسّنًا. الواجهة ترسل `0.2` افتراضيًا، و`0` يعطّل الشرط
فيُعاد السلوك القديم بالكامل.

## 8. تدفق Simulated Annealing وشرح الكود

### 8.1 التوقيع

```python
def simulated_annealing(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    initial_temperature: float = 100.0,
    cooling_rate: float = 0.95,
    minimum_temperature: float = 0.1,
    iterations_per_temperature: int = 20,
    stagnation_fraction: float | None = None,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
```

كل المعاملات الاختيارية تأتي بعد `*`، أي أنها keyword-only باستثناء
`cities` و`distance_matrix`.

### 8.2 التحقق أولًا

```python
initial_temperature = _require_finite_positive(
    initial_temperature, "initial_temperature"
)
cooling_rate = _require_cooling_rate(cooling_rate)
minimum_temperature = _require_finite_positive(
    minimum_temperature, "minimum_temperature"
)
if minimum_temperature >= initial_temperature:
    raise ValueError(...)

iterations_per_temperature = _require_positive_integer(
    iterations_per_temperature, "iterations_per_temperature"
)
progress_interval = _require_positive_integer(
    progress_interval, "progress_interval"
)
```

نتحقق من المعاملات **قبل** توليد المسار أو بدء البحث، حتى لا ننفق وقتًا في
حساب مسافات ثم نكتشف خطأً في الإعدادات.

### 8.3 المسار الابتدائي والبذرة

```python
rng = random.Random(seed)

if initial_route is None:
    current_route = random_route(cities, rng)
else:
    current_route = tuple(initial_route)
    validate_route(current_route, cities)
```

- `rng` محلي، فلا نغيّر حالة `random` العامة.
- عند غياب المسار الصريح، نولّد مسارًا صحيحًا.
- عند وجوده، نحوّله إلى `tuple` ونتحقق منه.
- لا نعدّل قائمة المستدعي.

**مهم:** في SA، البذرة تؤثر على **اختيار الجيران العشوائيين** حتى لو كان
المسار الابتدائي صريحًا. لذلك:

```python
first = simulated_annealing(cities, matrix, initial_route=route, seed=1)
second = simulated_annealing(cities, matrix, initial_route=route, seed=2)
```

قد يعطيان نتائج مختلفة، لأن مسار البحث نفسه يعتمد على العشوائية.

### 8.4 التقييم الأول

```python
current_distance = route_distance(current_route, cities, distance_matrix)
best_route = current_route
best_distance = current_distance
evaluations += 1
```

- هذه **التقييم رقم 1**.
- أفضل مسار يبدأ من المسار الابتدائي.
- نضيف لقطة `SearchProgress` أولى.
- إذا كان `progress_interval` يقسم 1، يُستدعى callback مباشرة.

### 8.5 الحلقة الرئيسية

```python
temperature = initial_temperature

while temperature > minimum_temperature:
    for _ in range(iterations_per_temperature):
        neighbor = _random_swap_neighbor(current_route, rng)
        neighbor_distance = route_distance(
            neighbor, cities, distance_matrix
        )
        evaluations += 1

        delta = current_distance - neighbor_distance
        previous_best_distance = best_distance

        if delta >= 0.0 or rng.random() < math.exp(delta / temperature):
            current_route = neighbor
            current_distance = neighbor_distance
            if current_distance < best_distance:
                best_route = current_route
                best_distance = current_distance

        if best_distance < previous_best_distance:
            evaluations_without_improvement = 0
        else:
            evaluations_without_improvement += 1

        # تسجيل اللقطة وإرسال callback...

        if (
            stagnation_patience is not None
            and evaluations_without_improvement >= stagnation_patience
        ):
            stagnated = True
            break

    if stagnated:
        break
```

### 8.6 شرح قرار القبول

```python
delta = current_distance - neighbor_distance
```

- إذا كان الجار أفضل: `delta > 0`.
- إذا كان مساويًا: `delta == 0`.
- إذا كان أسوأ: `delta < 0`.

ثم:

```python
if delta >= 0.0 or rng.random() < math.exp(delta / temperature):
```

هذا التعبير يستخدم **التقييم القصير** (short-circuit):

- إذا كان `delta >= 0`، لا يُسحب عدد عشوائي أصلًا.
- إذا كان `delta < 0`، يُسحب `r` ويُقارن بـ`exp(delta/T)`.

هذا يطابق القاعدة المطلوبة تمامًا، ويجعل حالة `Delta = 0` حتمية.

### 8.7 تحديث الأفضل

```python
if current_distance < best_distance:
    best_route = current_route
    best_distance = current_distance
```

- المقارنة **صارمة**.
- إذا قُبل جار مساوٍ، لا نستبدل أفضل مسار.
- أفضل مسافة لا تزيد أبدًا.
- المسار الحالي قد يصبح أسوأ من أفضل مسار، وهذا مسموح ومقصود.

### 8.8 اللقطة والتقدم

بعد كل تقييم:

```python
progress = SearchProgress(
    evaluation=evaluations,
    current_route=current_route,
    current_distance=current_distance,
    best_route=best_route,
    best_distance=best_distance,
)
history.append(progress)

if progress_callback is not None and evaluations % progress_interval == 0:
    progress_callback(progress)
    last_reported_evaluation = evaluations
```

`current_route` هنا تعكس الحالة **بعد قرار القبول**:

- إذا قُبل الجار، فهي الجار الجديد.
- إذا رُفض، فهي المسار السابق.

### 8.9 التبريد والتوقف

```python
next_temperature = temperature * cooling_rate

if (
    not math.isfinite(next_temperature)
    or next_temperature <= 0.0
    or next_temperature >= temperature
):
    break

temperature = next_temperature
```

- التبريد يحدث **بعد** إكمال كل خطوات المستوى الحالي.
- إذا كان المستوى التالي أقل من أو يساوي الحد الأدنى، تتوقف الحلقة في
  التكرار التالي.
- شروط الحماية تمنع underflow والتقريب من إنشاء حلقة لا نهائية.

### 8.10 اختيار الجار العشوائي

```python
def _random_swap_neighbor(route, rng):
    first, second = rng.sample(range(len(route)), 2)
    neighbor = list(route)
    neighbor[first], neighbor[second] = neighbor[second], neighbor[first]
    return tuple(neighbor)
```

- `rng.sample(..., 2)` يختار موضعين **مختلفين** باحتمال متساوٍ.
- لا يمكن أن نبدل موضعًا مع نفسه.
- نعيد `tuple` جديدة.
- المسار الأصلي لا يتغير.
- لا نستخدم `swap_neighbors()` هنا، لأن SA يحتاج جارًا واحدًا فقط، وليس
  مسح الجوار كاملًا.

### 8.11 إرسال التقييم الأخير

```python
if (
    progress_callback is not None
    and last_reported_evaluation != evaluations
):
    progress_callback(history[-1])
```

- إذا كان التقييم الأخير من مضاعفات الفاصل، فقد أُرسل سابقًا، فلا نكرره.
- إذا لم يكن، نرسله مرة واحدة بعد انتهاء البحث.
- استثناءات callback تنتقل خارج الدالة ولا تُخفى.

---

## 9. مثال يدوي وعدد التقييمات في SA

### 9.1 جدول قرارات

لنفترض أن المسار الحالي مسافته 100 كم:

| الحالة | مسافة الجار | `Delta` | `T` | الاحتمال | القرار |
|---|---:|---:|---:|---:|---|
| تحسن | 95 | +5 | 10 | 1 | قبول |
| تساوٍ | 100 | 0 | 10 | 1 | قبول |
| سوء بسيط | 102 | -2 | 10 | 0.8187 | غالبًا قبول |
| سوء بسيط | 102 | -2 | 1 | 0.1353 | غالبًا رفض |
| سوء كبير | 110 | -10 | 1 | 0.000045 | نادر جدًا |

هذا الجدول يوضح أن درجة الحرارة لا تؤثر على التحسينات أو التساوي، بل على
الحركات الأسوأ فقط.

### 9.2 مثال تقييمات مضبوط

خذ 4 مدن، وجدول حرارة صغيرًا:

```python
initial_temperature=10.0
cooling_rate=0.5
minimum_temperature=2.0
iterations_per_temperature=2
```

مستويات الحرارة:

```text
10.0, 5.0, 2.5
```

بعد المستوى `2.5` يصبح التالي `1.25 < 2.0`، لذلك يتوقف البحث.

عدد التقييمات:

$$
1 + 2 \times 3 = 7
$$

- التقييم 1: المسار الابتدائي.
- التقييمات 2 و3: جاران عند `T = 10`.
- التقييمات 4 و5: جاران عند `T = 5`.
- التقييمات 6 و7: جاران عند `T = 2.5`.

هذا المثال مستخدم في الاختبارات للتأكد من أن التبريد الهندسي ينتج العدد
الصحيح من التقييمات.

### 9.3 ماذا يحدث في التاريخ؟

مثال ممكن:

```text
evaluation | current | best
-----------+---------+------
    1      |  100.0  | 100.0
    2      |   95.0  |  95.0
    3      |  101.0  |  95.0   ← قبلت حركة أسوأ
    4      |   93.0  |  93.0
```

- `current` يمكن أن يزيد.
- `best` لا يمكن أن يزيد.
- آخر لقطة تحمل أفضل مسار نهائي.
- آخر `current` قد يكون أسوأ من `best`.

هذا فرق مهم عن Local Search وHill Climbing.

### 9.4 أمر تشغيل سريع

```python
from dztsp import (
    build_distance_matrix,
    expand_route,
    load_cities,
    simulated_annealing,
)

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = simulated_annealing(
    cities,
    distance_matrix,
    seed=2026,
)

print(result.algorithm_name)       # Simulated Annealing
print(f"best: {result.best_distance:.3f} km")
print(f"evaluations: {result.evaluations}")  # 2701 بالقيم الافتراضية
print(" -> ".join(c.name for c in expand_route(result.best_route, cities)))
```

---

## 10. Tabu Search — الفكرة

### 10.1 المشكلة التي يحلها

تخيل أن Hill Climbing وصل إلى:

```text
A = 100
```

وجد جارًا أسوأ قليلًا:

```text
B = 105
```

ثم من `B` وجد أن العودة إلى `A` هي أفضل حركة:

```text
B → A = 100
```

فيعود فورًا إلى `A`، ثم يذهب إلى `B`، ثم يعود، وهكذا: **دورة لا تنتهي**.

Tabu Search يمنع هذا بذاكرة قصيرة:

> بعد أن تنتقل من `A` إلى `B`، اعتبر الحركة العكسية `B → A` **محرّمة**
> مؤقتًا.

### 10.2 لماذا يسمى Tabu؟

كلمة **Tabu** تعني "محظور" أو "ممنوع مؤقتًا". القائمة (`tabu_routes`) تحتوي
المسارات التي غادرتها الخوارزمية مؤخرًا، وأي جار موجود فيها يُتجاهل ولا يُختار
ما دام في القائمة.

### 10.3 خصائص Tabu Search في هذا المشروع

- يفحص **كل** الجيران (171 جارًا للمسار الحقيقي).
- يتجاهل أي جار موجود في `tabu_routes` (بدون قاعدة aspiration).
- يختار **أفضل جار مسموح**، حتى لو كانت مسافته أسوأ من المسار الحالي.
- يستخدم قائمة **FIFO** (First In, First Out) لانتهاء صلاحية المسارات المحرّمة.
- يتوقف بعد `max_iterations` حركة مقبولة، أو عندما تكون كل الجيران في `tabu_routes`.
- لا يستخدم عشوائية في البحث إذا كان المسار الابتدائي صريحًا.

### 10.4 الفرق عن SA

| الجانب | Simulated Annealing | Tabu Search |
|---|---|---|
| اختيار الجار | جار عشوائي واحد | كل الجيران |
| قرار القبول | احتمالي للأسوأ | أفضل حركة مسموحة دائمًا |
| الذاكرة | درجة الحرارة | قائمة Tabu |
| العشوائية | في كل خطوة | فقط عند توليد المسار الابتدائي |
| التوقف | حد الحرارة | عدد التكرارات أو نفاد الحركات المسموحة |

---

## 11. قائمة Tabu للمسارات (FIFO)

### 11.1 تمثيل العنصر المحرّم

بدل تخزين مفاتيح الحركات، تخزّن هذه النسخة **المسارات نفسها** (`tuple[int, ...]`)
في قائمة `tabu_routes`. مع 19 مدينة و`tabu_tenure = 7`، تخزين 7 مسارات قصير جدًا
في الذاكرة ولا يسبّب أي مشكلة عملية، كما يجعل الفحص مباشرًا وبسيطًا.

### 11.2 القائمة FIFO

نستخدم `collections.deque`:

```python
from collections import deque

tabu_routes: deque[tuple[int, ...]] = deque()
```

عند قبول حركة والانتقال إلى `chosen_route`:

```python
tabu_routes.append(current_route)

if len(tabu_routes) > tabu_tenure:
    tabu_routes.popleft()
```

- `append` يضيف المسار الذي غادرناه إلى النهاية.
- `popleft` يحذف أقدم مسار من البداية.
- هذا هو سلوك **FIFO**.
- طول القائمة لا يتجاوز `tabu_tenure`.

### 11.3 مثال tenure = 3

لنفترض أننا غادرنا بالترتيب المسارات التالية: `R1` ثم `R2` ثم `R3`:

```text
[R1, R2, R3]
```

العودة إلى `R1` أو `R2` أو `R3` **محرّمة** حاليًا. عند مغادرة `R4`:

```text
[R1, R2, R3, R4]
```

بما أن الطول أصبح `4 > 3`، نحذف الأقدم (`R1`):

```text
[R2, R3, R4]
```

الآن `R1` خرج من القائمة، وأصبح مسموحًا زيارته من جديد إذا ظهر كجار.

### 11.4 معنى "مدة الحظر"

مع `tabu_tenure = 3`:

- المسار الذي نغادره في التكرار `t` يبقى محرّمًا أثناء التكرارات `t+1` و`t+2`
  و`t+3`.
- بعد قبول ثلاث حركات جديدة، يخرج من القائمة.
- هذا يمنع الدوران السريع، لكنه لا يمنع المسار إلى الأبد.

### 11.5 التحقق من المعامل

`tabu_tenure` يجب أن يكون عددًا صحيحًا موجبًا (والافتراضي `7` ثابت لقابلية التكرار):

- `0` مرفوض.
- الأعداد السالبة مرفوضة.
- `2.5` مرفوض.
- `True` مرفوض.
- `None` مرفوض.

---

## 12. اختيار أفضل جار مسموح (بدون Aspiration)

### 12.1 الجار المسموح

لكل جار في `swap_neighbors(current_route)`:

```python
is_tabu = neighbor in tabu_routes
```

الجار **مسموح** فقط إذا لم يكن موجودًا في `tabu_routes` (`not is_tabu`).
أُزيلت قاعدة الطموح (aspiration) من هذه النسخة لتبسيط الخوارزمية ومطابقتها للدرس.

### 12.2 اختيار أفضل جار مسموح

```python
chosen_route = None
chosen_distance = math.inf

for neighbor in swap_neighbors(current_route):
    ...
    if not is_tabu and neighbor_distance < chosen_distance:
        chosen_route = neighbor
        chosen_distance = neighbor_distance
```

- نفحص **كل** الجيران.
- نتجاهل أي جار موجود في `tabu_routes`.
- نحتفظ بأفضل مسافة مسموحة.
- المقارنة `<` وليست `<=`، لذلك عند التساوي نحتفظ بأول جار في الترتيب.

### 12.3 قبول حركة أسوأ

بعد انتهاء الفحص:

```python
current_route = chosen_route
current_distance = chosen_distance
```

حتى لو كان `chosen_distance > current_distance`، نقبله. هذا هو الفرق
الجوهري عن Hill Climbing.

### 12.4 ماذا لو كل الجيران محرّمون؟

إذا لم يوجد جار مسموح:

```python
if chosen_route is None:
    break
```

تتوقف الخوارزمية. هذا يحدث نظريًا فقط إذا كانت `tabu_tenure` كبيرة جدًا
مقارنة بعدد الجيران (مثل 3 مدن مع `tabu_tenure >= 3`)؛ أما مع 19 مدينة (`171`
جارًا) و`tabu_tenure = 7` فلا يمكن أن يتحقق.

### 12.5 تحديث أفضل مسار

أثناء تقييم كل جار:

```python
if not is_tabu and neighbor_distance < best_distance:
    best_route = neighbor
    best_distance = neighbor_distance
```

- أفضل مسار يُحدَّث عند إيجاد جار مسموح أفضل من `best_distance`، حتى لو لم يُختر في النهاية (مثلًا إذا ظهر جار أفضل لاحقًا).
## 13. تدفق Tabu Search وشرح الكود

### 13.1 التوقيع

```python
def tabu_search(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    max_iterations: int = 100,
    tabu_tenure: int = 7,
    stagnation_fraction: float = 0.25,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
```

### 13.2 التحقق

```python
max_iterations = _require_positive_integer(
    max_iterations, "max_iterations"
)
tabu_tenure = _require_positive_integer(tabu_tenure, "tabu_tenure")
stagnation_fraction = _require_fraction(stagnation_fraction)
stagnation_patience = _stagnation_patience(
    stagnation_fraction, max_iterations
)
progress_interval = _require_positive_integer(
    progress_interval, "progress_interval"
)
```

- `max_iterations` موجب.
- `tabu_tenure` موجب.
- `stagnation_fraction` بين 0 و1، والقيمة 0 تعطّل شرط التوقف.
- `progress_interval` موجب.
- كلها ترفض `bool` والقيم غير الصحيحة.

### 13.3 المسار الابتدائي

```python
rng = random.Random(seed)

if initial_route is None:
    current_route = random_route(cities, rng)
else:
    current_route = tuple(initial_route)
    validate_route(current_route, cities)
```

عند وجود مسار صريح، لا تُستخدم `rng` في البحث إطلاقًا، لأن Tabu Search
حتمي. البذرة تُخزَّن فقط في النتيجة.

### 13.4 التقييم الأول

```python
current_distance = route_distance(current_route, cities, distance_matrix)
best_route = current_route
best_distance = current_distance
evaluations += 1
```

هذه التقييم رقم 1، وتُسجَّل لقطة أولى.

### 13.5 الحلقة الخارجية

```python
iterations_without_improvement = 0

for _ in range(max_iterations):
    chosen_route = None
    chosen_distance = math.inf
    improved = False

    for neighbor in swap_neighbors(current_route):
        neighbor_distance = route_distance(
            neighbor, cities, distance_matrix
        )
        evaluations += 1
        is_tabu = neighbor in tabu_routes

        if not is_tabu and neighbor_distance < chosen_distance:
            chosen_route = neighbor
            chosen_distance = neighbor_distance

        if not is_tabu and neighbor_distance < best_distance:
            best_route = neighbor
            best_distance = neighbor_distance
            improved = True

        # تسجيل اللقطة وإرسال callback...

    if chosen_route is None:
        break

    tabu_routes.append(current_route)
    if len(tabu_routes) > tabu_tenure:
        tabu_routes.popleft()

    current_route = chosen_route
    current_distance = chosen_distance

    if improved:
        iterations_without_improvement = 0
    else:
        iterations_without_improvement += 1
        if (
            stagnation_patience is not None
            and iterations_without_improvement >= stagnation_patience
        ):
            break
```

### 13.6 شرح الفحص الكامل

```python
for neighbor in swap_neighbors(current_route):
```

- يستخدم المساعد المشترك من المرحلة 2B.
- يولّد 171 جارًا للمسار الحقيقي.
- الترتيب ثابت: `(0,1), (0,2), ...`.
- لا يوجد `break` داخل الحلقة؛ كل الجيران تُقيَّم.

هذا يضمن أن اختيار "أفضل جار مسموح" حقيقي، وليس مجرد أول جار مناسب.

### 13.7 اختيار أول جار عند التساوي

```python
if not is_tabu and neighbor_distance < chosen_distance:
```

- `<` وليست `<=`.
- إذا تساوى جاران مسموحان، يبقى الأول.
- إذا كان الأول محرّمًا، يُختار الثاني المسموح.
- "الأول" يعني الأول في ترتيب `swap_neighbors`.

### 13.8 إدارة قائمة Tabu

```python
tabu_routes.append(current_route)

if len(tabu_routes) > tabu_tenure:
    tabu_routes.popleft()
```

- نضيف المسار الحالي الذي نغادره (`current_route`) **بعد** اختيار الجار وقبوله.
- لا نضيف كل جار تم تقييمه.
- بذلك يُحظر الرجوع الفوري إلى `current_route` في الفحص التالي.
- عند تجاوز المدة (`tabu_tenure`)، يخرج أقدم مسار.

### 13.9 الحالة الحالية مقابل الأفضل

أثناء الفحص:

- `current_route` يبقى المسار الذي بدأنا منه الفحص.
- `best_route` قد يتحسن بمجرد تقييم جار مسموح أفضل.
- بعد الفحص، ننقل `current_route` إلى الجار المختار.
- لذلك اللقطة الأولى من الفحص التالي تعرض المسار الحالي الجديد.

عند التوقف:

- قد يكون `current_distance` أسوأ من `best_distance`.
- هذا طبيعي، لأن Tabu يقبل جيرانًا أسوأ عند الحاجة.
- النتيجة النهائية تستخدم `best_route` و`best_distance`.

### 13.10 التوقف

يتوقف البحث في ثلاث حالات:

1. انتهاء `max_iterations` دون نفاد الجيران المسموحين.
2. عدم وجود أي جار مسموح في فحص كامل (`chosen_route is None`).
3. مرور ربع عدد التكرارات دون تحسين أفضل مسافة (`stagnation_fraction`).

الحالة الثانية قد تحدث نظريًا عندما تغطي `tabu_routes` كل جيران المسار
الحالي، وذلك فقط مع `tabu_tenure` كبيرة وعدد مدن صغير.

الحالة الثالثة:

$$
\text{patience} = \max\left(1, \text{round}(0.25 \times max\_iterations)\right)
$$

مع القيم الافتراضية `max_iterations = 100` يصبح السقف 25 تكرارًا. يُصفَّر
العدّاد عند كل تحسين لأفضل مسافة، ويزيد في التكرار الذي لم يحسّنها. والغرض
منه أن Tabu تقبل أحيانًا مسارًا أسوأ عن قصد، فقد يمر زمن طويل وأفضل مسافة
ثابتة.

---

## 14. مثال يدوي وعدد التقييمات في Tabu

### 14.1 مثال مضبوط بالأرقام

لنستخدم 4 مدن (6 جيران لكل مسار)، ومسارًا ابتدائيًا:

```python
initial = (1, 2, 3, 4)
```

ولنفترض أن دالة تقييم مضبوطة تعطي:

| المسار | المسافة |
|---|---:|
| `(1, 2, 3, 4)` = initial | 100 |
| `(2, 1, 3, 4)` = B | 90 |
| `(3, 1, 2, 4)` = C | 95 |
| `(3, 2, 1, 4)` = D | 80 |
| بقية المسارات | 500 |

مع:

```python
max_iterations=3
tabu_tenure=2
stagnation_fraction=0
```

عُطّل شرط التوقف في هذا المثال لمتابعة الميكانيكا في كل تكرار.

### 14.2 التكرار الأول

من المسار الابتدائي `initial`:

- B مسافته 90، وهو أفضل جار مسموح.
- يُقبل B.
- نضيف `initial` إلى القائمة: `tabu_routes = [(1, 2, 3, 4)]`.
- أفضل مسافة: 90.

### 14.3 التكرار الثاني

من B:

- العودة إلى `initial` مسافتها 100، وهو موجود في `tabu_routes` فيُتجاهل.
- C مسافته 95، وهو أفضل جار مسموح من جيران B.
- يُقبل C.
- نضيف B إلى القائمة: `tabu_routes = [(1, 2, 3, 4), (2, 1, 3, 4)]`.
- أفضل مسافة تبقى 90.

### 14.4 التكرار الثالث

من C:

- B مسافته 90، لكنه موجود في `tabu_routes` فيُتجاهل (لا توجد قاعدة طموح).
- D مسافته 80، وهو غير موجود في `tabu_routes`، لذا يُقبل D.
- أفضل مسافة تصبح 80.

النتيجة:

```text
best_route = (3, 2, 1, 4)
best_distance = 80
```

### 14.5 عدد التقييمات في المثال

كل فحص يقيّم 6 جيران:

$$
1 + 6 \times 3 = 19
$$

تقييمًا. وبتعطيل شرط التوقف فقط تُنفَّذ التكرارات الثلاثة كاملة.

### 14.6 مثال انتهاء المدة

مع `tabu_tenure = 1`:

1. من `initial` ننتقل إلى `B` → `tabu_routes = [initial]`.
2. في الفحص التالي من `B`، الرجوع إلى `initial` محرّم، فننتقل إلى `C`.
3. نضيف `B`، فيصبح الطول 2 أكبر من 1، ونحذف `initial` → `tabu_routes = [B]`.
4. في الفحص الثالث، لم يعد `initial` في `tabu_routes`، ويمكن زيارته من جديد.

هذا يوضح أن الحظر **مؤقت**، وليس منعًا دائمًا.

### 14.7 عدد التقييمات على البيانات الحقيقية

المسار الحقيقي له 171 جارًا. مع القيم الافتراضية السقف النظري:

$$
1 + 171 \times 100 = 17101
$$

تقييمًا. هذا أكبر بكثير من SA الافتراضي (2701)، لأن Tabu يفحص الجوار كاملًا
في كل تكرار.

عمليًّا يتوقف البحث قبل ذلك بشرط عدم التحسن. القياس على البيانات الحقيقية:

| البذرة | بلا شرط توقف | مع `stagnation_fraction = 0.25` | التوفير |
|---|---:|---:|---:|
| `42` | 17101 تقييمًا / 2409.42 كم | 10603 تقييمًا (62 تكرارًا) / 2409.42 كم | 38% |
| `2026` | 17101 تقييمًا / 2648.26 كم | 9577 تقييمًا (56 تكرارًا) / 2648.26 كم | 44% |

أفضل مسافة لم تتغير في الحالتين؛ التوقف يوفّر الوقت فقط.

## 15. مقارنة الخوارزميات

### 15.1 مقارنة مباشرة بين SA وTabu

| الجانب | Simulated Annealing | Tabu Search |
|---|---|---|
| استراتيجية الاختيار | جار تبديل عشوائي واحد | أفضل جار مسموح في الجوار الكامل |
| تقييم الجيران | جار واحد لكل خطوة | 171 جارًا لكل تكرار |
| قبول الأسوأ | باحتمال `exp(Delta/T)` | دائمًا إذا كان أفضل جار مسموح |
| الذاكرة | درجة حرارة تبرد تدريجيًا | قائمة FIFO للمسارات المغادرة الأخيرة |
| تجنب الدوران | احتمالي وغير مباشر | مباشر عبر منع العودة للمسارات الأخيرة |
| الطموح | لا يوجد | لا يوجد (النسخة الأساسية) |
| العشوائية | في اختيار الجار والقبول | فقط في توليد المسار الابتدائي |
| التوقف | `T` تصل إلى الحد الأدنى | ربع التكرارات بلا تحسين أو `max_iterations` أو لا حركة مسموحة |
| عدد التقييمات الافتراضي | 2701 | 17101 كحد أعلى، ونحو 9600–10600 عمليًّا |
| النتيجة النهائية | أفضل مسار تم تقييمه | أفضل مسار تم تقييمه |

### 15.2 مقارنة الخوارزميات الخمس

| الخوارزمية | تبدأ من | تستخدم الجوار | تقبل الأسوأ | ذاكرة | عدد التقييمات |
|---|---|---|---|---|---|
| Random Search | مسار عشوائي جديد كل مرة | لا | لا ينطبق | لا | `max_iterations` |
| Local Search | مسار واحد | أول جار أفضل | لا | لا | متغير |
| Hill Climbing | مسار واحد | كل الجيران | لا | لا | متغير |
| Simulated Annealing | مسار واحد | جار عشوائي | نعم باحتمال | درجة حرارة | 2701 افتراضيًا |
| Tabu Search | مسار واحد | كل الجيران | نعم | قائمة Tabu | حتى 17101 |

### 15.3 ماذا نتعلم من المقارنة؟

- **الجودة ليست مضمونة** لأي خوارزمية استكشافية.
- SA قد يجد حلولًا جيدة بعدد تقييمات أقل بكثير من Tabu.
- Tabu أكثر انتظامًا وحتمية، لكنه يدفع ثمنًا كبيرًا في عدد التقييمات.
- Local Search وHill Climbing أسرع، لكنهما أكثر عرضة للتوقف المبكر.
- المقارنة العادلة تحتاج **نفس المسار الابتدائي** ونفس دالة التقييم.

---

## 16. عدّ التقييمات وسجل التقارب

### 16.1 ما هو التقييم الموضوعي؟

التقييم الموضوعي هو كل استدعاء لـ`route_distance()` لحساب مسافة مسار مرشح،
ويشمل العودة إلى الجزائر.

أمثلة:

- تقييم المسار الابتدائي: تقييم واحد.
- تقييم جار في SA: تقييم واحد.
- تقييم كل جار في Tabu: تقييم واحد لكل جار.
- إعادة تقييم مسار سُجّل سابقًا: تقييم جديد أيضًا.

### 16.2 القواعد

لكل خوارزمية:

1. المسار الابتدائي هو التقييم رقم 1.
2. كل جار أو مرشح يُقيَّم يضيف تقييمًا واحدًا.
3. `SearchResult.evaluations` يساوي مجموع التقييمات.
4. `history` يحتوي لقطة واحدة لكل تقييم.
5. لا نستخدم عدد الحركات المقبولة كعدد تقييمات.
6. أرقام التقييمات متتالية من 1.

### 16.3 `current` و`best`

- `current_route` / `current_distance`: الحل الذي قبلته الخوارزمية حاليًا.
- `best_route` / `best_distance`: أفضل حل تم تقييمه حتى الآن.

في **Simulated Annealing**:

- عند قبول جار، يتحدث `current` فورًا.
- إذا كان الجار أسوأ، قد يزيد `current_distance`.
- `best` يتحدث فقط عند تحسن صارم.
- في نهاية البحث، قد يكون `current` أسوأ من `best`.

في **Tabu Search**:

- أثناء الفحص، يبقى `current` مسار بداية الفحص.
- `best` قد يتحسن عند تقييم جار أفضل.
- بعد الفحص، ينتقل `current` إلى الحركة المختارة.
- في نهاية البحث، قد يكون `current` أسوأ من `best`.

هذا يختلف عن Local Search وHill Climbing، حيث يتطابق `current` و`best` عند
التوقف.

### 16.4 أفضل مسافة لا تزيد

لكل لقطة متتالية:

$$
best\_distance_{i+1} \le best\_distance_i
$$

أما `current_distance` فقد تزيد أو تنقص أو تبقى ثابتة.

### 16.5 آخر لقطة

آخر لقطة في `history`:

- `evaluation` يساوي `result.evaluations`.
- `best_route` يساوي `result.best_route`.
- `best_distance` تساوي `result.best_distance`.
- `current_*` قد يختلف عن `best_*`.

هذا السلوك مقصود، ومغطى باختبارات.

### 16.6 معادلات العدد

**SA بالقيم الافتراضية:**

$$
1 + 135 \times 20 = 2701
$$

**SA مع جدول مخصص:**

$$
1 + (\text{number of levels}) \times
\text{iterations\_per\_temperature}
$$

**Tabu بالقيم الافتراضية:**

$$
1 + 171 \times 100 = 17101
$$

**Tabu مع توقف مبكر:**

$$
1 + \sum_{\text{each scan}} (\text{neighbors in that scan})
$$

### 16.7 الرسم المستقبلي

```python
evaluations = [snapshot.evaluation for snapshot in result.history]
best_distances = [snapshot.best_distance for snapshot in result.history]
```

- المحور الأفقي: عدد التقييمات.
- المحور العمودي: أفضل مسافة حتى الآن.
- يمكن إضافة `current_distance` كخط ثانٍ لإظهار تذبذب SA وTabu.

---

## 17. التقدم وcallbacks

### 17.1 المعاملات

كل خوارزمية تقبل:

```python
progress_interval=1,
progress_callback=None,
```

- `progress_interval`: كل كم تقييم يُستدعى callback.
- `progress_callback`: دالة اختيارية تستقبل `SearchProgress`.

### 17.2 التحقق

`progress_interval` يجب أن يكون عددًا صحيحًا موجبًا. القيم المرفوضة تشمل:

- `0`
- الأعداد السالبة
- `2.5`
- النصوص
- `None`
- `True`

### 17.3 التجميع والتقييم الأخير

أثناء البحث، يُستدعى callback عند كل مضاعف للفاصل. بعد الانتهاء:

```python
if (
    progress_callback is not None
    and last_reported_evaluation != evaluations
):
    progress_callback(history[-1])
```

أمثلة لبحث فيه 7 تقييمات:

| الفاصل | التقييمات المرسلة |
|---:|---|
| 1 | 1, 2, 3, 4, 5, 6, 7 |
| 2 | 2, 4, 6, 7 |
| 10 | 7 |

التقييم الأخير يُرسل **مرة واحدة**، ولا يُكرر إذا كان من مضاعفات الفاصل.

### 17.4 استثناءات callback

إذا رفعت دالة callback استثناءً، فإنه ينتقل خارج الخوارزمية ويوقف البحث.
لا نخفي الأخطاء ولا نبتلعها.

### 17.5 الاستقلال عن الواجهة

- لا يوجد أي استيراد لـDash أو Plotly أو Streamlit.
- callback دالة Python عادية.
- يمكن تشغيل الخوارزمية من سكربت أو اختبار أو دفتر Jupyter.
- الواجهة المستقبلية ستستقبل التحديثات وتقرر كيفية عرضها.

---

## 18. بنية النتائج وهيكل المشروع

### 18.1 `SearchProgress`

لم نُنشئ بنية جديدة. أعدنا استخدام:

| الحقل | المعنى |
|---|---|
| `evaluation` | رقم التقييم، يبدأ من 1. |
| `current_route` | المسار المقبول حاليًا. |
| `current_distance` | مسافته. |
| `best_route` | أفضل مسار تم تقييمه حتى الآن. |
| `best_distance` | أفضل مسافة حتى الآن. |

### 18.2 `SearchResult`

| الحقل | المعنى |
|---|---|
| `algorithm_name` | اسم الخوارزمية. |
| `best_route` | أفضل مسار نهائي. |
| `best_distance` | أفضل مسافة نهائية. |
| `evaluations` | عدد التقييمات. |
| `history` | كل لقطات التقدم. |
| `elapsed_seconds` | زمن التنفيذ. |
| `seed` | البذرة المستخدمة. |

### 18.3 أسماء الخوارزميات

```text
"Simulated Annealing"
"Tabu Search"
```

### 18.4 لماذا لم نعدّل `results.py`؟

لأن الحقول الحالية كافية:

- `current` و`best` موجودان.
- `history` موجود.
- `evaluations` موجود.
- `seed` و`elapsed_seconds` موجودان.

لا حاجة إلى تغيير البنية أو إضافة تجريدات جديدة.

### 18.5 هيكل المشروع

```text
DzTSP/
├── data/
│   └── algeria_20_cities_xy.csv
├── dztsp/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── distance.py
│   ├── route.py
│   └── algorithms/
│       ├── __init__.py
│       ├── hill_climbing.py
│       ├── local_search.py
│       ├── neighborhood.py
│       ├── random_search.py
│       ├── results.py
│       ├── simulated_annealing.py
│       └── tabu_search.py
├── scripts/
│   └── verify_foundation.py
├── tests/
│   ├── conftest.py
│   ├── test_data_loader.py
│   ├── test_distance.py
│   ├── test_hill_climbing.py
│   ├── test_local_search.py
│   ├── test_neighborhood.py
│   ├── test_random_search.py
│   ├── test_route.py
│   ├── test_simulated_annealing.py
│   └── test_tabu_search.py
├── pytest.ini
├── requirements.txt
├── README.md
├── README_AR.md
├── README_PHASE2A_AR.md
├── README_PHASE2B_AR.md
├── README_PHASE2C_AR.md
└── .gitignore
```

### 18.6 الملفات الجديدة

| الملف | الدور |
|---|---|
| `dztsp/algorithms/simulated_annealing.py` | Simulated Annealing. |
| `dztsp/algorithms/tabu_search.py` | Tabu Search. |
| `tests/test_simulated_annealing.py` | 60 اختبارًا للتبريد المحاكى. |
| `tests/test_tabu_search.py` | 43 اختبارًا للبحث المحرّم. |
| `README_PHASE2C_AR.md` | هذا الدليل. |

### 18.7 الملفات المعدّلة

| الملف | التعديل |
|---|---|
| `dztsp/algorithms/__init__.py` | تصدير الخوارزميتين. |
| `dztsp/__init__.py` | إضافة الأسماء إلى الواجهة العامة. |
| `README.md` | شرح المرحلة 2C وتحديث الشجرة والنطاق. |

### 18.8 الملفات غير المعدّلة

- `dztsp/algorithms/results.py`
- `dztsp/algorithms/neighborhood.py`
- `dztsp/algorithms/random_search.py`
- `dztsp/algorithms/local_search.py`
- `dztsp/algorithms/hill_climbing.py`
- `dztsp/data_loader.py`
- `dztsp/distance.py`
- `dztsp/route.py`
- `data/algeria_20_cities_xy.csv`
- `requirements.txt`
- `pytest.ini`
- `scripts/verify_foundation.py`

---

## 19. شرح الملفات الجديدة والتصدير

### 19.1 `simulated_annealing.py`

#### المسؤولية

تنفيذ SA بجار تبديل عشوائي، وقبول احتمالي، وتبريد هندسي.

#### الأجزاء

1. التحقق من المعاملات.
2. اختيار المسار الابتدائي.
3. التقييم الأول وتسجيله.
4. حلقة الحرارة:
   - اختيار جار عشوائي.
   - تقييمه.
   - قرار القبول.
   - تحديث أفضل مسار.
   - تسجيل اللقطة.
   - إرسال callback عند الحاجة.
5. التبريد مع حماية من underflow.
6. إرسال التقييم الأخير إن لم يُرسل.
7. إرجاع `SearchResult`.

#### الدوال المساعدة

- `_random_swap_neighbor(route, rng)`: جار تبديل واحد عشوائي.
- `_require_finite_positive(value, name)`: عدد منتهٍ موجب.
- `_require_cooling_rate(value)`: `0 < value < 1`.
- `_require_positive_integer(value, name)`: عدد صحيح موجب.

### 19.2 `tabu_search.py`

#### المسؤولية

تنفيذ Tabu Search بجوار كامل، وذاكرة FIFO للمسارات (`tabu_routes`)، وبدون طموح.

#### الأجزاء

1. التحقق من المعاملات.
2. اختيار المسار الابتدائي.
3. التقييم الأول.
4. حلقة `max_iterations`:
   - مسح كل الجيران.
   - فحص وجود الجار في `tabu_routes`.
   - اختيار أفضل جار مسموح.
   - تحديث أفضل مسار.
   - تسجيل اللقطات.
5. إدارة قائمة Tabu (إضافة `current_route` وحذف الأقدم عند تجاوز `tabu_tenure`).
6. التوقف عند نفاد الجيران المسموحين.
7. إرسال التقييم الأخير.
8. إرجاع `SearchResult`.

#### الدوال المساعدة

- `_require_positive_integer(value, name)`: عدد صحيح موجب.

### 19.3 التصدير

في `dztsp/algorithms/__init__.py`:

```python
from .hill_climbing import hill_climbing
from .local_search import local_search
from .neighborhood import swap_neighbors
from .random_search import random_search
from .results import SearchProgress, SearchResult
from .simulated_annealing import simulated_annealing
from .tabu_search import tabu_search
```

وفي `__all__` أُضيف:

```python
"simulated_annealing",
"tabu_search",
```

وفي `dztsp/__init__.py` أُضيفت الأسماء نفسها إلى الاستيراد و`__all__`.

## 20. الاستخدام العملي من Python

### 20.1 تشغيل Simulated Annealing

```python
from dztsp import (
    build_distance_matrix,
    expand_route,
    load_cities,
    simulated_annealing,
)

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = simulated_annealing(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)       # Simulated Annealing
print(f"best distance: {result.best_distance:.3f} km")
print(f"evaluations: {result.evaluations}")

full_tour = expand_route(result.best_route, cities)
print(" -> ".join(city.name for city in full_tour))
```

### 20.2 تبريد مخصص

```python
result = simulated_annealing(
    cities,
    distance_matrix,
    initial_route=route,
    seed=2026,
    initial_temperature=50.0,
    cooling_rate=0.90,
    minimum_temperature=0.05,
    iterations_per_temperature=25,
    progress_interval=100,
    progress_callback=lambda progress: print(progress.best_distance),
)
```

هذا يغيّر عدد المستويات وعدد التقييمات. احسب العدد المتوقع قبل المقارنة مع
الخوارزميات الأخرى.

### 20.3 تشغيل Tabu Search

```python
from dztsp import build_distance_matrix, load_cities, tabu_search

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = tabu_search(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)       # Tabu Search
print(f"best distance: {result.best_distance:.3f} km")
print(f"evaluations: {result.evaluations}")
```

### 20.4 مقارنة عادلة بنفس المسار

```python
import random

from dztsp import (
    build_distance_matrix,
    hill_climbing,
    load_cities,
    local_search,
    random_route,
    simulated_annealing,
    tabu_search,
)

cities = load_cities()
distance_matrix = build_distance_matrix(cities)
route = random_route(cities, random.Random(2026))

local_result = local_search(
    cities, distance_matrix, initial_route=route
)
hill_result = hill_climbing(
    cities, distance_matrix, initial_route=route
)
sa_result = simulated_annealing(
    cities, distance_matrix, initial_route=route, seed=2026
)
tabu_result = tabu_search(
    cities, distance_matrix, initial_route=route, seed=2026
)

for label, result in [
    ("Local", local_result),
    ("Hill", hill_result),
    ("SA", sa_result),
    ("Tabu", tabu_result),
]:
    print(
        label,
        result.evaluations,
        f"{result.best_distance:.3f} km",
    )
```

### 20.5 متابعة التقدم

```python
def show_progress(progress):
    print(
        progress.evaluation,
        f"current={progress.current_distance:.3f}",
        f"best={progress.best_distance:.3f}",
    )

result = simulated_annealing(
    cities,
    distance_matrix,
    seed=42,
    progress_interval=100,
    progress_callback=show_progress,
)
```

### 20.6 قراءة تاريخ التقارب

```python
evaluations = [snapshot.evaluation for snapshot in result.history]
best_distances = [snapshot.best_distance for snapshot in result.history]
current_distances = [snapshot.current_distance for snapshot in result.history]

assert all(
    earlier >= later
    for earlier, later in zip(best_distances, best_distances[1:])
)
```

- `best_distances` غير متزايدة.
- `current_distances` قد تتذبذب.
- هذه القوائم جاهزة لرسم Plotly لاحقًا.

### 20.7 إعادة الإنتاج

```python
first = simulated_annealing(cities, distance_matrix, seed=2026)
second = simulated_annealing(cities, distance_matrix, seed=2026)

assert first.best_route == second.best_route
assert first.best_distance == second.best_distance
assert first.history == second.history
```

نفس الشيء ينطبق على `tabu_search`، مع ملاحظة أن Tabu حتمي أصلًا عند وجود
مسار ابتدائي صريح.

---

## 21. الاختبارات الآلية ونتائج التشغيل

### 21.1 البنية

- `tests/conftest.py` يوفر `cities` و`distance_matrix` للبيانات الحقيقية.
- كل ملف اختبار يعرّف بيانات صغيرة مناسبة.
- بعض الاختبارات تستخدم **مقيّمًا مضبوطًا** بدل المسافات الحقيقية، لفرض
  مسافات محددة واختبار القرارات بدقة.

### 21.2 توزيع الاختبارات

| الملف | العدد |
|---|---:|
| `tests/test_data_loader.py` | 16 |
| `tests/test_distance.py` | 12 |
| `tests/test_route.py` | 17 |
| `tests/test_random_search.py` | 27 |
| `tests/test_neighborhood.py` | 14 |
| `tests/test_local_search.py` | 29 |
| `tests/test_hill_climbing.py` | 31 |
| `tests/test_simulated_annealing.py` | **60** |
| `tests/test_tabu_search.py` | **43** |
| **المجموع** | **249** |

### 21.3 اختبارات SA

تتحقق من:

- تقييم المسار الابتدائي.
- قبول الجار الأفضل.
- قبول `Delta = 0` دائمًا.
- رفض الجار الأسوأ عند underflow.
- قبول الجار الأسوأ عند حرارة عالية جدًا.
- تطابق قرار القبول مع `exp(Delta/T)`.
- التبريد الهندسي وعدد التقييمات.
- تغيير جار واحد فقط في كل خطوة.
- تطابق آخر لقطة مع النتيجة.
- عدم زيادة أفضل مسافة.
- صحة المسار النهائي وتضمين العودة.
- رفض المعاملات غير الصالحة.
- رفض `minimum_temperature >= initial_temperature`.
- عمل callbacks ووصول التقييم الأخير مرة واحدة.
- انتقال استثناءات callback.
- إعادة الإنتاج بنفس البذرة.
- عدم تعديل المسار الابتدائي.
- عدم تغيير الحالة العشوائية العامة.
- اختبار شامل على البيانات الحقيقية.

### 21.4 اختبارات Tabu

تتحقق من:

- التقييم الأول.
- مسح الجوار كاملًا.
- اختيار أفضل جار مسموح وليس الأول.
- قبول حركة أسوأ عند الحاجة.
- اختيار أول جار عند التساوي.
- حظر الحركة العكسية داخل المدة.
- انتهاء صلاحية المسار بعد المدة (FIFO).
- حظر المسار الموجود في `tabu_routes` حتى لو كانت مسافته أفضل من `best_distance` (بدون aspiration).
- التوقف عندما كل الجيران محرّمون.
- عدد التقييمات الافتراضي `1 + 171 * 100`.
- رفض المعاملات غير الصالحة.
- عمل callbacks والتقييم الأخير مرة واحدة.
- انتقال استثناءات callback.
- إعادة الإنتاج.
- استقلال البحث عن البذرة عند المسار الصريح.
- عدم تعديل المسار الابتدائي.
- عدم تغيير الحالة العشوائية العامة.
- اختبار شامل على البيانات الحقيقية.

### 21.5 نتائج الاختبارات

```text
249 passed in 2.33s
```

### 21.6 التحقق من الأساس

```bash
.venv/bin/python scripts/verify_foundation.py
```

النتيجة:

```text
All foundation checks passed.
```

### 21.7 العرض على البيانات الحقيقية

المسار الابتدائي المشترك:

```text
(6, 3, 1, 2, 14, 5, 12, 8, 18, 7, 9, 13, 10, 16, 15, 19, 17, 11, 4)
```

المسافة الابتدائية:

```text
8111.927906 km
```

النتائج:

| الخوارزمية | التقييمات | أفضل مسافة | الزمن المقاس |
|---|---:|---:|---:|
| Local Search | 1304 | 3273.791610 km | 0.075238 s |
| Hill Climbing | 2737 | 3189.567239 km | 0.144195 s |
| **Simulated Annealing** | **2701** | **2487.667507 km** | **0.170736 s** |
| **Tabu Search** | **17101** | **2648.258694 km** | **0.951971 s** |

معاملات SA:

```text
initial_temperature=100.0
cooling_rate=0.95
minimum_temperature=0.1
iterations_per_temperature=20
seed=2026
```

معاملات Tabu:

```text
max_iterations=100
tabu_tenure=7
seed=2026
```

أفضل جولة لـSA:

```text
Algiers -> Tizi Ouzou -> Béjaïa -> Jijel -> Sétif -> Batna -> Constantine
-> Skikda -> Annaba -> El Oued -> Biskra -> Bordj Bou Arréridj -> Blida
-> Médéa -> Chlef -> Mascara -> Sidi Bel Abbès -> Tlemcen -> Oran
-> Mostaganem -> Algiers
```

أفضل جولة لـTabu:

```text
Algiers -> Jijel -> Skikda -> Annaba -> Constantine -> Batna -> Biskra
-> El Oued -> Mascara -> Sidi Bel Abbès -> Tlemcen -> Oran -> Mostaganem
-> Chlef -> Médéa -> Blida -> Bordj Bou Arréridj -> Sétif -> Béjaïa
-> Tizi Ouzou -> Algiers
```

الزمن يعتمد على الجهاز، لكن **المسافات والتقييمات** قابلة لإعادة الإنتاج
عند تثبيت البذرة والمسار الابتدائي.

---

## 22. قرارات التصميم والملاحظات والخلاصة

### 22.1 قرارات التصميم

#### لماذا جار عشوائي واحد في SA؟

لأن SA في هذه المرحلة يقيّم **جارًا واحدًا لكل خطوة**. توليد الجوار الكامل
ثم اختيار واحد منه سيكون مكلفًا بلا داعٍ. لذلك نستخدم
`_random_swap_neighbor()` الذي يختار موضعين ويبدلهما مباشرة.

#### لماذا لا تستخدم SA الدالة `swap_neighbors()`؟

لأن `swap_neighbors()` تولّد **كل** الجيران. SA لا يحتاج إلا جارًا واحدًا.
أما Tabu فيحتاج الجوار الكامل، لذلك يستخدم `swap_neighbors()` مباشرة.

#### لماذا تخزّن قائمة Tabu المسارات مباشرة بدل مفاتيح الحركة؟

لأن النسخة الأساسية من الخوارزمية تهدف إلى البساطة والوضوح ومطابقة الدرس؛
ومع 19 مدينة و`tabu_tenure = 7`، تخزين 7 مسارات قصير جدًا في الذاكرة ولا
يسبّب أي عبء عملي.

#### لماذا `deque`؟

لأننا نحتاج إضافة من النهاية وحذفًا من البداية بكفاءة، وهذا بالضبط سلوك
FIFO المطلوب.

#### لماذا نحدّث `best_route` أثناء الفحص؟

لأن `best` تعني "أفضل مسار تم **تقييمه**"، وليس "أفضل مسار تم **قبوله**".
هذا يضمن عدم فقدان أي تحسين حقيقي، حتى لو اختيرت حركة أخرى.

#### لماذا لم نعدّل `results.py`؟

لأن `SearchProgress` و`SearchResult` يحتويان كل ما نحتاجه. لا داعي لإضافة
حقول أو أنواع جديدة.

#### لماذا لم نغيّر `neighborhood.py`؟

لأن Tabu يستخدم `swap_neighbors()` كما هي، وSA تحتاج جارًا واحدًا فقط.
لم نجد حاجة لتعديل المساعد المشترك.

### 22.2 ملاحظات وحدود

- لا تضمن أي خوارزمية استكشافية الحل الأمثل العالمي.
- SA عشوائي: النتيجة تعتمد على البذرة والمعاملات.
- Tabu حتمي عند وجود مسار صريح، لكنه مكلف في عدد التقييمات.
- عدد التقييمات ليس مقياسًا للزمن؛ كل تقييم يمر عبر `route_distance()`.
- الجوار المستخدم هو **Swap فقط**؛ لا يوجد 2-opt أو insertion في هذه المرحلة.
- المقارنة بين الخوارزميات يجب أن تستخدم نفس المسار الابتدائي ونفس البيانات.
- الخوارزمية الجينية وواجهة Dash/Plotly لم تُنجز بعد.
- لا يوجد تكامل مع قاعدة بيانات أو API.
- لا يوجد commit أو push؛ المشروع ليس مستودع Git حاليًا.

### 22.3 العلاقة بالمراحل السابقة والخطوة القادمة

| المرحلة | ما تضيفه |
|---|---|
| Phase 1 | الأساس المشترك. |
| Phase 2A | Random Search + بنية النتائج. |
| Phase 2B | Local Search + Hill Climbing + جوار التبديل. |
| **Phase 2C** | **Simulated Annealing + Tabu Search.** |
| Phase 2D (مقترحة) | Genetic Algorithm. |
| Phase 3 (مقترحة) | Dash/Plotly، رسوم التقارب، جلسات المقارنة. |

المرحلة 2C تبني على:

- `route_distance()` من المرحلة الأولى.
- `SearchProgress` و`SearchResult` من المرحلة 2A.
- `swap_neighbors()` من المرحلة 2B.

ولا تعيد كتابة أي منطق أساسي.

### 22.4 مصطلحات مفيدة

| المصطلح | المعنى |
|---|---|
| TSP | مشكلة بائع المتجول. |
| Route | ترتيب زيارة المدن غير الجزائر. |
| Tour | الدورة الكاملة بما فيها الجزائر في البداية والنهاية. |
| Neighbor | مسار قريب ناتج عن تبديل صغير. |
| Local Minimum | حل لا يوجد جار أفضل منه. |
| Temperature | مقياس استعداد SA لقبول حركة أسوأ. |
| Cooling Rate | معامل ضرب الحرارة في كل مستوى. |
| Acceptance Probability | احتمال قبول حركة أسوأ. |
| Tabu Tenure | عدد الحركات التي يبقى فيها المسار محرّمًا (افتراضيًا 7). |
| Tabu List | قائمة FIFO (`tabu_routes`) للمسارات المغادرة الأخيرة. |
| Objective Evaluation | استدعاء `route_distance()` لمسار مرشح. |
| Current | الحل المقبول حاليًا. |
| Best | أفضل حل تم تقييمه حتى الآن. |

### 22.5 خلاصة المرحلة

أضافت المرحلة 2C خوارزميتين تكملان الصورة:

- **Simulated Annealing** يستكشف بحرارة عالية ثم يصبح تدريجيًا أكثر جشعًا.
- **Tabu Search** يستكشف بذاكرة قصيرة تمنع الدوران وتسمح بالحركات الأسوأ.

كلتاهما:

- تبدأ من مسار صالح.
- تستخدم نفس تمثيل المسار ودالة المسافة.
- تسجل لقطة لكل تقييم.
- تحفظ أفضل مسار.
- تدعم التقدم وإعادة الإنتاج.

بعد هذه المرحلة، لم تبق من الخوارزميات المطلوبة إلا **الخوارزمية الجينية**.
أما الواجهة والرسوم وجلسات المقارنة فهي مرحلة لاحقة منفصلة.

---

> **ملاحظة ختامية:** هذا الدليل يشرح السلوك الفعلي للكود في
> `dztsp/algorithms/simulated_annealing.py` و
> `dztsp/algorithms/tabu_search.py`. عند تغيير القيم الافتراضية أو منطق
> القبول، يجب تحديث هذا الدليل والاختبارات معًا.

