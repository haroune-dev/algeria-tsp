# DzTSP — دليل المرحلة الثانية (أ)

## البحث العشوائي (Random Search) وبنية النتائج القابلة لإعادة الاستخدام

> هذا الملف شرح عربي مفصل للمرحلة **2A** من مشروع **DzTSP**.
> وهو تكملة لدليل المرحلة الأولى الموجود في `README_AR.md`.
>
> المرحلة الأولى بنت الأساس المشترك: تحميل البيانات، حساب المسافات، تمثيل
> المسارات، والتحقق منها وتقييمها. أما هذه المرحلة فتضيف **أول خوارزمية
> استكشافية** فوق هذا الأساس، وهي **البحث العشوائي**.
>
> الخوارزميات الخمس الأخرى، وواجهة Dash/Plotly، ورسوم التقارب، وجلسات
> المقارنة **لم تُنجز بعد**.
>
> **تحديث المرحلة 2B:** تم تنفيذ البحث المحلي وتسلق التلال.
> راجع [`README_PHASE2B_AR.md`](README_PHASE2B_AR.md) للشرح المفصل.
>
> **تحديث المرحلة 5:** تم تنفيذ الخوارزمية الجينية. راجع
> [`README_PHASE5_AR.md`](README_PHASE5_AR.md) للشرح المفصل.

---

## المحتويات

1. نظرة عامة
2. ما تم إنجازه في هذه المرحلة
3. الفكرة وراء البحث العشوائي
4. المصطلحات الأساسية
5. هيكل المشروع بعد التحديث
6. تدفق العملية
7. شرح `dztsp/algorithms/results.py`
8. شرح `dztsp/algorithms/random_search.py`
9. مثال يدوي صغير
10. التصدير والاستيراد
11. الاستخدام العملي من Python
12. الاختبارات الآلية
13. نتائج التشغيل الحالية
14. قرارات التصميم
15. ملاحظات وحدود
16. العلاقة بالمرحلة الأولى والمرحلة القادمة
17. مصطلحات مفيدة
18. خلاصة المرحلة

---

## 1. نظرة عامة

مشروع **DzTSP** يدرس مشكلة **بائع متجول** (Traveling Salesman Problem — TSP)
على **20 مدينة جزائرية**:

- البداية والنهاية ثابتتان عند **الجزائر العاصمة** (`Algiers`).
- كل مدينة أخرى تُزار **مرة واحدة فقط**.
- المطلوب تصغير مجموع المسافات الكلي.

بعد اكتمال الأساس في المرحلة الأولى، جاءت هذه المرحلة لتضيف:

- حزمة فرعية جديدة اسمها `dztsp/algorithms/`.
- بنية نتائج مشتركة يمكن لكل الخوارزميات القادمة استخدامها.
- خوارزمية **البحث العشوائي** كأول خوارزمية، وكأساس للمقارنة مع الخوارزميات
  الأكثر ذكاءً لاحقًا.
- اختبارات آلية تغطي سلوك الخوارزمية وبنية النتائج والتقدم.

الهدف التعليمي من هذه المرحلة هو إظهار أن البحث العشوائي **بسيط جدًا**، لكنه
يؤسس البنية التي ستستخدمها الخوارزميات الستة:

```text
توليد حل  →  تقييمه  →  مقارنته بالأفضل  →  حفظ الأفضل إن تحسّن  →  تكرار
```

---

## 2. ما تم إنجازه في هذه المرحلة

- [x] إنشاء مجلد `dztsp/algorithms/`.
- [x] إنشاء `algorithms/results.py` يحتوي على:
  - `SearchProgress` لقطة تقدم واحدة.
  - `SearchResult` النتيجة النهائية للخوارزمية.
- [x] إنشاء `algorithms/random_search.py` يحتوي على دالة `random_search()`.
- [x] إعادة استخدام دوال المرحلة الأولى دون إعادة كتابة منطق المسافات:
  - `random_route()` لتوليد مسار صحيح.
  - `route_distance()` لحساب طول الدورة المغلقة.
- [x] دعم `max_iterations` إجباري وموجب، دون سقف مكتوب داخل الكود.
- [x] دعم `seed` عبر مولّد عشوائي محلي `random.Random(seed)`.
- [x] تسجيل لقطة `SearchProgress` بعد **كل** تقييم.
- [x] دعم `progress_interval` و`progress_callback` اختياريين.
- [x] ضمان إرسال التقييم الأخير دائمًا إلى callback، دون تكرار.
- [x] تصدير الواجهة الجديدة من `dztsp/__init__.py` و`algorithms/__init__.py`.
- [x] كتابة 27 اختبارًا آليًا في `tests/test_random_search.py`.
- [x] توثيق الخوارزمية في `README.md`.
- [x] هذا الدليل العربي المفصل.

**لم يتم إنجاز** ما يلي، وهو خارج نطاق هذه المرحلة:

- البحث المحلي (Local Search).
- تسلق التلال (Hill Climbing).
- Simulated Annealing.
- Tabu Search.
- الخوارزمية الجينية (Genetic Algorithm).
- واجهة Dash أو أي واجهة أخرى.
- رسوم Plotly أو رسم التقارب.
- جلسات المقارنة أو التحديث الحي للرسم.
- قاعدة بيانات أو تكامل مع واجهات خارجية.

---

## 3. الفكرة وراء البحث العشوائي

### 3.1 ما هو البحث العشوائي؟

البحث العشوائي هو أبسط خوارزمية استكشافية:

> نولّد حلولًا صحيحة **عشوائية**، ونقيّم كل حل، ونحتفظ بأفضل حل صادفناه.

هو **لا يتعلم** من الحلول السابقة، ولا يحسّن الحل خطوة بخطوة. كل تقييم هو
محاولة مستقلة تمامًا. ولهذا السبب:

- يُستخدم غالبًا كـ **خط أساس** (baseline) للمقارنة.
- نتائجه تتحسن بزيادة عدد المحاولات، لكن ببطء.
- لا يضمن الوصول إلى الحل الأمثل.

### 3.2 لماذا هو مسألة تصغير؟

المطلوب هو أقصر دورة مغلقة، أي **أقل** مسافة كلية. لذلك:

- القيمة الأصغر أفضل.
- عند المقارنة بين مسارين، نحتفظ بالمسافة الأصغر.
- لا نستخدم "أكبر" أو "أقرب إلى قيمة هدف"؛ الهدف نفسه هو تصغير مجموع
  المسافات.

