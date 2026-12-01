# DzTSP — دليل المرحلة الأولى

## الأساس، هيكل البيانات، ومحرك تقييم المسارات

> هذا الملف شرح عربي مفصل للمرحلة الأولى من مشروع **DzTSP**.
> النسخة المختصرة بالإنجليزية موجودة في `README.md`.
>
> المرحلة الأولى تنفذ **الأساس المشترك فقط**: تحميل البيانات، حساب المسافات،
> تمثيل المسارات، والتحقق منها وتقييمها. أما الخوارزميات الستة وواجهة
> Dash/Plotly فلم تُنجز بعد.
>
> **تحديث المرحلة 2A:** تم تنفيذ أول خوارزمية، وهي البحث العشوائي.
> راجع [`README_PHASE2A_AR.md`](README_PHASE2A_AR.md) للشرح المفصل.
>
> **تحديث المرحلة 5:** تم تنفيذ الخوارزمية الجينية. راجع
> [`README_PHASE5_AR.md`](README_PHASE5_AR.md) للشرح المفصل.

---

## المحتويات

1. نظرة عامة على المشروع
2. ما تم إنجازه في المرحلة الأولى
3. المسار المقترح لفهم المشروع
4. هيكل المشروع ودور كل مجلد وملف
5. تدفق البيانات بين الملفات
6. البيانات وطريقة قراءتها
7. شرح `dztsp/data_loader.py`
8. شرح `dztsp/distance.py`
9. شرح `dztsp/route.py`
10. شرح `dztsp/__init__.py`
11. سكربت التحقق `scripts/verify_foundation.py`
12. الاختبارات الآلية
13. التثبيت والتشغيل
14. نتائج التحقق الحالية
15. قرارات التصميم المهمة
16. ملاحظات وحدود المرحلة
17. ما تبقى للمرحلة الثانية
18. مصطلحات مفيدة

---

## 1. نظرة عامة على المشروع

**DzTSP** مشروع جامعي لدراسة وحل مشكلة **بائع متجول** (Traveling Salesman
Problem — TSP) باستخدام **20 مدينة جزائرية**.

المطلوب هو إيجاد مسار مغلق:

- يبدأ من **الجزائر العاصمة** (`Algiers`).
- يزور كل مدينة أخرى **مرة واحدة فقط**.
- يعود إلى الجزائر العاصمة.
- يكون مجموع المسافات فيه صغيرًا قدر الإمكان.

في المراحل القادمة ستتم مقارنة ست خوارزميات استكشافية:

1. البحث العشوائي (Random Search)
2. البحث المحلي (Local Search)
3. تسلق التلال (Hill Climbing)
4. Simulated Annealing
5. Tabu Search
6. الخوارزمية الجينية (Genetic Algorithm)

أما المرحلة الحالية فهي **الأساس الذي ستستخدمه كل هذه الخوارزميات لاحقًا**.

---

## 2. ما تم إنجازه في المرحلة الأولى

تم إنجاز العناصر التالية:

- [x] إنشاء هيكل مشروع Python واضح.
- [x] تحميل ملف CSV الحقيقي مع التحقق من صحته.
- [x] تمثيل كل مدينة بكائن `City` يحتوي على معرّف واسم وإحداثيات.
- [x] حساب المسافة الإقليدية باستخدام `x_km` و`y_km` فقط.
- [x] بناء مصفوفة مسافات `20 × 20` باستخدام NumPy.
- [x] تمثيل المسار كـ **تبديلة** (permutation) من 19 معرّفًا.
- [x] التحقق من صحة المسار ورفض المسارات غير الصحيحة.
- [x] توسيع المسار إلى مسار كامل يبدأ وينتهي بالجزائر.
- [x] حساب المسافة الكلية مع **الرجوع الإجباري** إلى الجزائر.
- [x] توليد مسار عشوائي صحيح مع دعم البذرة (seed) لإعادة النتائج.
- [x] كتابة 45 اختبارًا آليًا باستخدام pytest.
- [x] كتابة سكربت تحقق شامل.
- [x] توثيق المشروع.

**لم يتم إنجاز** أي خوارزمية بحث، ولا واجهة رسومية، ولا رسوم Plotly، ولا
نظام مقارنة. هذه أمور تخص المراحل القادمة.

---

## 3. المسار المقترح لفهم المشروع

من الأسهل قراءة المشروع بالترتيب التالي:

1. **افهم البيانات أولًا**: افتح `data/algeria_20_cities_xy.csv` وانظر إلى
   الأعمدة والمدن.
2. **اقرأ `data_loader.py`**: كيف تتحول أسطر CSV إلى كائنات `City`.
3. **اقرأ `distance.py`**: كيف تُحسب المسافة بين مدينتين، وكيف تُبنى المصفوفة.
4. **اقرأ `route.py`**: كيف نمثل مسارًا، وكيف نتحقق منه ونحسب طوله.
5. **اقرأ الاختبارات**: كل اختبار يوضح سلوكًا متوقعًا من الكود.
6. **شغّل سكربت التحقق**: لترى النتيجة النهائية على البيانات الحقيقية.

هذا الترتيب ينتقل من **البيانات** إلى **الحسابات** ثم إلى **المسار** ثم
إلى **التحقق**.

---

## 4. هيكل المشروع ودور كل مجلد وملف

```text
DzTSP/
├── data/
│   └── algeria_20_cities_xy.csv
├── dztsp/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── distance.py
│   └── route.py
├── scripts/
│   └── verify_foundation.py
├── tests/
│   ├── conftest.py
│   ├── test_data_loader.py
│   ├── test_distance.py
│   └── test_route.py
├── pytest.ini
├── requirements.txt
├── README.md
├── README_AR.md
├── .gitignore
└── Projet3_2026_2027.pdf
```

### دور المجلدات

