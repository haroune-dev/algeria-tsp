# DzTSP — دليل المرحلة الثانية (ب)

## البحث المحلي وتسلق التلال: استراتيجيتا التحسين الأول والأفضل

> هذا الملف شرح عربي مفصل للمرحلة **2B** من مشروع **DzTSP**.
> وهو تكملة لدليل المرحلة الأولى `README_AR.md` ودليل المرحلة 2A
> `README_PHASE2A_AR.md`.
>
> المرحلة 2B تضيف خوارزميتين جديدتين فوق الأساس المشترك:
>
> 1. **البحث المحلي** (Local Search) باستراتيجية **التحسين الأول**
>    (First Improvement).
> 2. **تسلق التلال** (Hill Climbing) باستراتيجية **التحسين الأفضل**
>    (Best Improvement / Steepest Descent).
>
> الخوارزميتان تستخدمان **نفس جوار التبديل** (Swap Neighborhood)، وتعيدان
> نفس بنية النتائج `SearchResult`، وتلتزمان بنفس طريقة عدّ التقييمات وتسجيل
> تاريخ التقارب.
>
> الخوارزميات الثلاث المتبقية، وواجهة Dash/Plotly، ورسوم التقارب، وجلسات
> المقارنة **لم تُنجز بعد**.
>
> **تحديث المرحلة 5:** تم تنفيذ الخوارزمية الجينية. راجع
> [`README_PHASE5_AR.md`](README_PHASE5_AR.md) للشرح المفصل.

---

## المحتويات

1. نظرة عامة
2. ما تم إنجازه في هذه المرحلة
3. الفكرة العامة: البحث المحلي والجوار
4. جوار التبديل المشترك
5. المسار الابتدائي والبذرة
6. البحث المحلي — التحسين الأول
7. تسلق التلال — التحسين الأفضل
8. مقارنة مباشرة بين الاستراتيجيتين
9. عدّ التقييمات وسجل التقارب
10. التقدم وcallbacks
11. بنية النتائج المشتركة
12. هيكل المشروع بعد التحديث
13. شرح الملفات الجديدة
14. التصدير والاستيراد
15. الاستخدام العملي من Python
16. الاختبارات الآلية
17. نتائج التشغيل والعرض
18. قرارات التصميم
19. ملاحظات وحدود
20. العلاقة بالمراحل السابقة والخطوة القادمة
21. مصطلحات مفيدة
22. خلاصة المرحلة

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
| **Phase 2B** | **البحث المحلي (First Improvement) وتسلق التلال (Best Improvement).** |

أصبح لدينا الآن **ثلاث خوارزميات** من الخوارزميات الست المطلوبة:

1. البحث العشوائي.
2. البحث المحلي.
3. تسلق التلال.

وتبقى:

4. Simulated Annealing.
5. Tabu Search.
6. الخوارزمية الجينية (Genetic Algorithm).

الهدف التعليمي من هذه المرحلة هو إظهار أن **البحث المحلي** يبدأ من حل
ويحسّنه تدريجيًا عبر جيرانه، وأن **طريقة اختيار الجار** تصنع فرقًا حقيقيًا
في سلوك الخوارزمية وعدد التقييمات، حتى لو كان الجوار نفسه في الحالتين.

---

## 2. ما تم إنجازه في هذه المرحلة

- [x] إنشاء مساعد الجوار المشترك `swap_neighbors()`.
- [x] تنفيذ **Local Search** باستراتيجية **First Improvement**.
- [x] تنفيذ **Hill Climbing** باستراتيجية **Best Improvement**.
- [x] دعم مسار ابتدائي صريح `initial_route`.
- [x] التحقق من المسار الابتدائي باستخدام `validate_route()`.
- [x] تحويل المسار الابتدائي إلى `tuple` دون تعديل مسار المستدعي.
- [x] توليد مسار عشوائي عند عدم توفير مسار ابتدائي.
- [x] استخدام `random.Random(seed)` محلي دون تغيير الحالة العشوائية العامة.
- [x] دعم `seed` وتسجيله في `SearchResult.seed`.
- [x] عدّ كل تقييم موضوعي وتخزين لقطة `SearchProgress` له.
- [x] ضمان أن أفضل مسافة لا تزيد أبدًا.
- [x] ضمان أن آخر لقطة تطابق النتيجة النهائية.
- [x] دعم `progress_interval` و`progress_callback`.
- [x] ضمان إرسال التقييم الأخير **مرة واحدة** حتى لو لم يكن من مضاعفات الفاصل.
- [x] تصدير الخوارزميتين والمساعد من `dztsp`.
- [x] كتابة **74 اختبارًا جديدًا**.
- [x] تحديث `README.md` بشرح الخوارزميتين وجدول مقارنة.
- [x] هذا الدليل العربي المفصل.

**لم يتم إنجاز** ما يلي، وهو خارج النطاق:

- Simulated Annealing.
- Tabu Search.
- الخوارزمية الجينية.
- أي واجهة Dash أو غيرها.
- رسوم Plotly أو رسم التقارب.
- التحديث الحي للرسم.
- جلسات المقارنة.
- قاعدة بيانات أو تكامل خارجي.

---

## 3. الفكرة العامة: البحث المحلي والجوار

### 3.1 ما هو البحث المحلي؟

البحث المحلي يبدأ من **حل واحد**، ثم يحاول تحسينه عبر الانتقال إلى حل
**جار** أفضل. إذا لم يجد جارًا أفضل، يتوقف.

هو يختلف عن البحث العشوائي:

| البحث العشوائي | البحث المحلي |
|---|---|
| يولّد حلولًا مستقلة عشوائية. | يبدأ من حل ويحسّنه تدريجيًا. |
| لا يستفيد من الحل السابق. | كل خطوة تبني على الحل الحالي. |
| قد يستكشف مناطق بعيدة. | يستكشف محيط الحل الحالي فقط. |
| لا يتوقف عند حد أدنى محلي. | يتوقف عند أول حد أدنى محلي يجده. |

### 3.2 ما هو الجار؟

الجار هو حل **قريب** من الحل الحالي، ويُنتج بتغيير صغير فيه.

في مشكلة TSP، من أشهر أنواع الجوار:

- **Swap**: تبديل موقع مدينتين.
- **2-opt**: عكس مقطع من المسار.
- **Insertion**: نقل مدينة إلى موضع آخر.

هذه المرحلة تستخدم **Swap Neighborhood** فقط، وهو نفس الجوار للخوارزميتين.

### 3.3 الحد الأدنى المحلي

بعد سلسلة من التحسينات، قد نصل إلى مسار لا يوجد في جيرانه أي مسار أقصر.
هذا يسمى **حدًا أدنى محليًا** (Local Minimum) بالنسبة للجوار المستخدم.

هو **ليس بالضرورة** الحد الأدنى العالمي (Global Minimum). قد يكون هناك مسار
أقصر بكثير في منطقة أخرى من فضاء البحث، لكن البحث المحلي لا يستطيع الوصول
إليه لأنه لا يقبل إلا الحركات التي تحسّن الحل الحالي.

هذه نقطة مهمة يجب ذكرها عند عرض المشروع: الخوارزميتان تضمنان **حدًا أدنى
محليًا**، ولا تضمنان الحل الأمثل العالمي.

---

## 4. جوار التبديل المشترك

### 4.1 التعريف

إذا كان المسار:

```python
route = (1, 2, 3, 4, 5)
```

فإن الجار الناتج عن تبديل الموضعين 0 و1 هو:

```python
neighbor = (2, 1, 3, 4, 5)
```

المدينتان تتبادلان الموضعين فقط، وكل المدن تبقى موجودة مرة واحدة.

