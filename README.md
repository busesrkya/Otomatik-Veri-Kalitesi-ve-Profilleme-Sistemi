# Otomatik Veri Kalitesi ve Profilleme Sistemi

**Automated Data Quality & Profiling System**

[Türkçe](#türkçe) · [English](#english) · [Ekran Görüntüleri / Screenshots](#ekran-görüntüleri--screenshots) · [Doğrulanmış Örnek Sonuç](#doğrulanmış-örnek-sonuç)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![SQL Server](https://img.shields.io/badge/SQL_Server-CC2927?style=flat-square) ![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

CSV dosyalarındaki eksik, hatalı, tekrarlanan ve potansiyel aykırı kayıtları otomatik tespit eden bir veri kalitesi ve profilleme uygulaması geliştirdim. Sonuçlar SQL Server'da saklanarak geçmiş analizlerle karşılaştırılıyor; Streamlit arayüzü üzerinden kalite skoru ve sorunlar görselleştiriliyor. Mevcut sürüm kural tabanlı kontroller ve istatistiksel yöntemler kullanır, makine öğrenmesi içermez.

This application profiles CSV datasets, detects missing, invalid, duplicate and potentially anomalous records, and visualizes data quality scores. SQL Server maintains historical analyses for comparison, while Streamlit provides the reporting interface. The current version uses rule-based checks and statistical methods, not machine learning.

---

## Analiz akışı / Analysis workflow

```mermaid
flowchart TD
    A["CSV dataset / Veri seti"]:::input --> B["pandas profiling / Profilleme"]:::process
    B --> C["Rules + IQR analysis / Kural ve aykırı değer analizi"]:::process
    C --> D["Completeness · Validity · Uniqueness"]:::process
    D --> E["Explainable quality score / Kalite skoru"]:::result
    E --> F["SQL Server history / Analiz geçmişi"]:::store
    F --> G["Streamlit report / Rapor ve trend"]:::result

    classDef input fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e,stroke-width:1.5px
    classDef process fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e,stroke-width:1.5px
    classDef result fill:#dcfce7,stroke:#15803d,color:#14532d,stroke-width:1.5px
    classDef store fill:#fef3c7,stroke:#b45309,color:#78350f,stroke-width:1.5px
```

> CSV yükleme ekranı ve kalıcı kayıt işlemi ayrı çalışır; analiz geçmişi komut satırı ile kaydedilir. / Dashboard upload and persistent storage are separate; the command-line analysis writes history to SQL Server.

## Ekran Görüntüleri / Screenshots

### CSV analizi / CSV analysis

![CSV analysis dashboard](docs/screenshots/dashboard-csv-analysis.png)

*Veri kalite skorları ve tespit edilen sorunlar / Quality scores and detected issues.*

### SQL Server kalite geçmişi / SQL Server quality history

![SQL Server quality history](docs/screenshots/dashboard-sql-history.png)

*Geçmiş analizlerin karşılaştırılması / Historical comparison of analysis results.*

---

# Türkçe

## Genel Bakış

Bu uygulama CSV formatındaki veri setlerini otomatik olarak inceler. Eksik değer, tekrar eden kayıt, geçersiz alan ve potansiyel aykırı değerleri tespit eder. Analiz sonuçları Microsoft SQL Server'a kaydedilir; böylece aynı veri setinin farklı zamanlardaki kalite skorları karşılaştırılabilir.

Proje özellikle Python, pandas, NumPy, SQL Server, doğrudan SQL sorguları, `pyodbc` ve Streamlit kullanımını göstermek amacıyla geliştirilmiştir. Machine Learning kullanılmaz.

## Çözdüğü Problem

Gerçek veri setlerinde eksik bilgiler, biçim hataları, mantıksız sayısal değerler ve duplicate kayıtlar bulunabilir. Bu problemleri elle kontrol etmek zaman alır ve tekrarlanabilir değildir. Uygulama, aynı kontrolleri her çalıştırmada tutarlı biçimde uygulayan basit ve açıklanabilir bir analiz hattı sunar.

## Özellikler

- Yaklaşık 10.000 satırlık, tekrar üretilebilir sentetik müşteri verisi
- Satır, kolon, veri tipi, eksik değer ve benzersiz değer profillemesi
- Sayısal kolonlar için min, max, ortalama, medyan ve standart sapma
- Kategorik kolonlar için en sık görülen değerler
- Duplicate kayıt tespiti
- E-posta, yaş, harcama, şehir ve tarih doğrulamaları
- IQR yöntemiyle potansiyel aykırı değer tespiti
- Completeness, Validity ve Uniqueness metrikleri
- Açıklanabilir genel veri kalite skoru
- SQL Server'da geçmiş analizlerin saklanması
- Önceki skor ile güncel skorun karşılaştırılması
- Streamlit dashboard ve Plotly grafikleri
- View, stored procedure, CTE, subquery, join ve window function içeren SQL analizleri

## Nasıl Çalışır?

Yukarıdaki [analiz akışı](#analiz-akışı--analysis-workflow), CSV profilini, kalite kontrollerini ve sonuçların SQL Server üzerinden raporlanmasını özetler.

## Veri Kalitesi Metrikleri

| Metrik | Hesaplama |
|---|---|
| Completeness | Dolu ve boş olmayan hücrelerin tüm hücrelere oranı |
| Validity | Kontrol edilen değerler içinde doğrulama kurallarından geçenlerin oranı |
| Uniqueness | Duplicate olmayan kayıtların tüm kayıtlara oranı |

```text
Genel Skor = 0.40 × Completeness + 0.40 × Validity + 0.20 × Uniqueness
```

Bu ağırlıklar evrensel bir standart değil, açıklanabilir bir proje varsayımıdır.

## Doğrulama Kuralları

| Kolon | Kural |
|---|---|
| `email` | Boş olmayan değer basit e-posta formatına uymalıdır. |
| `age` | Sayısal olmalı ve 0–120 aralığında bulunmalıdır. |
| `total_spent` | Sayısal ve sıfırdan büyük veya eşit olmalıdır. |
| `city` | NULL, boş veya yalnızca boşluk karakterlerinden oluşmamalıdır. |
| `registration_date` | `YYYY-MM-DD` biçiminde geçerli bir tarih olmalıdır. |

IQR sınırları dışında kalan değerler `potential_outlier` olarak işaretlenir. Bir outlier kesin veri hatası değildir; sonuç iş bağlamıyla değerlendirilmelidir. `customer_id` gibi identifier kolonlarına outlier analizi uygulanmaz.

## Teknolojiler

**Python | Microsoft SQL Server | SSMS | pandas | NumPy | pyodbc | Streamlit | Plotly**

## Veritabanı Tasarımı

| Tablo | Amaç |
|---|---|
| `datasets` | Analiz edilen veri setlerinin temel bilgilerini saklar. |
| `profiling_runs` | Her analiz çalışmasını ve genel skoru geçmişiyle saklar. |
| `quality_metrics` | Completeness, Validity ve Uniqueness değerlerini saklar. |
| `detected_issues` | Kolon ve sorun türü bazında tespit sayılarını saklar. |
| `validation_rules` | Kullanılan doğrulama kurallarını dokümante eder. |

Foreign key ilişkileri analiz sonuçlarını ilgili dataset ve run kayıtlarına bağlar. Python repository katmanı parameterized query kullanır ve bir analiz sonucunu tek transaction içinde kaydeder.

## SQL Analizleri

`database/analytics_queries.sql` şu sorulara cevap verir:

1. En fazla problem bulunan veri setleri
2. En sık görülen veri kalitesi problemleri
3. Veri setlerinin ortalama kalite skorları
4. En problemli kolonlar
5. Son 30 gündeki analiz sayısı
6. Her veri setinin son analiz sonucu
7. Önceki analize göre kalite değişimi
8. Zaman içerisindeki kalite trendi

`dbo.vw_quality_score_trend` view'ı `LAG()` window function kullanarak `current_score`, `previous_score` ve `score_difference` alanlarını hesaplar.

## Kurulum

Gereksinimler:

- Python 3.10 veya üzeri
- Microsoft SQL Server Developer veya Express
- SQL Server Management Studio
- Microsoft ODBC Driver 18 for SQL Server

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## SQL Server Kurulumu

SSMS içerisinde scriptleri şu sırayla çalıştırın:

1. `database/create_database.sql`
2. `database/create_tables.sql`
3. `database/views.sql`
4. `database/stored_procedures.sql`

En az bir analiz kaydedildikten sonra `database/analytics_queries.sql` çalıştırılabilir. Kurulum scriptleri mevcut analizleri silmeden tekrar çalıştırılabilir.

## Yapılandırma

```powershell
Copy-Item .env.example .env
```

```dotenv
DB_SERVER=.\SQLEXPRESS
DB_NAME=DataQualityDB
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_TRUSTED_CONNECTION=yes
DB_ENCRYPT=yes
DB_TRUST_SERVER_CERTIFICATE=yes
```

Yerel SQL Server kurulumunda TLS/sertifika uyumsuzluğu yaşanırsa `DB_ENCRYPT=no` kullanılabilir. SQL Authentication için `DB_TRUSTED_CONNECTION=no` ayarlanmalı ve kullanıcı adı/parola girilmelidir. Gerçek `.env` dosyası `.gitignore` tarafından korunur.

## Çalıştırma

```powershell
# Örnek veriyi üret
python data/generate_sample_data.py

# Analiz et ve SQL Server'a kaydet
python -m src.main data/sample_customers.csv

# Veritabanı bağlantısı olmadan analiz et
python -m src.main data/sample_customers.csv --no-db

# Dashboard'u başlat
streamlit run dashboard/app.py

# Testleri çalıştır
python -m unittest discover -s tests -v
```

Dashboard için tarayıcıdan `http://localhost:8501` adresini açın.

- **Analyze CSV:** Yüklenen CSV'yi bellekte analiz eder ve sonuçları grafiklerle gösterir.
- **SQL Server History:** SQL Server'daki geçmiş run kayıtlarını ve kalite trendini gösterir.

CSV yükleme ekranı sonucu otomatik olarak veritabanına yazmaz. Kalıcı kayıt oluşturmak için komut satırı analizini kullanın.

## Doğrulanmış Örnek Sonuç

| Sonuç | Değer |
|---|---:|
| Kayıt sayısı | 10.000 |
| Kolon sayısı | 9 |
| Overall Score | 99,51 |
| Completeness | %99,74 |
| Validity | %99,54 |
| Uniqueness | %99,00 |
| Toplam sorun oluşumu | 858 |
| Otomatik test | 6/6 başarılı |

## Proje Yapısı

```text
data-quality-profiler/
├── data/
│   ├── generate_sample_data.py
│   └── sample_customers.csv
├── dashboard/app.py
├── database/
│   ├── analytics_queries.sql
│   ├── create_database.sql
│   ├── create_tables.sql
│   ├── stored_procedures.sql
│   └── views.sql
├── docs/screenshots/
├── reports/
├── src/
├── tests/test_core.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Gelecek Geliştirmeler

Aşağıdakiler mevcut sürümde uygulanmamıştır:

- Gelişmiş istatistiksel analiz
- Machine Learning tabanlı anomali tespiti
- Otomatik kural keşfi
- Zamanlanmış analiz ve bildirimler
- Kullanıcı tarafından tanımlanabilen ek doğrulama kuralları

# English

## Overview

This application automatically examines CSV datasets, detects missing values, duplicate records, invalid fields, and potential outliers, then stores the results in Microsoft SQL Server. Repeated analyses remain available so changes in data quality can be measured over time.

The project demonstrates practical use of Python, pandas, NumPy, SQL Server, direct SQL queries, `pyodbc`, and Streamlit. It does not use Machine Learning.

## Main Features

- Reproducible synthetic customer dataset with approximately 10,000 rows
- Row, column, type, missing-value, and cardinality profiling
- Numeric descriptive statistics and common categorical values
- Duplicate-row and rule-based validity checks
- IQR-based potential-outlier detection
- Completeness, Validity, and Uniqueness metrics
- Explainable weighted overall score
- Historical SQL Server storage and score comparison
- Streamlit dashboard with Plotly charts
- SQL views, stored procedures, CTEs, subqueries, joins, and window functions

## Workflow

The [analysis workflow](#analiz-akışı--analysis-workflow) above shows CSV profiling, quality checks and SQL Server reporting.

## Quality Metrics

| Metric | Calculation |
|---|---|
| Completeness | Non-null, non-blank cells divided by all cells |
| Validity | Checked values passing the applicable validation rules |
| Uniqueness | Non-duplicate records divided by all records |

```text
Overall Score = 0.40 × Completeness + 0.40 × Validity + 0.20 × Uniqueness
```

These weights are an explicit project assumption rather than a universal data-quality standard. Values outside IQR bounds are potential unusual observations, not confirmed data errors.

## Database and SQL

- `datasets`: dataset identity and dimensions
- `profiling_runs`: historical analysis runs and overall scores
- `quality_metrics`: Completeness, Validity, and Uniqueness
- `detected_issues`: issue counts by column and type
- `validation_rules`: readable validation-rule documentation

Foreign keys connect results to datasets and runs. Parameterized queries reduce SQL injection risk, and each analysis is saved as one transaction. `dbo.vw_quality_score_trend` uses `LAG()` to calculate current, previous, and difference scores.

## Tech Stack

**Python | Microsoft SQL Server | SSMS | pandas | NumPy | pyodbc | Streamlit | Plotly**

## Installation and Configuration

Requirements: Python 3.10+, SQL Server Developer or Express, SSMS, and ODBC Driver 18 for SQL Server.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Execute the SQL scripts in SSMS in this order:

1. `database/create_database.sql`
2. `database/create_tables.sql`
3. `database/views.sql`
4. `database/stored_procedures.sql`

Edit `.env` with the correct SQL Server instance. The real `.env` file is excluded from Git.

## Running the Project

```powershell
# Generate the sample dataset
python data/generate_sample_data.py

# Analyze and store in SQL Server
python -m src.main data/sample_customers.csv

# Analyze without a database connection
python -m src.main data/sample_customers.csv --no-db

# Start the dashboard
streamlit run dashboard/app.py

# Run tests
python -m unittest discover -s tests -v
```

Open `http://localhost:8501` after starting Streamlit.

## Verified Result

- 10,000 records and 9 columns
- Overall Score: 99.51
- Completeness: 99.74%
- Validity: 99.54%
- Uniqueness: 99.00%
- 858 total issue occurrences
- 6/6 automated tests passed
- SQL Server persistence and historical comparison verified
- Streamlit health endpoint returned HTTP 200

## Future Improvements

The following items are ideas and are **not implemented** in the current version:

- Advanced statistical analysis
- Machine Learning anomaly detection
- Automated rule discovery
- Scheduled analysis and notifications
- User-defined validation rules