| المسار | الدور |
|---|---|
| `data/` | يحتوي على البيانات الخام. ملف CSV هو **المصدر الوحيد للحقيقة**، ولا تُكتب فيه إحداثيات يدويًا داخل الكود. |
| `dztsp/` | الحزمة الأساسية القابلة للاستيراد. تحتوي على منطق البيانات والمسافات والمسارات. |
| `scripts/` | سكربتات تشغيل مساعدة، وليست جزءًا من منطق المكتبة. هنا يوجد سكربت التحقق. |
| `tests/` | الاختبارات الآلية التي تتحقق من صحة كل جزء. |
| `.venv/` | البيئة الافتراضية المحلية (غير موجودة في المستودع، ويتم تجاهلها في `.gitignore`). |

### دور الملفات

| الملف | الدور |
|---|---|
| `data/algeria_20_cities_xy.csv` | بيانات المدن العشرين: الأسماء، خطوط الطول والعرض، والإحداثيات المسقطة. |
| `dztsp/__init__.py` | يجمع أهم الدوال في واجهة استيراد واحدة لتسهيل استخدامها لاحقًا. |
| `dztsp/data_loader.py` | قراءة CSV والتحقق منه وإنشاء قائمة `City`. |
| `dztsp/distance.py` | حساب المسافة الإقليدية وبناء مصفوفة المسافات. |
| `dztsp/route.py` | تمثيل المسار، التحقق منه، توسيعه، حساب طوله، وتوليد مسار عشوائي. |
| `scripts/verify_foundation.py` | فحص شامل من البداية إلى النهاية على البيانات الحقيقية. |
| `tests/conftest.py` | تجهيز بيانات مشتركة للاختبارات: قائمة المدن والمصفوفة. |
| `tests/test_data_loader.py` | اختبارات تحميل البيانات وحالات الأخطاء. |
| `tests/test_distance.py` | اختبارات المسافات والمصفوفة. |
| `tests/test_route.py` | اختبارات المسارات والتحقق والتقييم والتوليد العشوائي. |
| `pytest.ini` | إعدادات pytest، ومنها إضافة جذر المشروع إلى مسار الاستيراد. |
| `requirements.txt` | الاعتماديات المطلوبة: NumPy وPandas وpytest. |
| `README.md` | التوثيق المختصر بالإنجليزية. |
| `README_AR.md` | هذا الشرح العربي المفصل. |
| `.gitignore` | تجاهل البيئة الافتراضية وملفات الكاش والملفات المؤقتة. |
| `Projet3_2026_2027.pdf` | وصف المشروع الرسمي كما ورد من الأستاذ. |

---

## 5. تدفق البيانات بين الملفات

التسلسل الأساسي في المشروع هو:

```text
data/algeria_20_cities_xy.csv
            │
            │  load_cities()
            ▼
      list[City]
            │
            ├──────────────► build_distance_matrix()
            │                        │
            │                        ▼
            │                  matrix (20 × 20)
            │                        │
            ├──────────────► random_route()
            │                        │
            │                        ▼
            │                  route (19 IDs)
            │                        │
            │                        ├──► validate_route()
            │                        ├──► expand_route()
            │                        │       └──► 21 City
            │                        │
            └────────────────────────┴──► route_distance(route, cities, matrix)
                                             │
                                             ▼
                                      المسافة الكلية (km)
```

### القراءة الصحيحة للتدفق

1. `load_cities()` تُنفذ **مرة واحدة** عند بدء التشغيل.
2. `build_distance_matrix(cities)` تُنفذ **مرة واحدة** وتُعاد المصفوفة لكل
   الخوارزميات.
3. كل خوارزمية لاحقًا ستنشئ مسارات، ثم تستدعي `route_distance()` أو
   `expand_route()`.
4. لا يجب إعادة حساب المسافات الإقليدية داخل حلقة البحث في كل مرة؛ المصفوفة
   الجاهزة تكفي.

---

## 6. البيانات وطريقة قراءتها

### 6.1 أعمدة ملف CSV

الملف الفعلي يحتوي على الأعمدة التالية:

```text
city,lat,lon,x_km,y_km
```

| العمود | المعنى | الاستخدام |
|---|---|---|
| `city` | اسم المدينة | يُحفظ كما هو، بما في ذلك الحروف المشكولة والمركبة. |
| `lat` | خط العرض | يُحفظ للعرض فقط، ولا يدخل في حساب المسافة. |
| `lon` | خط الطول | يُحفظ للعرض فقط، ولا يدخل في حساب المسافة. |
| `x_km` | الإحداثي المسقط الأفقي بالكيلومتر | يُستخدم في حساب المسافة. |
| `y_km` | الإحداثي المسقط العمودي بالكيلومتر | يُستخدم في حساب المسافة. |

> وصف المشروع الأصلي يذكر `latitude` و`longitude`، لكن ملف CSV الفعلي
> يستخدم `lat` و`lon`. الكود يتعامل مع الأسماء الفعلية الموجودة في الملف.

### 6.2 قاعدة الإحداثيات

**كل حسابات المسافة تستخدم `x_km` و`y_km` فقط.**

لا نستخدم:

- صيغة Haversine.
- مسافات الطرق الحقيقية.
- خرائط الإنترنت.
- واجهات برمجة خارجية.
- تطبيع الإحداثيات أو تغييرها.

السبب أن المشروع يعرّف المدن على مستوى رياضي ثنائي الأبعاد، والملف يزودنا
بالإحداثيات المسقطة المطلوبة.

### 6.3 ترتيب المدن والمعرّفات الثابتة

ترتيب الصفوف في CSV هو مصدر المعرّفات. أول صف بيانات يأخذ المعرّف `0`،
والثاني `1`، وهكذا.

| ID | المدينة | ID | المدينة |
|---:|---|---:|---|
| 0 | Algiers | 10 | Jijel |
| 1 | Oran | 11 | Skikda |
| 2 | Constantine | 12 | Tizi Ouzou |
| 3 | Annaba | 13 | Biskra |
| 4 | Blida | 14 | Mostaganem |
| 5 | Batna | 15 | Chlef |
| 6 | Sétif | 16 | Bordj Bou Arréridj |
| 7 | Béjaïa | 17 | Mascara |
| 8 | Tlemcen | 18 | El Oued |
| 9 | Sidi Bel Abbès | 19 | Médéa |