### 4.2 ترتيب التوليد

لكي تكون النتائج قابلة لإعادة الإنتاج، يُولَّد الجوار بترتيب ثابت:

```text
for i from 0 to route_length - 1:
    for j from i + 1 to route_length - 1:
        swap positions i and j
```

أي:

- `i = 0` مع `j = 1, 2, 3, ...`
- ثم `i = 1` مع `j = 2, 3, ...`
- وهكذا.

هذا الترتيب مهم لأنه يحدد:

- أي جار يُقيَّم أولًا.
- أي جار يُقبل أولًا في First Improvement.
- أي جار يُختار عند تساوي المسافات في Best Improvement.

### 4.3 عدد الجيران

عدد أزواج المواضع المختلفة في مسار طوله $n$ هو:

$$
\binom{n}{2} = \frac{n(n-1)}{2}
$$

للمسار الحقيقي الذي يحتوي 19 مدينة:

$$
\binom{19}{2} = \frac{19 \times 18}{2} = 171
$$

إذن كل مسار داخلي حقيقي له **171 جارًا فريدًا**.

### 4.4 لماذا كل الجيران فريدون؟

لأن المدن في المسار **معرّفات فريدة**، وتبديل موضعين مختلفين ينتج تبديلة
مختلفة. لا يمكن أن ينتج نفس الجار من زوجين مختلفين من المواضع.

### 4.5 الكود الكامل

```python
"""Deterministic swap neighborhood shared by the local search algorithms."""

from __future__ import annotations

from collections.abc import Iterator, Sequence


def swap_neighbors(route: Sequence[int]) -> Iterator[tuple[int, ...]]:
    """Yield every route obtained by swapping two different route positions.

    Neighbors are generated in a fixed order: ``i`` runs from left to right,
    and for each ``i``, ``j`` runs from ``i + 1`` to the end. For a route with
    ``n`` cities this yields exactly ``n * (n - 1) / 2`` unique neighbors.

    The original route is converted to a tuple once and is never modified.
    """
    route_tuple = tuple(route)

    for i in range(len(route_tuple)):
        for j in range(i + 1, len(route_tuple)):
            neighbor = list(route_tuple)
            neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
            yield tuple(neighbor)
```

### 4.6 شرح الكود

#### `route_tuple = tuple(route)`

- نأخذ نسخة ثابتة من المسار.
- إذا كان المدخل `tuple` بالفعل، فهذه العملية لا تضر.
- إذا كان `list`، فهي تنسخه إلى `tuple`.
- بعد ذلك لا نعدّل `route_tuple` أبدًا.

#### الحلقتان

```python
for i in range(len(route_tuple)):
    for j in range(i + 1, len(route_tuple)):
```

- `j` يبدأ دائمًا من `i + 1`، لذلك لا نبدّل موضعًا مع نفسه.
- كل زوج `(i, j)` يظهر مرة واحدة فقط.
- الترتيب ثابت ومفهوم.

#### إنشاء الجار

```python
neighbor = list(route_tuple)
neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
yield tuple(neighbor)
```

- ننسخ المسار إلى `list` لأن `tuple` غير قابل للتعديل.
- نبدّل القيمتين.
- نعيد `tuple` جديدًا.
- المسار الأصلي يبقى كما هو.

#### لماذا `yield`؟

لأننا لا نريد بناء 171 مسارًا في الذاكرة دفعة واحدة. الدالة تولّد جارًا واحدًا
في كل مرة، والخوارزمية تستهلكه مباشرة. هذا أبسط في الذاكرة وأوضح في التدفق.

### 4.7 أمثلة

```python
route = (1, 2, 3)

neighbors = list(swap_neighbors(route))
# [
#   (2, 1, 3),
#   (3, 2, 1),
#   (1, 3, 2),
# ]
```

لاحظ أن:

- الطول 3، وعدد الجيران $3 \times 2 / 2 = 3$.
- كل جار يختلف في موضعين فقط.
- الترتيب مطابق للحلقتين.

### 4.8 لماذا مساعد مشترك؟

لو كتبت كل خوارزمية توليد الجوار بنفسها:

- قد تختلف طريقة الترتيب بينهما.
- قد يظهر خطأ في إحداهما فقط.
- تصبح المقارنة غير عادلة.
- يتكرر الكود بلا داعٍ.

المساعد المشترك يضمن:

- نفس الجوار.
- نفس الترتيب.
- نفس الخصائص.
- مقارنة عادلة بين الاستراتيجيتين.

---

## 5. المسار الابتدائي والبذرة

### 5.1 إذا قدّم المستدعي مسارًا

```python
current_route = tuple(initial_route)
validate_route(current_route, cities)
```

الخطوات:

1. نحوّل المسار إلى `tuple` فورًا.
2. نتحقق منه باستخدام `validate_route()` من المرحلة الأولى.
3. لا نعدّل المسار الأصلي للمستدعي.

التحقق يرفض:

- الطول الخاطئ.
- التكرار.
- وجود الجزائر.
- المعرّفات المجهولة.
- الأنواع غير الصحيحة.

### 5.2 إذا لم يقدّم المستدعي مسارًا

```python
rng = random.Random(seed)
current_route = random_route(cities, rng)
```

- `random_route()` من المرحلة الأولى تولّد تبديلة صحيحة.
- `rng` محلي، فلا نغيّر `random` العالمية.
- نفس البذرة تعطي نفس المسار الابتدائي.
- إذا كانت البذرة `None`، يكون المسار غير حتمي.

### 5.3 معنى البذرة عند وجود مسار صريح

إذا قدّم المستدعي `initial_route`، فإن البذرة **لا تؤثر على مسار البحث**،
لأنه لا تُولَّد أي عشوائية. لكن البذرة تُخزَّن في `SearchResult.seed` كما
أُدخلت، للتوثيق.

هذا يعني:

```python
first = local_search(cities, matrix, initial_route=route, seed=1)
second = local_search(cities, matrix, initial_route=route, seed=2)
```

- `first.best_route == second.best_route`
- `first.best_distance == second.best_distance`
- `first.history == second.history`
- لكن `first.seed != second.seed`

هذا السلوك مغطى باختبارات مخصصة.

---

## 6. البحث المحلي — التحسين الأول

### 6.1 الفكرة

> افحص الجيران واحدًا واحدًا. أول جار أفضل من الحالي، اقبله فورًا وابدأ من جديد.

لا نكمل فحص بقية الجيران القدامى بعد القبول. هذا هو جوهر **First
Improvement**.

### 6.2 المخطط

```text
قيّم المسار الحالي
        |
ولّد الجيران
        |
افحص الجيران واحدًا واحدًا
        |
هل وجدت أول جار أفضل تمامًا؟
        |
   نعم -------- لا
    |            |
اقبله        تابع الفحص
    |            |
ابدأ من جديد   هل انتهى الجوار؟
                 |
             نعم → توقف
```

### 6.3 الخطوات بالتفصيل

1. حدّد المسار الابتدائي:
   - مسار صريح بعد التحقق منه.
   - أو مسار عشوائي من `random_route()`.
2. قيّم المسار الابتدائي. هذه **التقييم رقم 1**.
3. اجعل المسار الابتدائي هو `current_route`، واحسب `current_distance`.
4. ولّد جيران المسار الحالي بالترتيب الثابت.
5. لكل جار:
   - قيّمه باستخدام `route_distance()`.
   - زد عدد التقييمات.
   - إذا كانت مسافته **أصغر تمامًا** من مسافة المسار الحالي:
     - اقبله فورًا.
     - حدّث `current_route` و`current_distance`.
     - سجّل اللقطة.
     - اخرج من حلقة الجيران وابدأ من المسار الجديد.
   - إذا لم يكن أفضل:
     - سجّل اللقطة مع بقاء المسار الحالي.
     - تابع إلى الجار التالي.