### 3.3 الخطوات العامة

لكل تكرار:

1. ولّد مسارًا صحيحًا عشوائيًا يزور كل المدن غير الجزائرية مرة واحدة.
2. احسب مسافة الدورة المغلقة، بما فيها العودة إلى الجزائر.
3. قارن المسافة بالمسافة الأفضل حتى الآن.
4. إذا كانت **أصغر تمامًا**، احفظ المسار كأفضل مسار.
5. سجّل لقطة تقدم.
6. انتقل إلى التكرار التالي.

بعد انتهاء التكرارات، نعيد أفضل مسار ومسافته وتاريخ التقارب.

### 3.4 لماذا البحث العشوائي ليس كافيًا؟

عدد التبديلات الممكنة للمدن الـ19 هو:

$$
19! \approx 1.216 \times 10^{17}
$$

وهو عدد ضخم جدًا. البحث العشوائي يستكشف عددًا محدودًا فقط من هذه
الاحتمالات، لذلك النتيجة غالبًا **جيدة نسبيًا** لكنها ليست بالضرورة قريبة من
المثلى. هذا يوضح الحاجة إلى الخوارزميات الخمس التالية في المراحل القادمة.

---

## 4. المصطلحات الأساسية

| المصطلح | المعنى في هذا المشروع |
|---|---|
| Route | مسار داخلي: تبديلة من 19 معرّفًا، لا تحتوي الجزائر. |
| Tour | الدورة الكاملة: الجزائر → المدن الـ19 → الجزائر. |
| Evaluation | تقييم واحد: حساب مسافة مسار واحد. |
| Iteration | تكرار واحد: توليد مسار ثم تقييمه. |
| Best-so-far | أفضل مسار/مسافة تم العثور عليه حتى هذه اللحظة. |
| History | سجل يحتوي لقطة بعد كل تقييم. |
| Seed | بذرة تجعل التسلسل العشوائي قابلًا لإعادة الإنتاج. |
| Callback | دالة اختيارية تُستدعى لاستلام تحديثات التقدم. |
| Convergence | تطور أفضل مسافة مع زيادة عدد التقييمات. |

في هذه المرحلة:

```text
عدد التقييمات = عدد التكرارات = max_iterations
```

لأن كل تكرار يولّد مسارًا واحدًا ويقيّمه مرة واحدة.

---

## 5. هيكل المشروع بعد التحديث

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
│       ├── results.py
│       └── random_search.py
├── scripts/
│   └── verify_foundation.py
├── tests/
│   ├── conftest.py
│   ├── test_data_loader.py
│   ├── test_distance.py
│   ├── test_route.py
│   └── test_random_search.py
├── pytest.ini
├── requirements.txt
├── README.md
├── README_AR.md
├── README_PHASE2A_AR.md
├── .gitignore
└── Projet3_2026_2027.pdf
```

### دور المجلدات

| المسار | الدور |
|---|---|
| `data/` | البيانات الخام. ملف CSV هو المصدر الوحيد للحقيقة. |
| `dztsp/` | الحزمة الأساسية: التحميل والمسافات والمسارات. |
| `dztsp/algorithms/` | **جديد**: الخوارزميات الاستكشافية وبنية نتائجها. |
| `scripts/` | سكربتات تحقق مساعدة، وليست جزءًا من منطق الخوارزميات. |
| `tests/` | الاختبارات الآلية لكل جزء. |

### دور الملفات الجديدة

| الملف | الدور |
|---|---|
| `dztsp/algorithms/__init__.py` | واجهة استيراد موحدة لبنية النتائج وخوارزمية البحث العشوائي. |
| `dztsp/algorithms/results.py` | تعريف `SearchProgress` و`SearchResult` فقط، بلا منطق بحث. |
| `dztsp/algorithms/random_search.py` | تنفيذ خوارزمية البحث العشوائي. |
| `tests/test_random_search.py` | 27 اختبارًا للخوارزمية والنتائج والتقدم والبذرة. |
| `README_PHASE2A_AR.md` | هذا الشرح العربي المفصل. |

### الملفات المعدّلة

| الملف | التعديل |
|---|---|
| `dztsp/__init__.py` | تصدير `SearchProgress` و`SearchResult` و`random_search`. |
| `README.md` | إضافة عنوان المرحلة وشرح البحث العشوائي وتحديث شجرة المشروع والنطاق. |

Phase 1 لم تُعدّل وظيفيًا: `data_loader.py` و`distance.py` و`route.py`
والبيانات والاعتماديات بقيت كما هي.

---

## 6. تدفق العملية

```text
data/algeria_20_cities_xy.csv
            │
            │  load_cities()
            ▼
      list[City]  ──────────────► build_distance_matrix()
            │                              │
            │                              ▼
            │                        matrix (20 × 20)
            │                              │
            ▼                              │
     random_search(cities, matrix, ...)    │
            │                              │
            │  لكل تكرار:                  │
            │    random_route(cities, rng) │
            │         │                    │
            │         ▼                    │
            │    route (19 IDs)            │
            │         │                    │
            │         ▼                    │
            │    route_distance(route, cities, matrix)
            │         │                    │
            │         ▼                    │
            │    distance (km)             │
            │         │                    │
            │         ▼                    │
            │    مقارنة صارمة مع best      │
            │         │                    │
            │         ▼                    │
            │    SearchProgress + history  │
            │         │                    │
            │         ▼                    │
            │    callback اختياري          │
            ▼                              │
      SearchResult  ◄─────────────────────┘
            │
            ├── best_route
            ├── best_distance
            ├── evaluations
            ├── history
            ├── elapsed_seconds
            └── seed