هذا الترتيب مهم:

- يجعل المعرّفات متسقة مع فهارس المصفوفة.
- يجعل النتائج قابلة لإعادة الإنتاج.
- يمنع الاعتماد على قائمة مدن مكتوبة يدويًا داخل الكود.

إذا تم تغيير ترتيب الصفوف في CSV، ستتغير المعرّفات. لذلك يجب التعامل مع
الملف نفسه كعقد ثابت للمشروع.

---

## 7. شرح `dztsp/data_loader.py`

### 7.1 المسؤولية

هذا الملف مسؤول عن:

1. قراءة ملف CSV.
2. التأكد من وجود الأعمدة المطلوبة.
3. التأكد من عدد المدن.
4. تحويل القيم النصية إلى أرقام.
5. رفض القيم الناقصة أو غير الصحيحة.
6. إنشاء كائنات `City` بمعرّفات ثابتة.
7. التأكد من وجود مدينة `Algiers` واحدة فقط.

### 7.2 تمثيل المدينة: `City`

```python
@dataclass(frozen=True)
class City:
    id: int
    name: str
    lat: float
    lon: float
    x_km: float
    y_km: float
```

شرح الحقول:

- `id`: المعرّف الرقمي الثابت، ويُستخدم كفهرس في المصفوفة.
- `name`: اسم المدينة كما ورد في CSV.
- `lat` و`lon`: خط العرض وخط الطول، محفوظان للعرض أو الخرائط لاحقًا.
- `x_km` و`y_km`: الإحداثيات المسقطة المستخدمة في الحساب.

استخدام `frozen=True` يجعل كائن المدينة غير قابل للتعديل بعد إنشائه. هذا
مفيد لأن معرّف المدينة وإحداثياتها يجب أن تبقى ثابتة أثناء البحث.

### 7.3 الثوابت المهمة

```python
DEFAULT_CSV_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "algeria_20_cities_xy.csv"
)

REQUIRED_COLUMNS = ("city", "lat", "lon", "x_km", "y_km")
EXPECTED_CITY_COUNT = 20
ALGIERS_NAME = "Algiers"
```

- `DEFAULT_CSV_PATH`: يحدد مسار الملف بالنسبة لمكان الحزمة، وبالتالي يعمل
  المشروع من أي مجلد تشغيل.
- `REQUIRED_COLUMNS`: الأعمدة التي لا يمكن أن يغيب أي منها.
- `EXPECTED_CITY_COUNT`: العدد المطلوب هو 20.
- `ALGIERS_NAME`: الاسم المرجعي لمدينة البداية والنهاية.

### 7.4 الخطوات التفصيلية لـ `load_cities()`

#### الخطوة 1: تحديد المسار والتحقق من وجود الملف

```python
path = Path(csv_path) if csv_path is not None else DEFAULT_CSV_PATH

if not path.is_file():
    raise FileNotFoundError(f"City dataset not found: {path}")
```

إذا لم يوجد الملف، يظهر خطأ واضح بدلًا من إنشاء بيانات وهمية.

#### الخطوة 2: قراءة كل الحقول كنصوص

```python
frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
```

لماذا نقرأ كنصوص أولًا؟

- للحفاظ على أسماء المدن كما هي، بما فيها `é` و`ï` و`è`.
- لتمييز القيمة الفارغة عن القيمة الرقمية.
- لإظهار رقم السطر الحقيقي عند حدوث خطأ في التحويل.

#### الخطوة 3: التحقق من الأعمدة المطلوبة

```python
missing_columns = [
    column for column in REQUIRED_COLUMNS if column not in frame.columns
]
```

إذا كان هناك عمود ناقص، يتوقف التحميل ويذكر اسم العمود المفقود.

#### الخطوة 4: التحقق من عدد المدن

```python
if len(frame) != EXPECTED_CITY_COUNT:
    raise ValueError(...)
```

يجب أن يكون عدد صفوف البيانات 20 بالضبط.

#### الخطوة 5: معالجة كل صف

لكل صف:

1. يُحسب رقم السطر الحقيقي:

   ```python
   row_number = int(row_index) + 2
   ```

   السبب أن السطر الأول هو رأس الجدول، والترقيم يبدأ من 1.

2. يُقرأ الاسم ويُتحقق من أنه غير فارغ.
3. يُتحقق من عدم تكرار الاسم.
4. تُحوَّل الحقول الرقمية إلى `float`.
5. تُرفض القيم غير المنتهية مثل `NaN` و`Infinity`.
6. تُتحقق حدود خط العرض وخط الطول.
7. يُنشأ كائن `City` بمعرّف يساوي عدد المدن المُضافة حتى الآن:

   ```python
   cities.append(
       City(
           id=len(cities),
           name=name,
           lat=lat,
           lon=lon,
           x_km=x_km,
           y_km=y_km,
       )
   )
   ```

   هذا يضمن أن المعرّفات هي `0, 1, 2, ...` بلا فجوات.

#### الخطوة 6: التحقق من وجود Algiers مرة واحدة

```python
algiers_count = sum(city.name == ALGIERS_NAME for city in cities)
if algiers_count != 1:
    raise ValueError(...)
```

وجود أكثر من مدينة بهذا الاسم، أو عدم وجودها، يعتبر خطأ.

### 7.5 الدالة المساعدة `_parse_number()`

هذه دالة داخلية (اسمها يبدأ بشرطة سفلية) ووظيفتها تحويل نص إلى رقم عشري
آمن:

```python
def _parse_number(value: object, column: str, path: Path, row_number: int) -> float:
    text = str(value).strip()

    if not text:
        raise ValueError(...)

    try:
        number = float(text)
    except ValueError as error:
        raise ValueError(...) from error

    if not math.isfinite(number):
        raise ValueError(...)

    return number
```