6. إذا انتهى الجوار كله دون تحسن، توقف.
7. أعد `SearchResult`.

### 6.4 الكود الأساسي

```python
while True:
    improved = False

    for neighbor in swap_neighbors(current_route):
        neighbor_distance = route_distance(
            neighbor, cities, distance_matrix
        )
        evaluations += 1

        # First improvement: accept immediately and restart.
        if neighbor_distance < current_distance:
            current_route = neighbor
            current_distance = neighbor_distance
            improved = True

        progress = SearchProgress(
            evaluation=evaluations,
            current_route=current_route,
            current_distance=current_distance,
            best_route=current_route,
            best_distance=current_distance,
        )
        history.append(progress)

        if (
            progress_callback is not None
            and evaluations % progress_interval == 0
        ):
            progress_callback(progress)
            last_reported_evaluation = evaluations

        if improved:
            break

    if not improved:
        break
```

### 6.5 شرح الحلقة

#### `while True`

نستمر حتى نجد جوارًا كاملًا بلا تحسن. لا يوجد حد تكرارات مكتوب في الكود.

#### `improved = False`

في بداية كل جولة، نفترض عدم وجود تحسن.

#### `for neighbor in swap_neighbors(current_route)`

- نولّد جيران المسار الحالي.
- `swap_neighbors` يأخذ نسخة من المسار وقت الاستدعاء.
- حتى لو تغيّر `current_route` لاحقًا، المولّد الحالي يبقى على المسار القديم،
  لكننا نخرج منه فورًا عند التحسن.

#### `neighbor_distance = route_distance(...)`

- كل استدعاء هنا هو **تقييم موضوعي**.
- لا نستخدم حسابًا مختصرًا أو تقديريًا.
- الدالة تشمل العودة إلى الجزائر.

#### `if neighbor_distance < current_distance`

- المقارنة صارمة.
- المساواة لا تُقبل.
- إذا تحسن، نغيّر المسار الحالي فورًا.
- نضع `improved = True` لكي نخرج من الحلقة بعد تسجيل اللقطة.

#### حقلا `best_*` في اللقطة

- في First Improvement، المسار الحالي هو دائمًا أفضل مسار تم تقييمه.
- لذلك تسجّل اللقطة `current_route` و`current_distance` أيضًا في حقلي
  `best_route` و`best_distance`.
- لا تحتاج الخوارزمية إلى متغيرين محليين منفصلين باسم `best_route` و
  `best_distance`.

#### تسجيل اللقطة

- بعد كل تقييم، وليس بعد كل حركة مقبولة.
- `current_route` تعكس الحالة بعد معالجة التقييم.
- إذا كان الجار قد قُبل، فاللقطة تعرض المسار الجديد.
- إذا لم يُقبل، فاللقطة تعرض المسار القديم.

#### `if improved: break`

- هذا هو الفرق الجوهري عن Best Improvement.
- بمجرد قبول أول جار أفضل، نتوقف عن فحص بقية الجيران القدامى.
- ثم تعود الحلقة الخارجية لتبدأ من المسار الجديد.

#### `if not improved: break`

- إذا فحصنا الجوار كله ولم نجد تحسنًا، فهذا حد أدنى محلي.
- نتوقف.

### 6.6 مثال يدوي على مستطيل

لنستخدم 4 مدن:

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

المسار الابتدائي:

```python
route = (1, 3, 2)
```

المسار الكامل:

```text
Algiers → A → C → B → Algiers
   3    + 5 + 3 + 5 = 16 km
```

جيرانه بالترتيب:

| # | الجار | المسار الكامل | المسافة |
|---:|---|---|---:|
| 1 | `(3, 1, 2)` | Algiers → C → A → B → Algiers | 18 |
| 2 | `(2, 3, 1)` | Algiers → B → C → A → Algiers | 16 |
| 3 | `(1, 2, 3)` | Algiers → A → B → C → Algiers | 14 |

الخطوات:

1. التقييم 1: المسار `(1, 3, 2)` بمسافة 16.
2. الجار الأول 18: ليس أفضل، تابع.
3. الجار الثاني 16: مساوٍ، لا يُقبل، تابع.
4. الجار الثالث 14: أفضل تمامًا، اقبله فورًا.
5. أعد فحص جوار `(1, 2, 3)`.
6. كل جيرانه مسافاتها 18 أو 14 أو 16، لا يوجد أقل من 14.
7. توقف.

عدد التقييمات:

```text
1 (ابتدائي) + 3 (جوار أول) + 3 (جوار ثانٍ) = 7
```

النتيجة:

```text
best_route = (1, 2, 3)
best_distance = 14 km
```

لاحظ أن الجار الثاني كان مساويًا (16) ولم يُقبل؛ لأن الشرط **أصغر تمامًا**.

### 6.7 متى تتوقف الخوارزمية؟

تتوقف عندما تفحص **الجوار كاملًا** للمسار الحالي ولا تجد أي جار مسافته
أصغر تمامًا. عندها تكون عند حد أدنى محلي بالنسبة لجوار التبديل.

### 6.8 عدد التقييمات

عدد التقييمات = 1 (المسار الابتدائي) + عدد الجيران الذين فُحصوا فعليًا.

- لا نحسب الحركات المقبولة.
- لا نحسب الجيران الذين لم نصل إليهم بسبب الخروج المبكر.
- العدد يختلف حسب المسار الابتدائي وترتيب الجيران.

هذا مهم عند مقارنة منحنيات التقارب لاحقًا.

---

## 7. تسلق التلال — التحسين الأفضل

### 7.1 الفكرة

> افحص كل الجيران. احتفظ بالأفضل بينهم. لا تقبله إلا إذا كان أفضل تمامًا من
> الحالي. ثم أعد العملية من المسار الجديد.

هذا هو **Best Improvement** أو **Steepest Descent**.

### 7.2 المخطط

```text
قيّم المسار الحالي
        |
ولّد كل الجيران
        |
قيّم كل جار
        |
اختر الجار ذا أصغر مسافة
        |
هل هو أفضل تمامًا من الحالي؟
        |
   نعم -------- لا
    |            |
اقبله        توقف
    |
أعد من جديد
```

### 7.3 الخطوات بالتفصيل

1. حدّد المسار الابتدائي كما في البحث المحلي.
2. قيّمه. هذه **التقييم رقم 1**.
3. اجعل `current_route` و`best_route` هما المسار الابتدائي.
4. في كل جولة:
   - ولّد الجوار كاملًا.
   - قيّم **كل** جار.
   - تتبّع الجار ذا أصغر مسافة.
   - عند تساوي المسافات، احتفظ بأول جار ظهر في الترتيب.
   - بعد انتهاء الجوار:
     - إذا كان أفضل جار **أصغر تمامًا** من المسار الحالي، اقبله.
     - وإلا توقف.
5. أعد `SearchResult`.

### 7.4 الكود الأساسي