```

### القراءة الصحيحة للتدفق

1. تُحمّل المدن مرة واحدة.
2. تُبنى مصفوفة المسافات مرة واحدة.
3. `random_search()` تستقبل البيانات الجاهزة، ولا تحسب المسافات بنفسها.
4. كل تكرار يولد مسارًا ويقيّمه باستخدام المصفوفة.
5. النتيجة النهائية تحتوي على أفضل حل وتاريخ كامل.

---

## 7. شرح `dztsp/algorithms/results.py`

### 7.1 المسؤولية

هذا الملف **لا ينفذ أي خوارزمية**. وظيفته فقط تعريف شكل البيانات التي
تتبادلها الخوارزميات مع بقية المشروع:

- لقطة تقدم أثناء البحث.
- نتيجة نهائية بعد انتهاء البحث.

الفصل مهم لأنه سيتيح للخوارزميات الخمس القادمة إرجاع نفس الشكل، وبالتالي
تستطيع واجهة العرض لاحقًا التعامل معها جميعًا بنفس الطريقة.

### 7.2 لماذا `dataclass`؟

استخدام `@dataclass` يوفر:

- تعريفًا قصيرًا وواضحًا للحقول.
- مُنشئًا تلقائيًا.
- `__repr__` مفيدًا للطباعة والتشخيص.
- `__eq__` مفيدًا في الاختبارات (مقارنة اللقطات مباشرة).

لا توجد وراثة ولا تجريدات إضافية. الهدف أن يفهم الطالب الملف في دقائق.

### 7.3 `SearchProgress`

```python
@dataclass(frozen=True)
class SearchProgress:
    evaluation: int
    current_route: tuple[int, ...]
    current_distance: float
    best_route: tuple[int, ...]
    best_distance: float
```

شرح الحقول:

| الحقل | المعنى |
|---|---|
| `evaluation` | رقم التقييم، يبدأ من 1. |
| `current_route` | المسار الذي وُلّد في هذا التقييم (19 معرّفًا). |
| `current_distance` | مسافة هذا المسار. |
| `best_route` | أفضل مسار حتى هذا التقييم. |
| `best_distance` | أفضل مسافة حتى هذا التقييم. |

مثال تخيلي:

```text
evaluation     = 17
current_route  = (4, 9, 1, ...)
current_distance = 4820.5 km
best_route     = (2, 7, 15, ...)
best_distance  = 4510.2 km
```

### 7.4 لماذا `frozen=True`؟

`frozen=True` يجعل الكائن **غير قابل للتعديل** بعد إنشائه. هذا مهم لسببين:

1. **سلامة التاريخ**: عندما نضيف لقطة إلى `history`، نريد أن تبقى كما هي.
   لو كانت قابلة للتعديل، فقد تتغير لقطة قديمة عند تعديل متغير مشترك.
2. **وضوح التصميم**: اللقطة تمثل لحظة زمنية، واللحظة لا تتغير.

كما أن المسارات مخزنة كـ `tuple` وليس `list`، وهذا يعطي نفس الضمان: لا يمكن
إضافة أو حذف أو إعادة ترتيب عناصر مسار محفوظ في التاريخ.

### 7.5 `SearchResult`

```python
@dataclass(frozen=True)
class SearchResult:
    algorithm_name: str
    best_route: tuple[int, ...]
    best_distance: float
    evaluations: int
    history: tuple[SearchProgress, ...]
    elapsed_seconds: float
    seed: int | None