الحالات التي ترفضها:

| الحالة | مثال | النتيجة |
|---|---|---|
| قيمة فارغة | `,,` | `ValueError` |
| قيمة غير رقمية | `not-a-number` | `ValueError` |
| قيمة غير منتهية | `nan` أو `inf` | `ValueError` |
| قيمة رقمية صحيحة | `353.019` | تُقبل |

### 7.6 أمثلة على أخطاء التحميل

- ملف غير موجود:

  ```text
  FileNotFoundError: City dataset not found: ...
  ```

- عمود ناقص:

  ```text
  ValueError: ... missing required column(s): x_km. ...
  ```

- عدد مدن خاطئ:

  ```text
  ValueError: ... expected exactly 20 cities, found 19.
  ```

- اسم مكرر:

  ```text
  ValueError: ... duplicate city name 'Oran'.
  ```

- قيمة إحداثي ناقصة:

  ```text
  ValueError: ... missing value for 'x_km'.
  ```

- قيمة غير رقمية:

  ```text
  ValueError: ... invalid numeric value 'abc' for 'x_km'.
  ```

- خط عرض خارج المجال:

  ```text
  ValueError: ... latitude 91.0 is outside [-90, 90].
  ```

### 7.7 ملاحظات على هذا الملف

- الأعمدة الإضافية في CSV لا تُرفض؛ الشرط هو وجود الأعمدة المطلوبة.
- أسماء المدن تُحفظ كما هي؛ لا تُحذف المسافات من بدايتها أو نهايتها.
- التحقق من خط العرض وخط الطول يزيد المتانة، لكنه لا يدخل في دالة الهدف.
- الملف لا يعتمد على قائمة مدن مكتوبة داخل الكود؛ CSV هو المصدر.

---

## 8. شرح `dztsp/distance.py`

### 8.1 المسؤولية

هذا الملف مسؤول عن:

1. حساب المسافة الإقليدية بين مدينتين.
2. بناء مصفوفة المسافات الكاملة `N × N`.
3. ضمان أن المصفوفة متماثلة وقطرها صفر.

### 8.2 صيغة المسافة

المسافة الإقليدية بين مدينتين $A$ و$B$ هي:

$$
d(A,B) = \sqrt{(x_A - x_B)^2 + (y_A - y_B)^2}
$$

وتُحسب بالكيلومتر لأن `x_km` و`y_km` بالكيلومتر.

### 8.3 الدالة `euclidean_distance()`

```python
def euclidean_distance(city_a: City, city_b: City) -> float:
    return math.hypot(city_a.x_km - city_b.x_km, city_a.y_km - city_b.y_km)
```

- المدخلات: كائنا `City`.
- المخرجات: مسافة `float` بالكيلومتر.
- `math.hypot()` تحسب الجذر التربيعي لمجموع مربعي الفرقين، وهي أدق وأكثر
  أمانًا من كتابة الصيغة يدويًا.
- لا يُستخدم `lat` أو `lon` إطلاقًا.

مثال مرجعي من البيانات:

```text
Algiers ↔ Oran ≈ 353.0199548 km
```

هذه القيمة مستخدمة في الاختبارات للتأكد من صحة الحساب على البيانات الحقيقية.

### 8.4 بناء المصفوفة `build_distance_matrix()`

```python
def build_distance_matrix(cities: Sequence[City]) -> np.ndarray:
    size = len(cities)
    cities_by_id = {city.id: city for city in cities}

    if len(cities_by_id) != size or set(cities_by_id) != set(range(size)):
        raise ValueError("City IDs must be unique and contiguous starting at 0.")

    matrix = np.zeros((size, size), dtype=float)

    for i in range(size):
        for j in range(i + 1, size):
            distance = euclidean_distance(cities_by_id[i], cities_by_id[j])
            matrix[i, j] = distance
            matrix[j, i] = distance

    return matrix
```

الخطوات:

1. `size` هو عدد المدن.
2. يتم إنشاء قاموس يربط كل معرّف بكائن المدينة.
3. يُتحقق أن المعرّفات هي `0..N-1` بلا تكرار أو فجوات.
4. تُنشأ مصفوفة أصفار من الحجم `N × N`.
5. تُحسب المسافات في المثلث العلوي فقط.
6. تُنسخ كل قيمة إلى الموقع المقابل في المثلث السفلي.
7. يبقى القطر صفرًا لأن المسافة من المدينة إلى نفسها صفر.

### 8.5 شكل المصفوفة

```text
        j=0      j=1      j=2
i=0     0       d(0,1)   d(0,2)
i=1   d(1,0)      0      d(1,2)
i=2   d(2,0)   d(2,1)      0
```

وبما أن:

$$
d(i,j) = d(j,i)
$$

فإن المصفوفة متماثلة:

```text
matrix[i, j] == matrix[j, i]
```

### 8.6 لماذا نبني المصفوفة مرة واحدة؟

الخوارزميات الستة ستقيّم آلاف أو ملايين المسارات. حساب الجذر التربيعي في كل
مرة سيكون مضيعة للوقت. المصفوفة تحول كل مسافة بين مدينتين إلى عملية قراءة
بسيطة:

```python
distance = matrix[city_a.id, city_b.id]
```

لذلك:

- تُبنى المصفوفة مرة واحدة بعد تحميل المدن.
- تُمرر إلى دوال تقييم المسارات.
- لا تُعاد حساب المسافات الإقليدية داخل حلقات البحث.

### 8.7 ملاحظة عن القيم الصحيحة

المصفوفة تحتوي على قيم منتهية وغير سالبة عندما تكون إحداثيات المدن صحيحة.
هذا مضمون لأن `load_cities()` يرفض `NaN` و`Infinity` والقيم غير الرقمية.

أما إذا أنشأ شخص كائن `City` يدويًا بإحداثيات غير صحيحة، فإن
`build_distance_matrix()` لا يعيد التحقق من الإحداثيات. هذا افتراض تصميمي:
المصدر الطبيعي للمدن هو `load_cities()`.