```python
while True:
    best_neighbor_route: tuple[int, ...] | None = None
    best_neighbor_distance = math.inf

    for neighbor in swap_neighbors(current_route):
        neighbor_distance = route_distance(
            neighbor, cities, distance_matrix
        )
        evaluations += 1

        # Strict comparison keeps the first of equally good neighbors.
        if neighbor_distance < best_neighbor_distance:
            best_neighbor_route = neighbor
            best_neighbor_distance = neighbor_distance

        if neighbor_distance < best_distance:
            best_route = neighbor
            best_distance = neighbor_distance

        progress = SearchProgress(
            evaluation=evaluations,
            current_route=current_route,
            current_distance=current_distance,
            best_route=best_route,
            best_distance=best_distance,
        )
        history.append(progress)

        if (
            progress_callback is not None
            and evaluations % progress_interval == 0
        ):
            progress_callback(progress)
            last_reported_evaluation = evaluations

    if (
        best_neighbor_route is None
        or best_neighbor_distance >= current_distance
    ):
        break

    current_route = best_neighbor_route
    current_distance = best_neighbor_distance
```

### 7.5 شرح الحلقة

#### `best_neighbor_route` و`best_neighbor_distance`

- في بداية كل جولة لا يوجد أفضل جار.
- `math.inf` تعني أن أول جار سيُقبل كأفضل جار مؤقتًا.

#### فحص الجوار كاملًا

- لا يوجد `break` داخل حلقة الجيران.
- كل الجيران تُقيَّم.
- هذا هو الفرق الأساسي عن First Improvement.

#### اختيار الأفضل

```python
if neighbor_distance < best_neighbor_distance:
    best_neighbor_route = neighbor
    best_neighbor_distance = neighbor_distance
```

- المقارنة صارمة.
- إذا تساوى جار جديد مع أفضل جار حالي، لا نستبدله.
- لذلك نختار **أول** جار في الترتيب عند تساوي المسافات.

#### تحديث `best_*` أثناء الفحص

```python
if neighbor_distance < best_distance:
    best_route = neighbor
    best_distance = neighbor_distance
```

- `current_route` يبقى المسار المقبول الحالي أثناء الفحص.
- لكن `best_route` يمكن أن يتحسن بمجرد تقييم جار أفضل.
- هذا مقصود: `best_route` تعني "أفضل حل تم تقييمه حتى الآن"، وليس
  "أفضل حل تم قبوله".

#### القرار بعد الفحص

```python
if (
    best_neighbor_route is None
    or best_neighbor_distance >= current_distance
):
    break
```

- إذا لم يوجد أي جار، توقف.
- إذا كان أفضل جار مساويًا أو أسوأ، توقف.
- لا نقبل المساواة.

#### قبول الحركة

```python
current_route = best_neighbor_route
current_distance = best_neighbor_distance
```

- يحدث **بعد** انتهاء الجوار.
- عندها فقط يصبح الجار الأفضل هو المسار الحالي.
- في اللقطات التالية يظهر `current_route` الجديد.

### 7.6 مثال مضاد يوضح الفرق

لنستخدم 5 مدن، ومسارًا ابتدائيًا:

```python
initial = (1, 2, 3, 4)
```

ولنفترض أن دالة تقييم مضبوطة تعطي:

| المسار | المسافة |
|---|---:|
| `(1, 2, 3, 4)` | 100 |
| `(2, 1, 3, 4)` — الجار الأول | 90 |
| `(3, 2, 1, 4)` — الجار الثاني | 80 |
| بقية الجيران | 500 |

الترتيب الفعلي للجيران:

```text
(2, 1, 3, 4)
(3, 2, 1, 4)
(4, 2, 3, 1)
(1, 3, 2, 4)
(1, 4, 3, 2)
(1, 2, 4, 3)
```

سلوك **Local Search**:

1. التقييم 1: 100.
2. الجار الأول: 90، أفضل تمامًا → اقبله فورًا.
3. لا يفحص الجار الثاني (80) ولا بقية الجيران القدامى.
4. يبدأ من `(2, 1, 3, 4)`.
5. يفحص جواره كاملًا (6 جيران) ولا يجد أفضل من 90.
6. يتوقف.
7. عدد التقييمات: $1 + 1 + 6 = 8$.

سلوك **Hill Climbing**:

1. التقييم 1: 100.
2. يقيّم الجار الأول: 90.
3. يقيّم الجار الثاني: 80.
4. يكمل بقية الجيران (500).
5. بعد اكتمال الجوار، best neighbor هو الثاني بمسافة 80.
6. يقبله.
7. يبدأ من `(3, 2, 1, 4)`.
8. يقيّم جواره كاملًا (6 جيران)، لا يجد أفضل من 80.
9. يتوقف.
10. عدد التقييمات: $1 + 6 + 6 = 13$.

هذا المثال يوضح:

- Local Search قد يقبل تحسنًا أصغر بسرعة.
- Hill Climbing ينفق تقييمات أكثر ليجد أفضل حركة متاحة.
- لا يوجد ضمان أن أيهما يعطي حلًا نهائيًا أفضل دائمًا؛ يعتمد على الحالة.

### 7.7 تساوي المسافات

إذا كان:

```text
الجار الأول = 80
الجار الثاني = 80
```

فإن `best_neighbor_distance` يبقى 80 عند الجار الأول، ولا يتغير عند الثاني،
لأن الشرط `<` وليس `<=`. لذلك يُختار الجار الأول.

هذا سلوك محدد ومغطى باختبار.

### 7.8 متى تتوقف الخوارزمية؟

تتوقف عندما تنتهي من فحص **الجوار كاملًا** ولا يكون أفضل جار أفضل تمامًا من
المسار الحالي. عندها تكون عند حد أدنى محلي بالنسبة لجوار التبديل.

### 7.9 عدد التقييمات

عدد التقييمات = 1 (المسار الابتدائي) + عدد الجيران الذين قُيِّموا.

بما أن Hill Climbing يقيّم الجوار كاملًا في كل جولة، فإن عدد تقييماته عادة
أكبر من Local Search. لكنه ليس قاعدة مطلقة؛ قد يحدث العكس في حالات معينة
حسب المسار الابتدائي وبنية البيانات.

---

## 8. مقارنة مباشرة بين الاستراتيجيتين

| الجانب | Local Search | Hill Climbing |
|---|---|---|
| الاستراتيجية | First Improvement | Best Improvement |
| تقييم الجيران | يتوقف عند أول جار أفضل | يقيّم الجوار كاملًا |
| الحركة المقبولة | أول جار أفضل في الترتيب | الجار ذو أصغر مسافة |
| التساوي | لا يُقبل | لا يُقبل؛ ويُختار أول جار عند تساوي أفضلية الجيران |
| العمل في الجولة | متغير، وقد يتوقف مبكرًا | دائمًا $n(n-1)/2$ جارًا |
| عدد التقييمات | عادة أقل | عادة أكثر |
| شرط التوقف | جوار كامل بلا تحسن | أفضل جار ليس أفضل تمامًا |
| النتيجة | حد أدنى محلي | حد أدنى محلي |

### 8.1 العلاقة الحقيقية بينهما

**تسلق التلال هو أحد أشكال البحث المحلي.** الفرق بينهما هنا ليس فرقًا في
العائلة، بل في **قاعدة اختيار الحركة**:

- First Improvement: أول تحسن.
- Best Improvement: أفضل تحسن.

المشروع يطلب تسجيل الخوارزميتين كمدخلين منفصلين، لذلك ننفذهما باستراتيجيتين
مختلفتين، ونشرح العلاقة بصدق بدلًا من تقديمهما كعائلتين منفصلتين تمامًا.

### 8.2 لماذا هذا الفصل مفيد؟

- يجعل سلوك كل خوارزمية واضحًا وقابلًا للاختبار.
- يعطي منحنيات تقارب مختلفة للمقارنة.
- يوضح أثر قاعدة القبول على عدد التقييمات وجودة الحل.
- يبقي الكود تعليميًا وسهل الشرح.

---

## 9. عدّ التقييمات وسجل التقارب