```

شرح الحقول:

| الحقل | المعنى |
|---|---|
| `algorithm_name` | اسم الخوارزمية، هنا `"Random Search"`. |
| `best_route` | أفضل مسار وجدته الخوارزمية. |
| `best_distance` | مسافة أفضل مسار، وتشمل العودة إلى الجزائر. |
| `evaluations` | عدد التقييمات الفعلي. |
| `history` | كل لقطات التقدم بالترتيب. |
| `elapsed_seconds` | زمن التنفيذ بالثواني. |
| `seed` | البذرة المستخدمة، أو `None`. |

### 7.6 لماذا `history` من نوع `tuple`؟

داخل الخوارزمية يُستخدم `list` أثناء البناء لأنه أسرع وأسهل في الإضافة.
وعند الإرجاع يُحوَّل إلى `tuple`:

```python
history=tuple(history)
```

السبب أن النتيجة النهائية يجب أن تكون ثابتة، ولا يستطيع المستخدم إضافة لقطة
جديدة إليها بالخطأ. هذا يحافظ على معنى "سجل تاريخي".

### 7.7 علاقة اللقطات برسم التقارب لاحقًا

كل `SearchProgress` يمثل نقطة محتملة في رسم التقارب:

```text
X = evaluation       (عدد المسارات المقيّمة)
Y = best_distance    (أفضل مسافة حتى الآن)
```

ويمكن أيضًا رسم `current_distance` لمقارنة المسار الحالي بالأفضل. لكن
المطلوب في المشروع هو منحنى **best-so-far**.

---

## 8. شرح `dztsp/algorithms/random_search.py`

### 8.1 التوقيع الكامل

```python
def random_search(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    max_iterations: int,
    *,
    seed: int | None = None,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
```

المعاملات:

| المعامل | النوع | إجباري؟ | المعنى |
|---|---|---|---|
| `cities` | `Sequence[City]` | نعم | كل المدن، بما فيها الجزائر. |
| `distance_matrix` | `np.ndarray` | نعم | مصفوفة المسافات الجاهزة. |
| `max_iterations` | `int` | نعم | عدد المسارات التي ستُقيَّم. |
| `seed` | `int \| None` | لا | بذرة المولّد العشوائي المحلي. |
| `progress_interval` | `int` | لا | كل كم تقييم يُستدعى callback. |
| `progress_callback` | `Callable \| None` | لا | دالة استقبال التقدم. |

النجمة `*` تعني أن المعاملات بعدها **keyword-only**، أي يجب تمريرها بالاسم:

```python
random_search(cities, matrix, 1000, seed=42, progress_interval=100)
```

هذا يمنع الخلط بين `seed` و`progress_interval` عند القراءة السريعة.

### 8.2 لماذا نستقبل `cities` و`distance_matrix` جاهزين؟

لأن المرحلة الأولى أنشأت هذه البيانات مرة واحدة:

- تحميل CSV مكلف نسبيًا ولا يجب تكراره في كل خوارزمية.
- بناء المصفوفة يحسب كل المسافات الزوجية مرة واحدة.
- الخوارزمية تحتاج فقط إلى **قراءة** المسافات من المصفوفة.

هذا الفصل يجعل الخوارزمية مستقلة عن طريقة تحميل البيانات، ويسهل اختبارها
ببيانات صغيرة اصطناعية.

### 8.3 التحقق من المدخلات

قبل أي عمل، تتحقق الدالة من:

```python
max_iterations = _require_positive_integer(max_iterations, "max_iterations")
progress_interval = _require_positive_integer(
    progress_interval, "progress_interval"
)
```

والدالة المساعدة:

```python
def _require_positive_integer(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f"{name} must be a positive integer; got {value!r}.")
    return int(value)
```

الحالات المرفوضة:

| القيمة | السبب |
|---|---|
| `0` | يجب أن يكون عدد التكرارات أكبر من صفر. |
| `-5` | سالب. |
| `2.5` | ليس عددًا صحيحًا. |
| `"100"` | نص وليس عددًا. |
| `None` | فارغ. |
| `True` | منطقي، وليس عددًا صحيحًا مقصودًا. |

لماذا نرفض `bool` صراحة؟ لأن في Python:

```python
isinstance(True, int)  # True
```

أي أن `True` يُعتبر عددًا صحيحًا بقيمة 1. رفضه يجعل الواجهة صريحة ويمنع
الالتباس.

### 8.4 التهيئة قبل الحلقة

```python
rng = random.Random(seed)
history: list[SearchProgress] = []
best_route: tuple[int, ...] | None = None
best_distance = math.inf

started_at = time.perf_counter()
```

- `rng`: مولّد عشوائي **محلي**. لا نستخدم `random.shuffle()` العام، ولا نغيّر
  حالة `random` العالمية. لذلك تشغيل الخوارزمية لا يؤثر على أي كود آخر
  يستخدم العشوائية.
- `history`: يبدأ فارغًا ويستقبل لقطة بعد كل تقييم.
- `best_route`: لا يوجد أفضل مسار بعد.
- `best_distance`: اللانهاية، لأن أول مسار يجب أن يُقبل.
- `started_at`: بداية قياس الزمن.

### 8.5 الحلقة الرئيسية خطوة بخطوة

```python
for evaluation in range(1, max_iterations + 1):
    route = random_route(cities, rng)
    distance = route_distance(route, cities, distance_matrix)

    if distance < best_distance:
        best_distance = distance
        best_route = route

    assert best_route is not None

    progress = SearchProgress(
        evaluation=evaluation,
        current_route=route,
        current_distance=distance,
        best_route=best_route,
        best_distance=best_distance,
    )
    history.append(progress)

    if progress_callback is not None and (
        evaluation % progress_interval == 0 or evaluation == max_iterations
    ):
        progress_callback(progress)
```

#### السطر 1: رقم التقييم

```python
for evaluation in range(1, max_iterations + 1):
```

يبدأ الترقيم من 1 وينتهي عند `max_iterations`. هذا يجعل `evaluation` في
السجل مطابقًا لما سيعرضه رسم التقارب لاحقًا: "المسار رقم 1، رقم 2، ...".

#### السطر 2: توليد مسار

```python
route = random_route(cities, rng)
```

`random_route()` من المرحلة الأولى:

- تأخذ قائمة المدن والمولّد العشوائي.
- تنسخ معرّفات المدن غير الجزائرية.
- تخلطها باستخدام `rng`.
- تعيد `tuple` بطول 19 في البيانات الحقيقية.

لذلك المسار **صحيح بنيويًا** منذ لحظة توليده: لا جزائر، ولا تكرار، ولا
معرّفات مجهولة.

#### السطر 3: التقييم

```python
distance = route_distance(route, cities, distance_matrix)
```

هذه الدالة:

- تتحقق من صحة المسار.
- تضيف الجزائر في البداية والنهاية.
- تجمع المسافات بين كل مدينتين متتاليتين من المصفوفة.
- تشمل الرجوع إلى الجزائر.

**لا يوجد أي حساب مسافة داخل خوارزمية البحث.** هذا مهم لأن:

- منطق المسافة موجود في مكان واحد.
- الخوارزميات القادمة ستستخدم نفس الدالة.
- أي تعديل في حساب المسافة ينعكس على الجميع.

#### السطر 4: المقارنة

```python
if distance < best_distance:
    best_distance = distance
    best_route = route
```

هنا قلب الخوارزمية:

- المقارنة **صارمة** (`<`)، وليست `<=`.
- إذا كانت المسافة الجديدة أصغر، نحفظها.
- إذا كانت مساوية، لا نغيّر الأفضل.

لماذا الصرامة؟

- إذا كان لدينا مساران بنفس المسافة، فلا داعي لاستبدال الأول.
- هذا يحافظ على أول حل وصل إلى القيمة، ويجعل السلوك واضحًا.
- في TSP المتماثل، المسار وعكسه لهما نفس المسافة، فلا فائدة من الاستبدال.

#### السطر 5: ضمان وجود أفضل مسار

```python
assert best_route is not None
```

بعد أول تقييم، تكون `best_distance` قد استبدلت `math.inf`، لذلك `best_route`
موجود. هذا `assert` يوثق الحقيقة للقارئ وللأدوات، وليس تحققًا من مدخلات
المستخدم.

#### السطر 6: إنشاء اللقطة

```python
progress = SearchProgress(
    evaluation=evaluation,
    current_route=route,
    current_distance=distance,
    best_route=best_route,
    best_distance=best_distance,
)
```

كل تقييم يُنتج لقطة كاملة. لاحظ أن `best_route` هنا هو **نفس المرجع** لمساره
الفعلي، لكنه `tuple` غير قابل للتعديل، لذلك آمن.

#### السطر 7: تسجيل اللقطة

```python
history.append(progress)
```

يُسجَّل **كل** تقييم، وليس فقط التقييمات التي تحسّن الأفضل. هذا ضروري لأن رسم
التقارب يحتاج نقطة لكل تقييم، وليس فقط نقاط التحسن.

#### السطر 8: إشعار التقدم

```python
if progress_callback is not None and (
    evaluation % progress_interval == 0 or evaluation == max_iterations
):
    progress_callback(progress)
```

- إذا لم يوجد callback، لا يحدث شيء.
- إذا وُجد، يُستدعى كل `progress_interval` تقييمات.
- الشرط الثاني يضمن إرسال التقييم الأخير دائمًا.
- الشرط كله داخل `if` واحد، لذلك لا يُستدعى الأخير مرتين عندما يكون من
  مضاعفات الفاصل.

أمثلة:

| `max_iterations` | `progress_interval` | أرقام التقييمات المرسلة |
|---:|---:|---|
| 25 | 10 | 10, 20, 25 |
| 20 | 5 | 5, 10, 15, 20 |
| 1 | 100 | 1 |
| 7 | 1 | 1, 2, 3, 4, 5, 6, 7 |

### 8.6 بعد الحلقة

```python
elapsed_seconds = time.perf_counter() - started_at
```

ثم:

```python
return SearchResult(
    algorithm_name="Random Search",
    best_route=best_route,
    best_distance=best_distance,
    evaluations=max_iterations,
    history=tuple(history),
    elapsed_seconds=elapsed_seconds,
    seed=seed,
)
```

- `evaluations` يساوي `max_iterations` لأن كل تكرار قيّم مسارًا واحدًا.
- `history` يُحوَّل إلى `tuple` ليصبح ثابتًا.
- `seed` يُعاد كما أُدخل، حتى لو كان `None`.

### 8.7 لماذا لا يوجد شرط توقف مبكر؟

الخوارزمية يجب أن تنفذ **بالضبط** `max_iterations` تقييمًا. لا يوجد:

- حد زمني.
- حد أدنى للتحسن.
- توقف عند الوصول إلى قيمة معينة.
- سقف داخلي مكتوب في الكود.

التحكم كله بيد المستدعي. هذا يجعل النتائج قابلة للمقارنة العادلة بين
الخوارزميات، ويجعل الاختبارات حتمية.

### 8.8 التعقيد

إذا كان عدد المدن $n = 20$:

- `random_route()` تخلط $n-1$ معرّفًا: $O(n)$.
- `route_distance()` تجمع $n$ مسافة: $O(n)$.
- إذن كل تكرار $O(n)$.
- إجمالي الوقت $O(\text{max\_iterations} \times n)$.

وبما أن $n$ ثابت صغير (20)، فالوقت عمليًا خطي في عدد التكرارات.

الذاكرة:

- `history` تحتفظ بلقطة لكل تقييم.
- كل لقطة تحتوي مسارين (الحالي والأفضل)، كل منهما 19 معرّفًا.
- إذن الذاكرة $O(\text{max\_iterations} \times n)$.

لعدد آلاف أو عشرات الآلاف من التكرارات، هذا مقبول. أما الملايين فتحتاج
تفكيرًا في تسجيل أقل أو ضغط التاريخ، وهو خارج نطاق هذه المرحلة.

### 8.9 هل الخوارزمية تستخدم الحالة العشوائية العامة؟

لا. هذا سطر مهم:

```python
rng = random.Random(seed)
```

ثم يُمرَّر `rng` إلى `random_route()`. لا يُستدعى:

```python
random.seed(...)        # لا
random.shuffle(...)     # لا
```

وبالتالي:

- تشغيل البحث لا يغيّر `random.getstate()`.
- يمكن تشغيل خوارزميتين بذرتين مختلفتين دون تداخل.
- النتائج لا تعتمد على أي كود آخر استخدم العشوائية قبلها.

هذه الخاصية مغطاة باختبار مخصص.

---

## 9. مثال يدوي صغير

لنستخدم 4 مدن تشكل مستطيلًا:

| ID | المدينة | $x$ | $y$ |
|---:|---|---:|---:|
| 0 | Algiers | 0 | 0 |
| 1 | A | 3 | 0 |
| 2 | B | 3 | 4 |
| 3 | C | 0 | 4 |

المسافات:

```text
Algiers ↔ A = 3
A ↔ B       = 4
B ↔ C       = 3
C ↔ Algiers = 4
Algiers ↔ B = 5
A ↔ C       = 5
```

المسار الداخلي الصحيح هو تبديلة من 3 معرّفات (كل المدن غير الجزائرية).

### المسار الأول: `(1, 2, 3)`

```text
Algiers → A → B → C → Algiers
   3    + 4 + 3 + 4 = 14 km
```

اللقطة الأولى:

```text
evaluation       = 1
current_route    = (1, 2, 3)
current_distance = 14.0
best_route       = (1, 2, 3)
best_distance    = 14.0
```

### المسار الثاني: `(3, 2, 1)`

هو عكس المسار الأول:

```text
Algiers → C → B → A → Algiers
   4    + 3 + 4 + 3 = 14 km
```

اللقطة الثانية:

```text
evaluation       = 2
current_route    = (3, 2, 1)
current_distance = 14.0
best_route       = (1, 2, 3)   ← لم يتغير
best_distance    = 14.0        ← لم يتغير
```

هذا يوضح **المقارنة الصارمة**: المسافة لم تتحسن، فلم نستبدل المسار. الاختبار
`test_equal_distance_does_not_replace_the_best_route` يتحقق من هذه الحالة
بالضبط باستخدام نفس المستطيل.

---

## 10. التصدير والاستيراد

### `dztsp/algorithms/__init__.py`

```python
"""Search algorithms and their shared result records."""

from .random_search import random_search
from .results import SearchProgress, SearchResult

__all__ = ["SearchProgress", "SearchResult", "random_search"]
```

### `dztsp/__init__.py`

أضيف السطر:

```python
from .algorithms import SearchProgress, SearchResult, random_search
```

وأضيفت الأسماء إلى `__all__`.

بهذا يمكن الاستيراد من الواجهة العامة:

```python
from dztsp import random_search, SearchProgress, SearchResult
```

بدلًا من:

```python
from dztsp.algorithms.random_search import random_search
```

الاستيراد العام يجعل الكود الدراسي أقصر وأوضح، ويجعل الواجهة مستقرة
للمراحل القادمة.

---

## 11. الاستخدام العملي من Python

### 11.1 تشغيل أساسي

```python
from dztsp import build_distance_matrix, expand_route, load_cities, random_search

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = random_search(
    cities,
    distance_matrix,
    max_iterations=1000,
    seed=42,
)

print(result.algorithm_name)          # Random Search
print(result.best_distance)           # ... km
print(result.evaluations)             # 1000
print(len(result.history))            # 1000

full_tour = expand_route(result.best_route, cities)
print(" -> ".join(city.name for city in full_tour))
```

### 11.2 قراءة تاريخ التقارب

```python
first = result.history[0]
last = result.history[-1]

print(first.evaluation, first.best_distance)
print(last.evaluation, last.best_distance)

# أفضل مسافة لا تزيد أبدًا
for earlier, later in zip(result.history, result.history[1:]):
    assert later.best_distance <= earlier.best_distance
```

هذا هو البيانات التي ستغذي رسم التقارب لاحقًا:

```text
X = [snapshot.evaluation for snapshot in result.history]
Y = [snapshot.best_distance for snapshot in result.history]
```

### 11.3 إعادة الإنتاج بالبذرة

```python
first = random_search(cities, distance_matrix, 500, seed=2026)
second = random_search(cities, distance_matrix, 500, seed=2026)

assert first.best_route == second.best_route
assert first.best_distance == second.best_distance
assert first.history == second.history
```

ملاحظة: `elapsed_seconds` سيتغير طبيعيًا بين التشغيلين؛ إعادة الإنتاج تخص
المسارات والمسافات والتاريخ، وليس زمن التنفيذ.

### 11.4 متابعة التقدم دون واجهة رسومية

```python
def show_progress(progress):
    print(
        f"evaluation {progress.evaluation}: "
        f"current={progress.current_distance:.3f} km, "
        f"best={progress.best_distance:.3f} km"
    )

result = random_search(
    cities,
    distance_matrix,
    max_iterations=10_000,
    seed=42,
    progress_interval=500,
    progress_callback=show_progress,
)
```

سيُطبع:

```text
evaluation 500: ...
evaluation 1000: ...
...
evaluation 10000: ...
```

حتى لو لم يكن عدد التكرارات من مضاعفات 500، سيُرسل التقييم الأخير.

### 11.5 تشغيل بلا callback

```python
result = random_search(cities, distance_matrix, 2000)
```

هذا صحيح تمامًا. الـ callback اختياري، وغيابه لا يغيّر أي قرار في البحث.

---

## 12. الاختبارات الآلية

### 12.1 تجهيزات الاختبار

الاختبارات تستخدم:

- `cities` و`distance_matrix` من `tests/conftest.py` للبيانات الحقيقية.
- `small_cities` و`small_matrix` محليًا: 4 مدن تشكل مستطيلًا 3 × 4.

البيانات الصغيرة تجعل الاختبارات:

- سريعة.
- حتمية.
- سهلة الحساب يدويًا.

### 12.2 توزيع الاختبارات

| الملف | العدد |
|---|---:|
| `tests/test_data_loader.py` | 16 |
| `tests/test_distance.py` | 12 |
| `tests/test_route.py` | 17 |
| `tests/test_random_search.py` | **27** |
| **المجموع** | **72** |

### 12.3 الاختبارات الـ27 بالتفصيل

| # | الاختبار | ماذا يتحقق منه |
|---:|---|---|
| 1 | `test_performs_exactly_the_requested_evaluations` | 25 تقييمًا بالضبط، وتاريخ من 25 لقطة، وترقيم 1..25. |
| 2 | `test_best_route_is_a_valid_permutation` | أفضل مسار صحيح، وكل اللقطات تحتوي مسارات صحيحة. |
| 3 | `test_best_distance_includes_the_return_to_algiers` | المسافة النهائية تساوي مجموع الأضلاع بما فيها العودة. |
| 4 | `test_best_so_far_distance_never_increases` | أفضل مسافة لا تزيد أبدًا. |
| 5 | `test_equal_distance_does_not_replace_the_best_route` | المسافة المساوية لا تستبدل الأفضل. |
| 6 | `test_final_history_snapshot_agrees_with_result` | آخر لقطة تطابق النتيجة النهائية. |
| 7 | `test_same_seed_reproduces_the_same_search` | نفس البذرة تعطي نفس المسار والمسافة والتاريخ. |
| 8 | `test_different_seeds_are_supported` | بذرتان مختلفتان تعطيان تاريخين مختلفين. |
| 9 | `test_invalid_iteration_counts_are_rejected` | رفض 0، -1، 2.5، "10"، None، True. |
| 10 | `test_invalid_progress_intervals_are_rejected` | رفض نفس القيم غير الصالحة للفاصل. |
| 11 | `test_progress_callback_receives_batched_updates` | الإرسال عند 10، 20، 25 مع حفظ كل التاريخ. |
| 12 | `test_final_callback_is_delivered_even_with_a_larger_interval` | إرسال التقييم 1 عندما الفاصل 100. |
| 13 | `test_final_callback_is_not_duplicated` | عدم تكرار التقييم الأخير عند 5، 10، 15، 20. |
| 14 | `test_runs_without_a_callback` | العمل الصحيح دون callback. |
| 15 | `test_callback_does_not_change_search_decisions` | وجود callback لا يغيّر القرارات. |
| 16 | `test_does_not_modify_the_global_random_state` | عدم تغيير حالة `random` العامة. |
| 17 | `test_random_search_on_the_real_dataset` | اختبار على البيانات الحقيقية: 19 مدينة، 50 لقطة، مسافة مستقلة. |

ملاحظة: الاختبارات 9 و10 مُعاملة (parametrized) بست قيم، لذلك عدد الحالات
الفعلية أكبر من 17 اسمًا، لكن pytest يجمعها إلى 27 اختبارًا في هذا الملف.

### 12.4 أهم أفكار الاختبارات

#### التحقق من عدد التقييمات

```python
result = random_search(small_cities, small_matrix, 25, seed=11)

assert result.evaluations == 25
assert len(result.history) == 25
assert [s.evaluation for s in result.history] == list(range(1, 26))
```

#### التحقق من صحة المسار

```python
validate_route(result.best_route, small_cities)
assert set(result.best_route) == set(non_algiers_ids(small_cities))
```

#### التحقق من عدم زيادة أفضل مسافة

```python
running_best = math.inf
for snapshot in result.history:
    running_best = min(running_best, snapshot.current_distance)
    assert snapshot.best_distance == running_best
```

#### التحقق من الاستقلال عن callback

يُشغَّل البحث مرتين بنفس البذرة: مرة بلا callback ومرة به. يجب أن يتطابق
التاريخ وأفضل مسار ومسافة. هذا يثبت أن callback مجرد **إشعار**، وليس جزءًا من
منطق البحث.

### 12.5 تشغيل الاختبارات

```bash
.venv/bin/python -m pytest
```

النتيجة الحالية:

```text
72 passed in 0.61s
```

ولتشغيل اختبارات البحث العشوائي فقط:

```bash
.venv/bin/python -m pytest tests/test_random_search.py
```

النتيجة:

```text
27 passed
```

---

## 13. نتائج التشغيل الحالية

### 13.1 تشغيل حقيقي بـ1000 تكرار

```bash
.venv/bin/python - <<'PY'
from dztsp import build_distance_matrix, load_cities, random_search

cities = load_cities()
matrix = build_distance_matrix(cities)
result = random_search(cities, matrix, 1000, seed=42)

print(result.algorithm_name)
print("best distance:", result.best_distance)
print("evaluations:", result.evaluations)
print("history:", len(result.history))
print("elapsed:", round(result.elapsed_seconds, 6), "s")
PY
```

النتيجة في هذه البيئة:

```text
Random Search
best distance: 4525.796623328883
evaluations: 1000
history: 1000
elapsed: 0.31886 s
```

هذه القيمة **ليست الحل الأمثل**، وليست مضمونة. هي أفضل ما وجده البحث العشوائي
خلال 1000 محاولة. الهدف من هذه المرحلة هو البنية والخوارزمية، وليس تحسين
الجودة إلى أقصى حد.

### 13.2 التحقق من المرحلة الأولى

```bash
.venv/bin/python scripts/verify_foundation.py
```

النتيجة ما زالت كما هي:

```text
DzTSP - Phase 1 foundation verification
==============================================
Cities loaded: 20
Start city: Algiers (ID 0)
Non-Algiers cities in route: 19
Distance matrix: 20 x 20, symmetric, zero diagonal
Algiers-Oran distance: 353.0199548 km (reference 353.0199548 km)
Closed-tour distance: 8111.928 km (return leg to Algiers: 37.351 km)

All foundation checks passed.
```

هذا يؤكد أن إضافة الخوارزمية لم تغيّر سلوك الأساس.

### 13.3 ملخص النتائج

| الفحص | النتيجة |
|---|---|
| اختبارات المرحلة الأولى | 45 ناجحًا |
| اختبارات البحث العشوائي | 27 ناجحًا |
| إجمالي الاختبارات | **72 ناجحًا، 0 فاشل** |
| سكربت التحقق | ناجح |
| 1000 تكرار، بذرة 42 | 4525.797 km |
| عدد التقييمات | 1000 |
| عدد لقطات التاريخ | 1000 |

---

## 14. قرارات التصميم

### 14.1 إعادة استخدام أساس المرحلة الأولى

لم يُعد كتب أي منطق لـ:

- تحميل المدن.
- حساب المسافات.
- التحقق من المسارات.
- حساب طول الدورة.

الخوارزمية تستدعي `random_route()` و`route_distance()` فقط. هذا يقلل
الازدواجية ويضمن أن كل الخوارزميات القادمة ستقيس المسافة بنفس الطريقة.

### 14.2 مجلد `algorithms` مستقل

وضع الخوارزميات في مجلد فرعي:

- يفصل "النواة" عن "البحث".
- يجعل إضافة الخوارزميات الخمس القادمة منظمًا.
- يمنع تضخم `dztsp/` بملفات كثيرة في المستوى الأول.

### 14.3 سجلات ثابتة (frozen)

`SearchProgress` و`SearchResult` غير قابلتين للتعديل. هذا:

- يحمي التاريخ من التغيير العرضي.
- يجعل المقارنة في الاختبارات موثوقة.
- يعطي معنى واضحًا للقطة: لحظة لا تتغير.

### 14.4 مولّد عشوائي محلي

`random.Random(seed)` بدلًا من الحالة العامة:

- يضمن إعادة الإنتاج.
- يمنع التأثير على كود آخر.
- يسمح بتشغيل عدة خوارزميات بذرّات مختلفة.

### 14.5 التحسين الصارم فقط

`distance < best_distance` وليس `<=`:

- يحافظ على أول أفضل حل.
- يمنع استبدالًا بلا فائدة عند تساوي المسافة.
- يجعل السلوك سهل الشرح للبروفيسور.

### 14.6 تاريخ كامل لكل تقييم

حتى لو كان callback يستقبل تحديثات مجمعة، فإن `history` تسجل كل تقييم. هذا
ضروري لرسم تقارب دقيق، وليس فقط لرسم نقاط متباعدة.

### 14.7 callback اختياري ومفصول

الخوارزمية لا تعرف شيئًا عن Dash أو Plotly أو أي واجهة. callback مجرد دالة
Python عادية. هذا يبقي الخوارزمية قابلة للاستخدام في:

- سكربت عادي.
- اختبار.
- دفتر Jupyter.
- واجهة ويب لاحقًا.

### 14.8 ضمان التقييم الأخير

حتى لو كان `max_iterations` غير قابل للقسمة على `progress_interval`، يُرسل
التقييم الأخير. هذا يمنع واجهة المستقبل من الانتظار إلى ما لا نهاية لآخر
تحديث.

### 14.9 التحقق عند حدود الواجهة

التحقق من `max_iterations` و`progress_interval` يحدث في بداية الدالة. هذا
يعطي رسالة خطأ واضحة بدلًا من سلوك غامض داخل الحلقة.

### 14.10 لا إطار عمل عام

لا توجد:

- فئات أساس مجردة (abstract base classes).
- أنظمة إضافات (plugins).
- تسجيل ديناميكي.
- وراثة متعددة.

الهدف تعليمي: كود يستطيع الطالب شرحه سطرًا بسطر.

---

## 15. ملاحظات وحدود

### 15.1 لا ضمان للوصول إلى الحل الأمثل

البحث العشوائي لا يستكشف كل الاحتمالات. النتيجة تعتمد على الحظ وعدد
التكرارات. زيادة العدد تحسّن النتيجة عمومًا، لكنها لا تضمن الأمثلية.

### 15.2 الذاكرة تزداد خطيًا

لأن كل تقييم يُحفظ في `history`، فإن استهلاك الذاكرة يزداد مع عدد التكرارات.
لبضع آلاف أو عشرات الآلاف، هذا مقبول. للملايين، قد نحتاج لاحقًا إلى:

- تسجيل نقاط متباعدة.
- تخزين مضغوط.
- خيار لتعطيل التاريخ الكامل.

هذه تحسينات مستقبلية، وليست مطلوبة الآن.

### 15.3 `elapsed_seconds` يشمل كل شيء

الزمن المقاس يشمل:

- توليد المسارات.
- حساب المسافات.
- إنشاء اللقطات.
- استدعاء callback.

لذلك هو زمن تنفيذ عملي، وليس زمن "التقييم فقط". هذا مناسب للمقارنة
العملية، لكنه ليس قياسًا دقيقًا لأداء دالة المسافة وحدها.

### 15.4 استثناءات callback تنتقل للمستدعي

إذا رفعت دالة callback استثناءً، فإنه ينتقل خارج `random_search()` ويوقف
البحث. هذا سلوك مقصود: لا نخفي أخطاء المستخدم. من يريد تسجيل الأخطاء
وتجاهلها، يمكنه التعامل معها داخل callback نفسه.

### 15.5 نوع `seed` غير مُتحقق منه

الكود يمرر `seed` إلى `random.Random(seed)`. المكتبة القياسية تقبل `None`
وأنواعًا أخرى. الاختبارات تتحقق من إعادة الإنتاج ببذرة عددية، وليس من رفض
أنواع غير صالحة. هذا مقبول لأن البذرة أداة تحكم، وليست مدخلًا حسابيًا.

### 15.6 `assert` ليس تحققًا من المدخلات

الـ`assert` الموجود:

```python
assert best_route is not None
```

يوثق حقيقة داخلية بعد أول تقييم. لو شُغّل Python بخيار `-O`، فقد تُزال
الـassertions. لكن هذا لا يضر، لأن المنطق نفسه يضمن وجود المسار بعد أول
تقييم. التحقق الحقيقي من المدخلات يتم عبر `ValueError`.

### 15.7 البحث لا يتعلم من المحاولات السابقة

هذه ليست عيبة في التنفيذ، بل طبيعة الخوارزمية. كل مسار جديد مستقل عن الذي
قبله. الخوارزميات القادمة (Local Search، Hill Climbing، إلخ) هي التي ستضيف
الاستفادة من الحل السابق.

### 15.8 لا توجد مقارنة آلية بين الخوارزميات بعد

هذه المرحلة توفر البنية (`SearchResult`) التي ستُستخدم لاحقًا في المقارنة،
لكنها لا تنفذ:

- جلسات مقارنة.
- جدول نتائج موحد.
- رسوم بيانية.
- تصدير CSV للنتائج.

كلها مؤجلة إلى مرحلة الواجهة والمقارنة.

---

## 16. العلاقة بالمرحلة الأولى والمرحلة القادمة

### 16.1 ما الذي أخذته هذه المرحلة من Phase 1؟

| العنصر | الاستخدام |
|---|---|
| `City` | تمثيل المدن. |
| `load_cities()` | تحميل البيانات في الأمثلة والاختبارات. |
| `build_distance_matrix()` | بناء المصفوفة مرة واحدة. |
| `random_route()` | توليد مسار صحيح. |
| `route_distance()` | تقييم الدورة المغلقة. |
| `validate_route()` | التحقق في الاختبارات. |
| `expand_route()` | عرض المسار الكامل في الأمثلة. |

لم تُعدّل أي من هذه الدوال.

### 16.2 ما الذي تضيفه المرحلة القادمة؟

المرحلة التالية ستبدأ تنفيذ الخوارزمية الثانية، غالبًا **Local Search** أو
**Hill Climbing**، فوق نفس البنية:

```python
from dztsp import SearchResult, SearchProgress

def some_algorithm(cities, distance_matrix, ...):
    ...
    return SearchResult(
        algorithm_name="...",
        best_route=...,
        best_distance=...,
        evaluations=...,
        history=tuple(history),
        elapsed_seconds=...,
        seed=seed,
    )
```

كل خوارزمية قادمة يجب أن:

- تستقبل `cities` و`distance_matrix` الجاهزين.
- تعمل على مسار داخلي من 19 معرّفًا.
- تستخدم `route_distance()` أو تحسينًا مشروعًا قائمًا على نفس المصفوفة.
- تعيد `SearchResult`.
- تسجل `SearchProgress` لكل تقييم.
- تبقى مستقلة عن الواجهة.

### 16.3 ما الذي لن يتغير؟

- البيانات وCSV.
- حساب المسافات.
- تمثيل المسار.
- التحقق من الصحة.
- بنية `SearchProgress` و`SearchResult` (إلا إذا ظهرت حاجة واضحة).

هذا الاستقرار هو الهدف من بناء الأساس أولًا.

---

## 17. مصطلحات مفيدة

| المصطلح | المعنى |
|---|---|
| Random Search | بحث عشوائي: توليد حلول عشوائية وتقييمها. |
| Baseline | خط أساس للمقارنة مع خوارزميات أفضل. |
| Evaluation | عملية حساب مسافة مسار واحد. |
| Iteration | دورة توليد وتقييم واحدة. |
| Best-so-far | أفضل ما تم العثور عليه حتى اللحظة. |
| Convergence history | سجل تطور أفضل مسافة مع التقييمات. |
| Seed | بذرة تحدد تسلسل الأرقام العشوائية. |
| Callback | دالة تُستدعى لإشعار طرف آخر بالتقدم. |
| Batch | مجموعة تحديثات تُرسل دفعة واحدة بدلًا من كل تقييم. |
| Strict improvement | تحسن صارم: القيمة الجديدة أصغر تمامًا. |
| Deterministic | قابل لإعادة الإنتاج بنفس المدخلات. |
| Immutable | غير قابل للتعديل بعد الإنشاء. |
| Objective function | دالة الهدف: المسافة الكلية التي نصغّرها. |

---

## 18. خلاصة المرحلة

أضافت هذه المرحلة إلى المشروع:

- أول خوارزمية استكشافية عاملة: **Random Search**.
- بنية نتائج مشتركة قابلة لإعادة الاستخدام: `SearchProgress` و`SearchResult`.
- تاريخ تقارب كامل: لقطة لكل تقييم.
- دعم إعادة الإنتاج عبر `seed`.
- تحديثات تقدم اختيارية ومجمعة عبر callback.
- 27 اختبارًا آليًا تغطي الخوارزمية والنتائج والتقدم والحتمية.
- توثيقًا عربيًا وإنجليزيًا.

الخوارزمية قصيرة وقابلة للشرح:

```text
لكل تكرار:
    مسار عشوائي صحيح
    احسب مسافته الكاملة
    إذا كانت أصغر من الأفضل:
        احفظها
    سجّل اللقطة
    أرسل التقدم إن حان وقته
أعد أفضل مسار ومسافته وتاريخه
```

الأساس جاهز الآن للخوارزميات الخمس التالية، وواجهة العرض لاحقًا ستجد في
`result.history` كل ما تحتاجه لرسم منحنى التقارب دون أي تعديل على منطق
الخوارزمية.

---

## روابط ذات صلة

- دليل المرحلة الأولى: [`README_AR.md`](README_AR.md)
- التوثيق المختصر بالإنجليزية: [`README.md`](README.md)
- وصف المشروع الرسمي: `Projet3_2026_2027.pdf`