---

## 9. شرح `dztsp/route.py`

### 9.1 المسؤولية

هذا الملف مسؤول عن:

1. تعريف تمثيل المسار.
2. التحقق من أن المسار تبديلة صحيحة.
3. توسيع المسار إلى قائمة مدن كاملة.
4. حساب المسافة الكلية للمسار المغلق.
5. توليد مسار عشوائي صحيح.

### 9.2 قرار التصميم الأهم: الجزائر خارج المسار الداخلي

المسار الداخلي لا يحتوي على الجزائر العاصمة. يحتوي فقط على **19 معرّفًا**
للمدن الأخرى:

```python
route = (city_id_1, city_id_2, ..., city_id_19)
```

المسار الكامل يُفهم هكذا:

```text
Algiers
  → city_id_1
  → city_id_2
  → ...
  → city_id_19
  → Algiers
```

مثال توضيحي:

```python
route = (1, 6, 2, 3, ...)   # 19 معرّفًا فقط
```

المسار الكامل:

```text
(0, 1, 6, 2, 3, ..., 0)
```

حيث `0` هو معرّف الجزائر.

#### لماذا هذا القرار؟

- يمنع ظهور الجزائر في منتصف المسار **بنيويًا**.
- يجعل الجزائر ثابتة في البداية والنهاية.
- يقلل عدد الاحتمالات من `20!` إلى `19!`.
- يبسط التحقق: أي ظهور للمعرّف `0` داخل المسار يعتبر خطأ.

> `19!` عدد ضخم جدًا (حوالي $1.216 \times 10^{17}$)، وهذا يوضح لماذا
> نحتاج إلى خوارزميات استكشافية بدلًا من التجريب الكامل.

### 9.3 الدالة `algiers_city()`

```python
def algiers_city(cities: Sequence[City]) -> City:
    matches = [city for city in cities if city.name == ALGIERS_NAME]
    if len(matches) != 1:
        raise ValueError(...)
    return matches[0]
```

- المدخلات: قائمة المدن.
- المخرجات: كائن المدينة `Algiers`.
- ترفض الوضع الذي لا توجد فيه مدينة بهذا الاسم أو توجد أكثر من واحدة.

### 9.4 الدالة `non_algiers_ids()`

```python
def non_algiers_ids(cities: Sequence[City]) -> tuple[int, ...]:
    start_id = algiers_city(cities).id
    return tuple(city.id for city in cities if city.id != start_id)
```

- المدخلات: قائمة المدن.
- المخرجات: 19 معرّفًا (في البيانات الحقيقية) لكل المدن ما عدا الجزائر.
- الترتيب يتبع ترتيب البيانات الأصلي.

هذه الدالة مهمة لأنها تحدد مجموعة المعرّفات المسموح بها في المسار.

### 9.5 الدالة `validate_route()`

هذه الدالة ترفع `ValueError` إذا كان المسار غير صحيح. ترتيب الفحوصات هو:

1. **نوع المعرّفات**: يجب أن تكون أعدادًا صحيحة، وليس نصوصًا أو كسورًا.
2. **الطول**: يجب أن يساوي عدد المدن غير الجزائرية (19 في البيانات الحقيقية).
3. **عدم وجود الجزائر**: المعرّف `0` ممنوع داخل المسار.
4. **عدم التكرار**: كل معرّف يظهر مرة واحدة فقط.
5. **عدم وجود معرّفات مجهولة**: كل معرّف يجب أن يكون ضمن المدن المعروفة.
6. **عدم وجود مدن ناقصة**: يجب أن تظهر كل المدن المطلوبة.

مثال مسار صحيح:

```python
route = non_algiers_ids(cities)
validate_route(route, cities)   # لا يرفع خطأ
```

أمثلة مسارات مرفوضة:

| الحالة | مثال | سبب الرفض |
|---|---|---|
| طول خاطئ | 18 معرّفًا | يجب أن يكون 19 |
| تكرار | `(1, 1, 2, ...)` | المعرّف `1` مكرر |
| وجود الجزائر | `(0, 1, 2, ...)` | الجزائر ثابتة في الطرفين |
| معرّف مجهول | `(999, 1, 2, ...)` | `999` ليس مدينة |
| نوع خاطئ | `(1, 2, "x")` | يجب أن تكون المعرّفات أعدادًا صحيحة |

ملاحظة: فحص «المدن الناقصة» يكون عمليًا غير قابل للوصول بعد نجاح فحوصات
الطول والتكرار والمعرّفات المجهولة، لكنه يبقى فحصًا دفاعيًا واضحًا.

### 9.6 الدالة `expand_route()`

```python
def expand_route(route: Sequence[int], cities: Sequence[City]) -> list[City]:
    validate_route(route, cities)
    cities_by_id = {city.id: city for city in cities}
    start = algiers_city(cities)
    return [start, *(cities_by_id[city_id] for city_id in route), start]
```

- المدخلات: مسار داخلي وقائمة المدن.
- المخرجات: قائمة كائنات `City` طولها 21 في البيانات الحقيقية.
- العنصر الأول والأخير هو الجزائر.
- العناصر الوسطى هي المدن بالترتيب المطلوب.

هذه الدالة ستكون مفيدة جدًا في واجهة العرض لاحقًا، لأنها تعطي إحداثيات
`x_km` و`y_km` لكل نقطة في المسار الكامل.

مثال صغير:

```python
# أربع مدن: 0 = Algiers، 1 = A، 2 = B، 3 = C
expanded = expand_route((1, 2, 3), small_cities)
# الناتج: [Algiers, A, B, C, Algiers]
```

### 9.7 الدالة `route_distance()`

هذه الدالة تحسب طول المسار المغلق كاملًا:

$$
D(R) = d(A, C_1) + \sum_{i=1}^{18} d(C_i, C_{i+1}) + d(C_{19}, A)
$$