### 9.1 ما هو التقييم الموضوعي؟

التقييم الموضوعي هو أي استدعاء لـ`route_distance()` لحساب مسافة مسار مرشح.

أمثلة:

- تقييم المسار الابتدائي: تقييم.
- تقييم جار: تقييم.
- إعادة تقييم مسار سبق تقييمه: تقييم أيضًا، لأننا نستدعي الدالة مرة أخرى.

### 9.2 القواعد

لكل خوارزمية:

1. المسار الابتدائي هو التقييم رقم 1.
2. كل جار يُقيَّم يضيف تقييمًا واحدًا.
3. `SearchResult.evaluations` يساوي مجموع التقييمات.
4. `history` يحتوي لقطة واحدة لكل تقييم.
5. لا نستخدم عدد الحركات المقبولة كعدد تقييمات.
6. أرقام التقييمات تبدأ من 1 وتكون متتالية.

### 9.3 معنى `current` و`best`

- `current_route` / `current_distance`: الحل الذي **قبله** الخوارزم حاليًا.
- `best_route` / `best_distance`: أفضل حل **تم تقييمه** حتى الآن.

في Local Search:

- عند قبول جار، يتحدث الاثنان معًا.
- عمليًا `current == best` دائمًا.
- لذلك يستخدم التنفيذ `current_route` و`current_distance` مصدرًا وحيدًا
  للحقيقة، ثم يمررهما أيضًا إلى حقلي `best_*` في اللقطة والنتيجة.

في Hill Climbing:

- أثناء فحص الجوار، `current` يبقى المسار القديم.
- `best` قد يتحدث بمجرد تقييم جار أفضل.
- بعد انتهاء الجوار وقبول الحركة، يصبح `current` هو الجار الأفضل.
- عند التوقف، `current == best`.

### 9.4 اللقطة بعد كل تقييم

بعد كل استدعاء لـ`route_distance()`:

- ننشئ `SearchProgress`.
- نضع رقم التقييم.
- نضع المسار الحالي ومسافته.
- نضع أفضل مسار ومسافته.
- نضيف اللقطة إلى `history`.
- نستدعي callback إن حان وقته.

هذا يعني أن `history` قد تحتوي لقطات كثيرة لا تمثل حركات مقبولة، وهذا
مقصود: رسم التقارب يحتاج نقطة لكل تقييم، وليس فقط نقاط التحسن.

### 9.5 الرسم المستقبلي

الرسم المطلوب لاحقًا:

```text
X = [snapshot.evaluation for snapshot in result.history]
Y = [snapshot.best_distance for snapshot in result.history]
```

- المحور الأفقي: عدد المسارات المقيّمة.
- المحور العمودي: أفضل مسافة حتى الآن بالكيلومتر.

هذه البيانات جاهزة الآن دون أي تعديل على الخوارزميات.

### 9.6 ضمانات

- أفضل مسافة لا تزيد أبدًا.
- كل مسار محفوظ هو `tuple` غير قابل للتعديل.
- آخر لقطة تطابق `SearchResult`.
- المسار النهائي صحيح.
- المسافة النهائية تشمل العودة إلى الجزائر.
- عند التوقف، المسار الحالي والمسار الأفضل متطابقان.

---

## 10. التقدم وcallbacks

### 10.1 المعاملات

كل خوارزمية تقبل:

```python
progress_interval=1,
progress_callback=None,
```

- `progress_interval`: كل كم تقييم يُستدعى callback.
- `progress_callback`: دالة اختيارية تستقبل `SearchProgress`.

### 10.2 التحقق

`progress_interval` يجب أن يكون عددًا صحيحًا موجبًا.

القيم المرفوضة:

- `0`
- الأعداد السالبة
- `2.5`
- النصوص
- `None`
- `True`

### 10.3 التجميع

مثال:

```python
result = local_search(
    cities,
    distance_matrix,
    initial_route=route,
    progress_interval=100,
    progress_callback=show_progress,
)
```

سيُستدعى callback عند التقييمات:

```text
100, 200, 300, ...
```

### 10.4 ضمان التقييم الأخير

عدد التقييمات في هذه الخوارزميات **غير معروف مسبقًا**، لأنه يعتمد على
البيانات والمسار الابتدائي. لذلك لا يمكن استخدام نفس شرط Random Search
المعتمد على `max_iterations`.

الحل المستخدم:

1. أثناء البحث، يُستدعى callback عند كل مضاعف للفاصل.
2. بعد انتهاء البحث، إذا لم يكن التقييم الأخير قد أُرسل، يُرسل مرة واحدة.
3. إذا كان التقييم الأخير من مضاعفات الفاصل، لا يُرسل مرة ثانية.

مثال:

| عدد التقييمات | الفاصل | التقييمات المرسلة |
|---:|---:|---|
| 7 | 1 | 1, 2, 3, 4, 5, 6, 7 |
| 7 | 2 | 2, 4, 6, 7 |
| 7 | 10 | 7 |
| 20 | 5 | 5, 10, 15, 20 |

هذا السلوك مغطى باختبارات للخوارزميتين.

### 10.5 الاستقلال عن الواجهة

- لا يوجد أي استيراد لـDash أو Plotly أو Streamlit.
- callback مجرد دالة Python عادية.
- يمكن تشغيل الخوارزمية من سكربت أو اختبار أو دفتر Jupyter.
- الواجهة المستقبلية ستستقبل التحديثات وتقرر كيفية عرضها.

### 10.6 استثناءات callback

إذا رفعت دالة callback استثناءً، فإنه ينتقل خارج الخوارزمية ويوقف البحث. هذا
نفس سلوك Random Search، ولا نخفي الأخطاء.

---

## 11. بنية النتائج المشتركة

لم نُنشئ بنية جديدة. أعدنا استخدام:

### `SearchProgress`

| الحقل | المعنى |
|---|---|
| `evaluation` | رقم التقييم، يبدأ من 1. |
| `current_route` | المسار المقبول حاليًا. |
| `current_distance` | مسافته. |
| `best_route` | أفضل مسار تم تقييمه حتى الآن. |
| `best_distance` | أفضل مسافة حتى الآن. |

### `SearchResult`

| الحقل | المعنى |
|---|---|
| `algorithm_name` | اسم الخوارزمية. |
| `best_route` | أفضل مسار نهائي. |
| `best_distance` | أفضل مسافة نهائية. |
| `evaluations` | عدد التقييمات. |
| `history` | كل لقطات التقدم. |
| `elapsed_seconds` | زمن التنفيذ. |
| `seed` | البذرة المستخدمة. |

### أسماء الخوارزميات

```text
"Local Search (First Improvement)"
"Hill Climbing (Best Improvement)"
```

هذه الأسماء ستظهر لاحقًا في جداول المقارنة والرسوم.

### لماذا لم نعدّل `results.py`؟

لأن الحقول الحالية كافية تمامًا:

- `current` و`best` موجودان.
- `history` موجود.
- `evaluations` موجود.
- `seed` و`elapsed_seconds` موجودان.

لا حاجة إلى تغيير البنية أو إضافة تجريدات جديدة.

---

