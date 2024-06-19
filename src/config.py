from dataclasses import dataclass
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class DatabaseConfig:
    server: str
    database: str
    driver: str
    trusted_connection: bool
    username: str | None
    password: str | None
    encrypt: str
    trust_server_certificate: str

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        load_dotenv()
        server = os.getenv("DB_SERVER", "").strip()
        database = os.getenv("DB_NAME", "DataQualityDB").strip()
        driver = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server").strip()
        trusted = os.getenv("DB_TRUSTED_CONNECTION", "yes").strip().lower() in {
            "yes", "true", "1"
        }
        username = os.getenv("DB_USERNAME", "").strip() or None
        password = os.getenv("DB_PASSWORD", "").strip() or None

        if not server:
            raise ValueError("DB_SERVER is missing. Copy .env.example to .env and configure it.")
        if not database or not driver:
            raise ValueError("DB_NAME and DB_DRIVER must not be empty.")
        if not trusted and (not username or not password):
            raise ValueError(
                "DB_USERNAME and DB_PASSWORD are required when Windows Authentication is disabled."
            )

        return cls(
            server=server,
            database=database,
            driver=driver,
            trusted_connection=trusted,
            username=username,
            password=password,
            encrypt=os.getenv("DB_ENCRYPT", "yes").strip() or "yes",
            trust_server_certificate=os.getenv(
                "DB_TRUST_SERVER_CERTIFICATE", "yes"
            ).strip() or "yes",
        )

    def connection_string(self) -> str:
        parts = [
            f"DRIVER={{{self.driver}}}",
            f"SERVER={self.server}",
            f"DATABASE={self.database}",
            f"Encrypt={self.encrypt}",
            f"TrustServerCertificate={self.trust_server_certificate}",
        ]
        if self.trusted_connection:
            parts.append("Trusted_Connection=yes")
        else:
            parts.extend([f"UID={self.username}", f"PWD={self.password}"])
        return ";".join(parts) + ";"