حيث $A$ هي الجزائر.

الكود الأساسي:

```python
start_id = algiers_city(cities).id
tour = (start_id, *route, start_id)
return float(
    sum(matrix[tour[i], tour[i + 1]] for i in range(len(tour) - 1))
)
```

الخطوات:

1. التحقق من أن المسار صحيح.
2. التأكد من أن شكل المصفوفة يطابق عدد المدن.
3. إضافة الجزائر في بداية ونهاية المسار.
4. جمع المسافات بين كل مدينتين متتاليتين.
5. إرجاع المجموع كـ `float`.

مثال يدوي صغير:

```text
Algiers (0,0)
  → A (3,0)   = 3 km
  → B (3,4)   = 4 km
  → C (0,4)   = 3 km
  → Algiers   = 4 km
```

المجموع:

```text
3 + 4 + 3 + 4 = 14 km
```

لاحظ أن **الرجوع إلى الجزائر** جزء أساسي من الحساب، وليس خطوة اختيارية.

### 9.8 الدالة `random_route()`

```python
def random_route(
    cities: Sequence[City],
    rng: random.Random | None = None,
) -> tuple[int, ...]:
    ids = list(non_algiers_ids(cities))
    generator = rng if rng is not None else random.Random()
    generator.shuffle(ids)
    return tuple(ids)
```

- المدخلات: قائمة المدن، ومولّد أرقام عشوائية اختياري.
- المخرجات: تبديلة صحيحة من 19 معرّفًا.
- لا تحتوي على الجزائر.
- يمكن الحصول على نتائج قابلة للإعادة باستخدام بذرة ثابتة:

```python
import random

route_a = random_route(cities, random.Random(2026))
route_b = random_route(cities, random.Random(2026))

assert route_a == route_b
```

هذه الدالة ليست خوارزمية **Random Search**. هي مجرد أداة لتوليد مسار
ابتدائي صحيح. خوارزمية البحث العشوائي ستُبنى في مرحلة لاحقة فوق هذه الأداة.

### 9.9 ملخص واجهة `route.py`

| الدالة | المدخلات | المخرجات | الغرض |
|---|---|---|---|
| `algiers_city` | مدن | `City` | إيجاد الجزائر |
| `non_algiers_ids` | مدن | `tuple[int, ...]` | المعرّفات المسموح بها |
| `validate_route` | مسار + مدن | `None` أو خطأ | التحقق من الصحة |
| `expand_route` | مسار + مدن | `list[City]` | المسار الكامل للعرض |
| `route_distance` | مسار + مدن + مصفوفة | `float` | طول الدورة المغلقة |
| `random_route` | مدن + RNG | `tuple[int, ...]` | مسار عشوائي صحيح |

---

## 10. شرح `dztsp/__init__.py`

هذا الملف لا يحتوي على منطق جديد، بل يجمع الواجهة العامة للحزمة:

```python
from .data_loader import ALGIERS_NAME, City, load_cities
from .distance import build_distance_matrix, euclidean_distance
from .route import (
    algiers_city,
    expand_route,
    non_algiers_ids,
    random_route,
    route_distance,
    validate_route,
)
```

الفائدة أنه يمكن الاستيراد بسهولة:

```python
from dztsp import (
    load_cities,
    build_distance_matrix,
    non_algiers_ids,
    random_route,
    route_distance,
    expand_route,
)
```

بدلًا من استيراد كل دالة من ملفها الداخلي. هذا يجعل واجهة المشروع أكثر
استقرارًا للخوارزميات والواجهة في المراحل القادمة.

### مثال استخدام كامل

```python
import random

from dztsp import (
    load_cities,
    build_distance_matrix,
    random_route,
    route_distance,
    expand_route,
)

cities = load_cities()
matrix = build_distance_matrix(cities)

route = random_route(cities, random.Random(42))
distance = route_distance(route, cities, matrix)
full_tour = expand_route(route, cities)

print(len(route))                 # 19
print(matrix.shape)               # (20, 20)
print(round(distance, 3), "km")
print(full_tour[0].name)          # Algiers
print(full_tour[-1].name)         # Algiers
```

---

## 11. سكربت التحقق `scripts/verify_foundation.py`

هذا السكربت يفحص المرحلة الأولى من البداية إلى النهاية. وهو مخصص للتشغيل
المباشر، وليس للاستيراد.

### ما الذي يتحقق منه؟

1. تحميل 20 مدينة.
2. وجود Algiers مرة واحدة.
3. أن المعرّفات هي `0..19`.
4. أن المصفوفة `20 × 20`.
5. أن المصفوفة متماثلة.
6. أن قطر المصفوفة صفر.
7. أن كل القيم منتهية وغير سالبة.
8. أن مسافة Algiers–Oran تطابق المرجع `353.0199548 km`.
9. توليد مسار عشوائي ببذرة ثابتة.
10. التحقق من أن المسار صحيح.
11. أن المسار الكامل يبدأ وينتهي بالجزائر.
12. أن طول المسار المحسوب بالمصفوفة يطابق مجموع أطوال الأضلاع.
13. أن الرجوع إلى الجزائر محسوب فعلًا.

### التشغيل

```bash
.venv/bin/python scripts/verify_foundation.py
```

أو بعد تفعيل البيئة:

```bash
python scripts/verify_foundation.py
```

### النتيجة الحالية

```text
DzTSP - Phase 1 foundation verification
==============================================
Dataset: .../data/algeria_20_cities_xy.csv
Cities loaded: 20
Start city: Algiers (ID 0)
Non-Algiers cities in route: 19
Distance matrix: 20 x 20, symmetric, zero diagonal
Algiers-Oran distance: 353.0199548 km (reference 353.0199548 km)
Random route (seed 2026):
  Algiers -> Sétif -> Annaba -> ... -> Blida -> Algiers
Closed-tour distance: 8111.928 km (return leg to Algiers: 37.351 km)

All foundation checks passed.
```