## 12. هيكل المشروع بعد التحديث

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
│       └── results.py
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
│   └── test_route.py
├── pytest.ini
├── requirements.txt
├── README.md
├── README_AR.md
├── README_PHASE2A_AR.md
├── README_PHASE2B_AR.md
├── .gitignore
└── Projet3_2026_2027.pdf
```

### الملفات الجديدة

| الملف | الدور |
|---|---|
| `dztsp/algorithms/neighborhood.py` | توليد جوار التبديل المشترك. |
| `dztsp/algorithms/local_search.py` | البحث المحلي باستراتيجية First Improvement. |
| `dztsp/algorithms/hill_climbing.py` | تسلق التلال باستراتيجية Best Improvement. |
| `tests/test_neighborhood.py` | اختبارات الجوار. |
| `tests/test_local_search.py` | اختبارات البحث المحلي. |
| `tests/test_hill_climbing.py` | اختبارات تسلق التلال. |
| `README_PHASE2B_AR.md` | هذا الدليل. |

### الملفات المعدّلة

| الملف | التعديل |
|---|---|
| `dztsp/algorithms/__init__.py` | تصدير الخوارزميتين والمساعد. |
| `dztsp/__init__.py` | إضافة الأسماء إلى الواجهة العامة. |
| `README.md` | شرح الخوارزميتين والمقارنة وتحديث الشجرة والنطاق. |

### الملفات غير المعدّلة

- `dztsp/algorithms/results.py`
- `dztsp/algorithms/random_search.py`
- `dztsp/data_loader.py`
- `dztsp/distance.py`
- `dztsp/route.py`
- `data/algeria_20_cities_xy.csv`
- `requirements.txt`
- `pytest.ini`
- `scripts/verify_foundation.py`

---

## 13. شرح الملفات الجديدة

### 13.1 `neighborhood.py`

#### المسؤولية

توليد كل الجيران الناتجين عن تبديل موضعين مختلفين، بترتيب ثابت.

#### الواجهة

```python
swap_neighbors(route) -> Iterator[tuple[int, ...]]
```

#### الخصائص

- لا يعدّل المسار الأصلي.
- يعيد `tuple` لكل جار.
- العدد $n(n-1)/2$.
- الترتيب `(0,1), (0,2), ...`.
- لا يكرر الجيران.

#### لماذا مولد (generator)؟

لأن الخوارزمية تستهلك الجيران واحدًا واحدًا. لا حاجة لبناء قائمة كاملة،
خاصة في Hill Climbing حيث نفحص كل الجيران لكننا نستطيع معالجتها تدفقيًا.

### 13.2 `local_search.py`

#### التوقيع

```python
def local_search(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
```

#### الأجزاء

1. **التحقق** من `progress_interval`.
2. **اختيار المسار الابتدائي**:
   - صريح: تحويل إلى `tuple` ثم `validate_route`.
   - غير صريح: `random_route(cities, rng)`.
3. **التقييم الأول** وتسجيله.
4. **حلقة الجوار**:
   - تقييم جار.
   - قبول فوري عند أول تحسن.
   - تسجيل لقطة.
   - إرسال callback عند الحاجة.
   - الخروج من الحلقة عند التحسن.
5. **التوقف** عند جولة بلا تحسن.
6. **إرسال التقييم الأخير** إن لم يُرسل.
7. **إرجاع `SearchResult`**.

#### الدالة المساعدة

`_require_positive_integer()` تتحقق من:

- أن القيمة ليست `bool`.
- أنها `Integral`.
- أنها أكبر من صفر.

وتعيد `int(value)`.

### 13.3 `hill_climbing.py`

#### التوقيع

نفس توقيع `local_search` تقريبًا، مع اسم الخوارزمية المختلف.

#### الأجزاء

1. التحقق من `progress_interval`.
2. اختيار المسار الابتدائي.
3. التقييم الأول.
4. **حلقة الجوار الكامل**:
   - تقييم كل جار.
   - تتبع أفضل جار (أول واحد عند التساوي).
   - تحديث `best_route` أثناء الفحص.
   - تسجيل لقطة بعد كل تقييم.
   - إرسال callback عند الحاجة.
5. **بعد الفحص**:
   - قبول أفضل جار فقط إذا كان أفضل تمامًا.
   - وإلا التوقف.
6. إرسال التقييم الأخير إن لم يُرسل.
7. إرجاع `SearchResult`.

#### الفرق الجوهري

لا يوجد `break` داخل حلقة الجيران. القرار كله بعد اكتمال الجوار.

---

## 14. التصدير والاستيراد

### `dztsp/algorithms/__init__.py`

```python
"""Search algorithms and their shared result records."""

from .hill_climbing import hill_climbing
from .local_search import local_search
from .neighborhood import swap_neighbors
from .random_search import random_search
from .results import SearchProgress, SearchResult

__all__ = [
    "SearchProgress",
    "SearchResult",
    "hill_climbing",
    "local_search",
    "random_search",
    "swap_neighbors",
]
```

### `dztsp/__init__.py`

أضفنا:

```python
from .algorithms import (
    SearchProgress,
    SearchResult,
    hill_climbing,
    local_search,
    random_search,
    swap_neighbors,
)
```

وأضفنا الأسماء إلى `__all__`.

### الاستيراد المباشر

```python
from dztsp import hill_climbing, local_search, swap_neighbors
```

هذا هو الشكل المفضل في الأمثلة والاختبارات.

---

## 15. الاستخدام العملي من Python

### 15.1 تشغيل Local Search

```python
from dztsp import build_distance_matrix, expand_route, load_cities, local_search

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = local_search(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)
print(f"best distance: {result.best_distance:.3f} km")
print(f"evaluations: {result.evaluations}")

full_tour = expand_route(result.best_route, cities)
print(" -> ".join(city.name for city in full_tour))
```

### 15.2 تشغيل Hill Climbing

```python
from dztsp import build_distance_matrix, hill_climbing, load_cities

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = hill_climbing(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)
print(f"best distance: {result.best_distance:.3f} km")
print(f"evaluations: {result.evaluations}")
```

### 15.3 مقارنة عادلة بنفس المسار الابتدائي

```python
import random

from dztsp import (
    build_distance_matrix,
    hill_climbing,
    load_cities,
    local_search,
    random_route,
)

cities = load_cities()
distance_matrix = build_distance_matrix(cities)
route = random_route(cities, random.Random(2026))

local_result = local_search(
    cities,
    distance_matrix,
    initial_route=route,
)
hill_result = hill_climbing(
    cities,
    distance_matrix,
    initial_route=route,
)

print("Local:", local_result.evaluations, local_result.best_distance)
print("Hill :", hill_result.evaluations, hill_result.best_distance)
```

### 15.4 متابعة التقدم

```python
def show_progress(progress):
    print(
        progress.evaluation,
        f"current={progress.current_distance:.3f}",
        f"best={progress.best_distance:.3f}",
    )

result = local_search(
    cities,
    distance_matrix,
    seed=42,
    progress_interval=100,
    progress_callback=show_progress,
)
```

### 15.5 قراءة تاريخ التقارب

```python
evaluations = [snapshot.evaluation for snapshot in result.history]
best_distances = [snapshot.best_distance for snapshot in result.history]

assert all(
    earlier >= later
    for earlier, later in zip(best_distances, best_distances[1:])
)
```

هذه القوائم جاهزة لرسم Plotly لاحقًا.

### 15.6 إعادة الإنتاج

```python
first = local_search(cities, distance_matrix, seed=2026)
second = local_search(cities, distance_matrix, seed=2026)

assert first.best_route == second.best_route
assert first.best_distance == second.best_distance
assert first.history == second.history
```

نفس الشيء ينطبق على `hill_climbing`.

---

## 16. الاختبارات الآلية

### 16.1 البنية

- `tests/conftest.py` يوفر `cities` و`distance_matrix` للبيانات الحقيقية.
- كل ملف اختبار يعرّف بيانات صغيرة مناسبة.
- بعض الاختبارات تستخدم **مقيّمًا مضبوطًا** بدل المسافات الحقيقية.

### 16.2 توزيع الاختبارات

| الملف | العدد |
|---|---:|
| `tests/test_data_loader.py` | 16 |
| `tests/test_distance.py` | 12 |
| `tests/test_route.py` | 17 |
| `tests/test_random_search.py` | 27 |
| `tests/test_neighborhood.py` | **14** |
| `tests/test_local_search.py` | **29** |
| `tests/test_hill_climbing.py` | **31** |
| **المجموع** | **146** |

### 16.3 اختبارات الجوار

تتحقق من:

- عدد الجيران $n(n-1)/2$ لأحجام مختلفة، بما فيها 19.
- أن 19 مدينة تعطي 171 جارًا.
- أن كل الجيران فريدة.
- أن كل جار تبديلة صحيحة.
- أن موضعين بالضبط يتغيران.
- أن المسار الأصلي لا يتغير، سواء كان `tuple` أو `list`.
- أن الترتيب حتمي.

### 16.4 اختبارات Local Search

تتحقق من:

- تقييم المسار الابتدائي أولًا.
- قبول أول جار أفضل.
- عدم فحص بقية الجيران القدامى بعد القبول.
- إعادة البدء من المسار الجديد.
- التوقف عند عدم وجود تحسن.
- رفض المسار الابتدائي غير الصالح.
- صحة المسار النهائي.
- تضمين العودة إلى الجزائر.
- عدم زيادة أفضل مسافة.
- تطابق المسار الحالي مع الأفضل في كل لقطة.
- وجود لقطة لكل تقييم.
- تطابق آخر لقطة مع النتيجة.
- عمل callbacks والتقييم الأخير مرة واحدة.
- إعادة الإنتاج بنفس البذرة.
- استقلال البحث عن البذرة عند وجود مسار صريح.
- عدم تعديل المسار الذي يقدمه المستدعي.
- العمل دون callback.
- عدم تغيير الحالة العشوائية العامة.
- اختبار شامل على البيانات الحقيقية.

### 16.5 اختبارات Hill Climbing

تتحقق من:

- تقييم المسار الابتدائي.
- تقييم الجوار كاملًا قبل القبول.
- اختيار أصغر جار وليس أول جار أفضل.
- إعادة العملية من المسار الجديد.
- التوقف عند عدم وجود تحسن.
- عدم قبول الجيران المتساوين.
- اختيار أول جار عند تساوي أفضل مسافة.
- رفض المسار الابتدائي غير الصالح.
- صحة المسار النهائي.
- تضمين العودة إلى الجزائر.
- عدم زيادة أفضل مسافة.
- وجود لقطة لكل تقييم.
- تطابق آخر لقطة مع النتيجة.
- عمل callbacks والتقييم الأخير مرة واحدة.
- إعادة الإنتاج بنفس البذرة.
- العمل دون callback.
- اختبار شامل على البيانات الحقيقية.

### 16.6 المقيّم المضبوط في الاختبارات

في بعض الاختبارات نستبدل `route_distance` مؤقتًا بدالة تعيد مسافات محددة
لكل مسار. هذا يسمح ببناء حالة يكون فيها:

- الجار الأول أفضل.
- الجار الثاني أفضل من الأول.
- بقية الجيران أسوأ.

فيتضح الفرق بين:

- Local Search: يقبل الأول ويتوقف عن الفحص.
- Hill Climbing: يكمل ويختار الثاني.

هذا ليس تلاعبًا بالخوارزمية؛ هو عزل سلوكها عن هندسة البيانات الحقيقية
لاختبار القرار بدقة.

### 16.7 الأوامر والنتائج

```bash
.venv/bin/python -m pytest
```

النتيجة:

```text
146 passed in 0.87s
```

ولتشغيل اختبارات المرحلة فقط:

```bash
.venv/bin/python -m pytest \
  tests/test_neighborhood.py \
  tests/test_local_search.py \
  tests/test_hill_climbing.py
```

النتيجة:

```text
74 passed
```

### 16.8 التحقق من المرحلة الأولى

```bash
.venv/bin/python scripts/verify_foundation.py
```

النتيجة ما زالت:

```text
All foundation checks passed.
```

---

## 17. نتائج التشغيل والعرض

### 17.1 المسار الابتدائي المشترك

```python
initial_route = (6, 3, 1, 2, 14, 5, 12, 8, 18, 7, 9, 13, 10, 16, 15, 19, 17, 11, 4)
```

هذا المسار ناتج عن `random_route(cities, random.Random(2026))`.

المسافة الابتدائية:

```text
8111.927906 km
```

### 17.2 Local Search

```text
algorithm_name  = Local Search (First Improvement)
evaluations     = 1304
best_distance   = 3273.791610 km
elapsed         = 0.200138 s
tour length     = 21 cities
starts at       = Algiers
ends at         = Algiers
```

المسار الكامل:

```text
Algiers -> Sidi Bel Abbès -> Tlemcen -> Tizi Ouzou -> Béjaïa
-> Bordj Bou Arréridj -> Sétif -> Batna -> Constantine -> Jijel
-> Skikda -> Annaba -> El Oued -> Biskra -> Médéa -> Chlef
-> Mostaganem -> Oran -> Mascara -> Blida -> Algiers
```

### 17.3 Hill Climbing

```text
algorithm_name  = Hill Climbing (Best Improvement)
evaluations     = 2737
best_distance   = 3189.567239 km
elapsed         = 0.395489 s
tour length     = 21 cities
starts at       = Algiers
ends at         = Algiers
```

المسار الكامل:

```text
Algiers -> Jijel -> Skikda -> Annaba -> Constantine -> Batna
-> Biskra -> El Oued -> Mascara -> Sidi Bel Abbès -> Tlemcen
-> Oran -> Bordj Bou Arréridj -> Sétif -> Béjaïa -> Tizi Ouzou
-> Médéa -> Mostaganem -> Chlef -> Blida -> Algiers
```

### 17.4 قراءة النتائج

- Hill Climbing استخدم تقييمات أكثر (**2737** مقابل **1304**).
- لكنه وصل إلى مسافة أقل في هذا المثال (**3189.57** مقابل **3273.79**).
- هذا **ليس ضمانًا عامًا**؛ قد يحدث العكس في حالة أخرى.
- كلا الحلين حد أدنى محلي بالنسبة لجوار التبديل.
- كلا الحلين يبدأ وينتهي بالجزائر.
- الزمن في هذه البيئة صغير، لكنه يختلف حسب الجهاز.

---

## 18. قرارات التصميم

### 18.1 إعادة استخدام الأساس

لم نعد كتابة:

- تحميل المدن.
- حساب المسافات.
- التحقق من المسارات.
- حساب طول الدورة.

استخدمنا:

- `random_route()`
- `route_distance()`
- `validate_route()`
- `City`
- `distance_matrix`

هذا يضمن الاتساق ويقلل الأخطاء.

### 18.2 مساعد جوار واحد

- لا تكرار.
- ترتيب موحد.
- مقارنة عادلة.
- اختبارات مركزة.

### 18.3 استراتيجيتان مختلفتان

- First Improvement: قبول فوري.
- Best Improvement: فحص كامل ثم اختيار الأفضل.

هذا يحقق متطلب المشروع بمدخلين واضحين.

### 18.4 التحسين الصارم

- `<` وليس `<=`.
- لا نقبل المساواة.
- عند تساوي أفضلية الجيران، نختار الأول.

### 18.5 الحفاظ على المسار الابتدائي

- تحويل إلى `tuple`.
- تحقق قبل الاستخدام.
- عدم تعديل مدخلات المستدعي.

### 18.6 مولّد عشوائي محلي

- `random.Random(seed)`.
- لا نغيّر الحالة العامة.
- إعادة إنتاج كاملة عند نفس المدخلات.

### 18.7 تاريخ كامل

- لقطة لكل تقييم.
- ليس فقط عند التحسن.
- مناسب لرسم التقارب الحقيقي.

### 18.8 callback اختياري

- لا يلزم لتشغيل الخوارزمية.
- لا يؤثر على القرارات.
- يضمن التقييم الأخير.
- مستقل عن الواجهة.

### 18.9 عدم تعديل بنية النتائج

- `SearchProgress` و`SearchResult` كافيان.
- لا حاجة إلى حقول جديدة.
- لا حاجة إلى إطار عمل آخر.

---

## 19. ملاحظات وحدود

### 19.1 حد أدنى محلي فقط

الخوارزميتان لا تضمنان الحل الأمثل العالمي. قد تكون هناك حلول أفضل في
مناطق أخرى من فضاء البحث.

### 19.2 حساسية المسار الابتدائي

نتيجة البحث المحلي تعتمد على:

- المسار الابتدائي.
- ترتيب الجيران.
- استراتيجية القبول.

مسار ابتدائي مختلف قد يؤدي إلى حد أدنى محلي مختلف.

### 19.3 عدد التقييمات

- Local Search: متغير، وقد يكون أقل.
- Hill Climbing: عادة أكبر بسبب الفحص الكامل.
- لا يوجد عدد ثابت مسبقًا.
- لا يوجد حد تكرارات مكتوب في الكود.

### 19.4 الذاكرة

- `history` تحتفظ بلقطة لكل تقييم.
- الذاكرة تزداد خطيًا مع عدد التقييمات.
- للبيانات الحالية والتقييمات الحالية، هذا مقبول.
- للملايين، قد نحتاج لاحقًا إلى تسجيل مضغوط أو متباعد.

### 19.5 الزمن

`elapsed_seconds` يشمل:

- توليد الجيران.
- حساب المسافات.
- إنشاء اللقطات.
- استدعاء callback.

لذلك هو زمن عملي، وليس زمن دالة المسافة وحدها.

### 19.6 استثناءات callback

تنتقل للمستدعي وتوقف البحث. هذا مقصود.

### 19.7 حالة المسار الحالي والأفضل في Local Search

في Local Search لا توجد حالة مستقلة للأفضل داخل التنفيذ: لأن الخوارزمية تقبل
حركة فقط عندما تكون أقصر تمامًا، يكون `current_route` دائمًا هو أفضل مسار.
لذلك تُملأ حقول `best_*` في السجل والنتيجة من القيم الحالية مباشرة.

### 19.8 لا مقارنة آلية بعد

لا توجد:

- جلسات مقارنة.
- جداول نتائج موحدة.
- رسوم Plotly.
- تصدير نتائج.
- واجهة تفاعلية.

هذه أمور المراحل القادمة.

---

## 20. العلاقة بالمراحل السابقة والخطوة القادمة

### 20.1 ما أخذته المرحلة 2B من Phase 1

| العنصر | الاستخدام |
|---|---|
| `City` | تمثيل المدن. |
| `load_cities()` | تحميل البيانات. |
| `build_distance_matrix()` | بناء المصفوفة. |
| `random_route()` | مسار ابتدائي عشوائي. |
| `route_distance()` | تقييم كل مسار. |
| `validate_route()` | التحقق من المسار الابتدائي. |
| `expand_route()` | عرض المسار الكامل. |

### 20.2 ما أخذته من Phase 2A

| العنصر | الاستخدام |
|---|---|
| `SearchProgress` | لقطة تقدم. |
| `SearchResult` | نتيجة نهائية. |
| نمط `seed` المحلي | إعادة الإنتاج. |
| نمط callbacks | تحديثات التقدم. |
| نمط عدّ التقييمات | تاريخ تقارب موحد. |

### 20.3 ما تضيفه المرحلة 2B

- جوار تبديل مشترك.
- بحث محلي.
- تسلق تلال.
- 74 اختبارًا جديدًا.
- مقارنة تعليمية بين First وBest Improvement.

### 20.4 الخطوة التالية

الخوارزميات المتبقية:

1. Simulated Annealing.
2. Tabu Search.
3. Genetic Algorithm.

ثم لاحقًا:

- واجهة Dash.
- رسوم Plotly.
- رسم التقارب.
- تحديث حي للمسار.
- جلسات مقارنة.

كل خوارزمية قادمة يجب أن:

- تستقبل `cities` و`distance_matrix`.
- تعمل على مسار من 19 معرّفًا.
- تستخدم `route_distance()`.
- تعيد `SearchResult`.
- تسجل `SearchProgress` لكل تقييم.
- تبقى مستقلة عن الواجهة.

---

## 21. مصطلحات مفيدة

| المصطلح | المعنى |
|---|---|
| Local Search | بحث محلي: تحسين حل بالانتقال إلى جوار أفضل. |
| Hill Climbing | تسلق التلال: استراتيجية بحث محلي. |
| First Improvement | قبول أول جار أفضل. |
| Best Improvement | فحص كل الجيران واختيار الأفضل. |
| Steepest Descent | اسم آخر لـBest Improvement. |
| Swap Neighborhood | جوار التبديل: تبديل موقعي مدينتين. |
| Local Minimum | حد أدنى محلي: لا يوجد جار أفضل. |
| Global Minimum | الحل الأمثل عالميًا. |
| Objective Evaluation | حساب مسافة مسار واحد. |
| Current Route | المسار المقبول حاليًا. |
| Best Route | أفضل مسار تم تقييمه. |
| Convergence History | سجل أفضل مسافة مع التقييمات. |
| Seed | بذرة إعادة الإنتاج. |
| Callback | دالة إشعار التقدم. |
| Batch | إرسال تحديثات مجمعة. |
| Strict Improvement | تحسن صارم: أقل تمامًا. |
| Immutable | غير قابل للتعديل. |

---

## 22. خلاصة المرحلة

أضافت المرحلة 2B:

- مساعد جوار تبديل مشتركًا وحتميًا.
- خوارزمية بحث محلي باستراتيجية First Improvement.
- خوارزمية تسلق تلال باستراتيجية Best Improvement.
- مسارًا ابتدائيًا صريحًا أو عشوائيًا قابلًا لإعادة الإنتاج.
- عدًّا دقيقًا لكل تقييم موضوعي.
- تاريخ تقارب كامل لقطة لكل تقييم.
- دعم callbacks مع ضمان التقييم الأخير.
- 74 اختبارًا جديدًا، ليصبح المجموع 146.
- توثيقًا إنجليزيًا وعربيًا.

الفرق الجوهري بين الخوارزميتين:

```text
Local Search:
    أول جار أفضل → اقبله فورًا → أعد من جديد

Hill Climbing:
    افحص كل الجيران → اختر الأفضل → اقبله إن كان أفضل تمامًا → أعد من جديد
```

كلتاهما تصلان إلى حد أدنى محلي بالنسبة لجوار التبديل، وليس بالضرورة إلى
الحل الأمثل العالمي. وهذا هو الأساس الذي ستُبنى عليه الخوارزميات الثلاث
المتبقية وواجهة العرض لاحقًا.

---

## روابط ذات صلة

- دليل المرحلة الأولى: [`README_AR.md`](README_AR.md)
- دليل البحث العشوائي: [`README_PHASE2A_AR.md`](README_PHASE2A_AR.md)
- التوثيق المختصر بالإنجليزية: [`README.md`](README.md)
- وصف المشروع الرسمي: `Projet3_2026_2027.pdf`
