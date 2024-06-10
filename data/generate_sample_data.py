from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
ROW_COUNT = 10_000
TURKISH_TO_ASCII = str.maketrans(
    {"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u"}
)


def email_part(value: str) -> str:
    return value.lower().translate(TURKISH_TO_ASCII)


def generate_customers(row_count: int = ROW_COUNT) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    first_names = np.array(["Ayşe", "Mehmet", "Zeynep", "Ali", "Elif", "Can", "Deniz", "Ece", "Mert", "Selin"])
    last_names = np.array(["Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Aydın", "Arslan", "Koç", "Kurt", "Özdemir"])
    cities = np.array(["Istanbul", "Ankara", "Izmir", "Bursa", "Antalya", "Adana", "Konya", "Eskisehir"])

    first = rng.choice(first_names, row_count)
    last = rng.choice(last_names, row_count)
    customer_ids = np.arange(100001, 100001 + row_count)
    registration_days = rng.integers(0, 1825, row_count)
    df = pd.DataFrame(
        {
            "customer_id": customer_ids,
            "first_name": first,
            "last_name": last,
            "email": [f"{email_part(str(f))}.{email_part(str(l))}{i}@example.com" for i, (f, l) in enumerate(zip(first, last))],
            "phone": [f"+90 5{number:09d}" for number in rng.integers(0, 1_000_000_000, row_count)],
            "age": rng.integers(18, 81, row_count),
            "city": rng.choice(cities, row_count),
            "registration_date": (pd.Timestamp("2020-01-01") + pd.to_timedelta(registration_days, unit="D")).strftime("%Y-%m-%d"),
            "total_spent": np.round(rng.gamma(shape=2.2, scale=850, size=row_count), 2),
        }
    )

    def indices(count: int) -> np.ndarray:
        return rng.choice(df.index, count, replace=False)

    df.loc[indices(80), "email"] = np.nan
    df.loc[indices(65), "email"] = "invalid-email"
    df.loc[indices(100), "phone"] = np.nan
    df.loc[indices(55), "city"] = "   "
    df.loc[indices(25), "age"] = -5
    df.loc[indices(20), "age"] = 135
    df.loc[indices(35), "total_spent"] = -250.0
    df.loc[indices(18), "total_spent"] = rng.integers(40_000, 100_000, 18)
    df.loc[indices(30), "registration_date"] = "not-a-date"

    duplicate_source = rng.choice(df.index[:-100], 100, replace=False)
    df.iloc[-100:] = df.loc[duplicate_source].to_numpy()
    return df


def main() -> None:
    output_path = Path(__file__).with_name("sample_customers.csv")
    generate_customers().to_csv(output_path, index=False)
    print(f"Generated {ROW_COUNT:,} rows at {output_path}")


if __name__ == "__main__":
    main()