---

## 12. الاختبارات الآلية

### 12.1 لماذا نستخدم الاختبارات؟

الاختبارات ليست مجرد تكرار للكود. كل اختبار يتحقق من نتيجة متوقعة أو من
رفض حالة غير صحيحة. أمثلة على قيم مستقلة:

- مسافة مثلث `3-4-5` يجب أن تكون `5.0`.
- مسار المستطيل يجب أن يكون `14.0 km`.
- مسافة Algiers–Oran يجب أن تكون قريبة من `353.0199548 km`.
- مجموع المسافات يجب أن يطابق جمعًا مستقلًا من الإحداثيات.

### 12.2 تجهيزات الاختبارات

في `tests/conftest.py`:

```python
@pytest.fixture(scope="session")
def cities():
    return load_cities()

@pytest.fixture(scope="session")
def distance_matrix(cities):
    return build_distance_matrix(cities)
```

- `cities` تُحمّل مرة واحدة لكل جلسة الاختبار.
- `distance_matrix` تُبنى مرة واحدة وتُعاد استخدامها.
- هذا يطبق مبدأ «ابنِ المصفوفة مرة واحدة».

### 12.3 توزيع الاختبارات

| الملف | عدد الاختبارات | التركيز |
|---|---:|---|
| `tests/test_data_loader.py` | 16 | التحميل والتحقق والأخطاء |
| `tests/test_distance.py` | 12 | المسافات والمصفوفة |
| `tests/test_route.py` | 17 | المسارات والتقييم والتوليد |
| **المجموع** | **45** | |

### 12.4 أهم اختبارات البيانات

- `test_loads_exactly_twenty_cities`
- `test_ids_follow_the_original_row_order`
- `test_algiers_is_present_exactly_once`
- `test_loaded_values_match_the_csv_rows_exactly`
- `test_accented_city_names_are_preserved`
- `test_missing_required_columns_are_rejected`
- `test_wrong_city_count_is_rejected`
- `test_duplicate_city_names_are_rejected`
- `test_missing_algiers_is_rejected`
- `test_missing_coordinate_is_rejected`
- `test_non_numeric_coordinate_is_rejected`
- `test_out_of_range_latitude_is_rejected`

### 12.5 أهم اختبارات المسافة

- `test_distance_from_a_city_to_itself_is_zero`
- `test_distance_is_symmetric`
- `test_manual_three_four_five_distance`
- `test_distance_matrix_has_shape_twenty_by_twenty`
- `test_distance_matrix_diagonal_is_zero`
- `test_distance_matrix_is_symmetric`
- `test_distance_matrix_values_are_finite_and_non_negative`
- `test_matrix_matches_pairwise_euclidean_distances`
- `test_algiers_oran_reference_distance`
- `test_reference_distance_is_consistent_with_coordinates`
- `test_non_contiguous_city_ids_are_rejected`
- `test_empty_city_list_is_rejected`

### 12.6 أهم اختبارات المسار

- `test_valid_route_contains_every_non_algiers_city_once`
- `test_route_with_wrong_length_is_rejected`
- `test_route_with_duplicate_city_is_rejected`
- `test_route_containing_algiers_is_rejected`
- `test_route_with_unknown_city_id_is_rejected`
- `test_route_with_non_integer_id_is_rejected`
- `test_expanded_tour_starts_and_ends_at_algiers`
- `test_expanded_real_tour_has_algiers_at_both_ends`
- `test_route_distance_matches_hand_calculated_rectangle`
- `test_route_distance_includes_the_return_to_algiers`
- `test_real_route_distance_matches_independent_coordinate_sum`
- `test_random_route_is_a_valid_permutation`
- `test_random_route_is_reproducible_with_the_same_seed`
- `test_random_route_without_a_seed_is_still_valid`
- `test_random_route_expands_to_a_closed_tour`

### 12.7 تشغيل الاختبارات

```bash
.venv/bin/python -m pytest
```

أو:

```bash
.venv/bin/pytest
```

النتيجة الحالية:

```text
45 passed in 0.22s
```

---

## 13. التثبيت والتشغيل

### المتطلبات

- Python 3.10 أو أحدث.
- NumPy.
- Pandas.
- pytest.

### الطريقة العادية

```bash
cd /home/haroune-dev/Desktop/DzTSP

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt

python scripts/verify_foundation.py
python -m pytest
```

### طريقة بديلة باستخدام `uv`

استُخدمت هذه الطريقة في البيئة الحالية لأن تثبيت Python النظامي لم يوفر
`ensurepip`:

```bash
cd /home/haroune-dev/Desktop/DzTSP

uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt

.venv/bin/python scripts/verify_foundation.py
.venv/bin/python -m pytest
```

### الاعتماديات المثبتة

```text
numpy>=1.26
pandas>=2.1
pytest>=8.0
```

بيئة التحقق الحالية:

```text
Python 3.10.22
numpy 2.2.6
pandas 2.3.3
pytest 9.2.0
```

---

## 14. نتائج التحقق الحالية

آخر تشغيل ناجح:

| الفحص | النتيجة |
|---|---|
| عدد المدن | 20 |
| مدينة Algiers | واحدة، ID = 0 |
| عدد المدن غير الجزائرية | 19 |
| شكل مصفوفة المسافات | `(20, 20)` |
| تماثل المصفوفة | نعم |
| قطر المصفوفة | أصفار |
| مسافة Algiers–Oran | `353.0199548 km` |
| مسار عشوائي ببذرة 2026 | صحيح ومغلق |
| المسافة الكلية للمسار | `8111.928 km` |
| مسافة الرجوع إلى الجزائر | `37.351 km` |
| اختبارات pytest | **45 ناجحًا، 0 فاشل** |

---

## 15. قرارات التصميم المهمة

### 15.1 CSV هو المصدر الوحيد للبيانات

لا توجد قائمة مدن أو إحداثيات مكتوبة يدويًا داخل `dztsp/`. هذا يمنع
الاختلاف بين الكود والبيانات، ويجعل تحديث البيانات ممكنًا من مكان واحد.

### 15.2 المعرّفات من ترتيب الصفوف

المعرّف `0` للصف الأول، و`1` للثاني، وهكذا. هذا يجعل:

- ترتيب المدن ثابتًا.
- فهارس المصفوفة واضحة.
- النتائج قابلة لإعادة الإنتاج.
- الجزائر صاحبة المعرّف `0` في البيانات الحالية.

### 15.3 الإحداثيات المستخدمة

- `x_km` و`y_km` للحساب.
- `lat` و`lon` للعرض فقط.

هذا الفصل مهم: لا نخلط بين الإحداثيات الجغرافية والإحداثيات المسقطة.

### 15.4 المصفوفة تُبنى مرة واحدة

الخوارزميات القادمة ستستقبل المصفوفة جاهزة. هذا يقلل الحساب ويجعل الكود
أبسط وأسرع.

### 15.5 الجزائر خارج المسار الداخلي

هذا هو القرار التصميمي الأهم في `route.py`:

- يمنع ظهور الجزائر في المنتصف.
- يثبت البداية والنهاية.
- يبسط التحقق والتقييم.
- يقلل فضاء البحث إلى تبديلات المدن الـ19 الأخرى.

### 15.6 التحقق الدفاعي

`validate_route()` و`route_distance()` يتحققان من المدخلات بدلًا من افتراض
صحتها. هذا يسهل اكتشاف الأخطاء مبكرًا، وخاصة عند كتابة الخوارزميات لاحقًا.

### 15.7 فصل المنطق عن الواجهة

لا يوجد أي كود لواجهة Dash أو Plotly في هذه المرحلة. الخوارزميات والواجهة
ستستخدمان نفس دوال النواة دون إعادة كتابة منطق البيانات أو المسارات.

---

## 16. ملاحظات وحدود المرحلة

### ملاحظات غير معطلة

1. `validate_route()` يحتوي على فحص صريح للمدن الناقصة، لكنه غير قابل
   للوصول عمليًا بعد نجاح فحوصات الطول والتكرار والمعرّفات المجهولة. وجوده
   لا يضر، وهو فحص دفاعي واضح.
2. `build_distance_matrix()` يفترض أن إحداثيات المدن صالحة ومنتهية، لأن
   `load_cities()` هو المصدر الطبيعي للمدن. لا يعيد فحص `NaN` أو `Infinity`
   إذا أُنشئت مدينة يدويًا.
3. لا توجد اختبارات مخصصة لكل حالة حدّية مثل `NaN` أو `inf` أو خط طول خارج
   المجال، لكن الكود المشترك يعالجها. الاختبارات الحالية تغطي المتطلبات
   الأساسية للمرحلة.

### ما لا يشمله المشروع الآن

- لا خوارزميات البحث الستة.
- لا واجهة Dash.
- لا رسوم Plotly.
- لا تحديث حي للمسار.
- لا رسم التقارب.
- لا جلسات مقارنة.
- لا قياس زمن تنفيذ الخوارزميات.

---

## 17. ما تبقى للمرحلة الثانية

المرحلة الثانية ستبدأ باستخدام النواة الحالية لتنفيذ الخوارزميات الستة:

1. البحث العشوائي.
2. البحث المحلي.
3. تسلق التلال.
4. Simulated Annealing.
5. Tabu Search.
6. الخوارزمية الجينية.

كل خوارزمية يجب أن:

- تستقبل `cities` و`distance_matrix` الجاهزين.
- تعمل على تمثيل المسار الداخلي (19 معرّفًا).
- تستخدم `route_distance()` أو حساب الفروق بكفاءة.
- تعيد أفضل مسار وأفضل مسافة.
- تبقى مستقلة عن واجهة العرض.

الواجهة الرسومية وDash/Plotly تأتي في مرحلة لاحقة، وستستخدم
`expand_route()` وبيانات `City` لعرض المسار.

---

## 18. مصطلحات مفيدة

| المصطلح | المعنى |
|---|---|
| TSP | مشكلة بائع متجول: زيارة كل المدن مرة واحدة والعودة إلى البداية بأقل تكلفة. |
| Permutation | تبديلة: ترتيب لجميع العناصر بحيث يظهر كل عنصر مرة واحدة. |
| Objective function | دالة الهدف: القيمة التي نحاول تصغيرها، وهي هنا المسافة الكلية. |
| Distance matrix | مصفوفة تحتوي على المسافة بين كل زوج من المدن. |
| Closed tour | دورة مغلقة: تبدأ وتنتهي في نفس المدينة. |
| Seed | بذرة عشوائية تجعل النتائج قابلة للإعادة عند استخدام نفس المولد. |
| Metaheuristic | خوارزمية استكشافية تقارب حلًا جيدًا دون ضمان الحل الأمثل دائمًا. |
| Projected coordinates | إحداثيات مسقطة على مستوى ثنائي الأبعاد، وهنا `x_km` و`y_km`. |

---

## خلاصة المرحلة

المرحلة الأولى أنشأت أساسًا واضحًا وقابلًا للاختبار:

- البيانات تُقرأ من CSV وتُفحص بدقة.
- المدينة لها معرّف ثابت وإحداثيات واضحة.
- المسافة تُحسب من `x_km` و`y_km` فقط.
- المصفوفة تُبنى مرة واحدة وتُعاد استخدامها.
- المسار يمثل تبديلة من 19 معرّفًا، والجزائر ثابتة في الطرفين.
- التحقق يمنع المسارات غير الصحيحة.
- المسافة الكلية تشمل الرجوع إلى الجزائر.
- التوليد العشوائي يدعم البذرة.
- 45 اختبارًا ناجحًا وسكربت تحقق شامل.

هذه النواة جاهزة لتستقبل الخوارزميات الستة في المرحلة الثانية دون إعادة
كتابة منطق البيانات أو المسافات أو المسارات.
