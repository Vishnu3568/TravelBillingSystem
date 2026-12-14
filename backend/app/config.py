import os
import secrets

# Load environment variables from backend/.env when present.
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())


class Settings:
    ENV: str = os.getenv("ENV", "dev").lower()
    PORT: int = int(os.getenv("PORT", "9000"))

    @property
    def is_dev(self) -> bool:
        return self.ENV in ("dev", "development", "test")

    @property
    def JWT_SECRET(self) -> str:
        configured = os.getenv("JWT_SECRET", "")
        if self.is_dev:
            # Process-local fallback for development only; never a committed signing key.
            return configured or _DEVELOPMENT_JWT_SECRET
        if len(configured) < 32:
            raise ValueError("JWT_SECRET must be explicitly configured with at least 32 characters outside development.")
        return configured

    JWT_EXPIRATION_MS: int = int(os.getenv("JWT_EXPIRATION_MS", "86400000"))

    # AI Integration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    AI_SERVICE_URL: str = os.getenv("AI_SERVICE_URL", "http://localhost:9001/api/ai")
    INTERNAL_API_KEY: str = os.getenv("INTERNAL_API_KEY", "")
    USE_ENTERPRISE_LABELER: bool = os.getenv("USE_ENTERPRISE_LABELER", "false").lower() in ("true", "1", "t", "yes")
    USE_ENTERPRISE_VALIDATION: bool = os.getenv("USE_ENTERPRISE_VALIDATION", "false").lower() in ("true", "1", "t", "yes")
    USE_ENTERPRISE_LEARNING: bool = os.getenv("USE_ENTERPRISE_LEARNING", "false").lower() in ("true", "1", "t", "yes")
    USE_ENTERPRISE_COPILOT: bool = os.getenv("USE_ENTERPRISE_COPILOT", "false").lower() in ("true", "1", "t", "yes")
    USE_ENTERPRISE_GRAPH: bool = os.getenv("USE_ENTERPRISE_GRAPH", "false").lower() in ("true", "1", "t", "yes")
    USE_PREDICTIVE_ENGINE: bool = os.getenv("USE_PREDICTIVE_ENGINE", "false").lower() in ("true", "1", "t", "yes")

    # Database: override these local defaults in every deployed environment.
    DB_URL: str = os.getenv("DB_URL", "jdbc:mysql://localhost:3306/travelbillingdb?useSSL=false&serverTimezone=Asia/Kolkata&allowPublicKeyRetrieval=true")
    DB_USERNAME: str = os.getenv("DB_USERNAME", "root" if os.getenv("ENV", "dev").lower() in ("dev", "development", "test") else "")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "root" if os.getenv("ENV", "dev").lower() in ("dev", "development", "test") else "")

    def __post_init__(self):
        if not self.is_dev and (not self.DB_USERNAME or not self.DB_PASSWORD):
            raise ValueError("DB_USERNAME and DB_PASSWORD must be explicitly configured outside development.")

    @property
    def sqlalchemy_database_url(self) -> str:
        jdbc_url = self.DB_URL
        user = self.DB_USERNAME
        password = self.DB_PASSWORD

        if jdbc_url.startswith("jdbc:mysql://"):
            clean_url = jdbc_url[len("jdbc:mysql://"):]
            parts = clean_url.split("?")
            host_port_db = parts[0]
            if "/" in host_port_db:
                host_port, dbname = host_port_db.split("/", 1)
            else:
                host_port, dbname = host_port_db, "travelbillingdb"
            if "@" in host_port:
                creds, host_port = host_port.split("@", 1)
                if ":" in creds:
                    user, password = creds.split(":", 1)
                else:
                    user = creds
            return f"mysql+pymysql://{user}:{password}@{host_port}/{dbname}"
        if jdbc_url.startswith("mysql://"):
            return jdbc_url.replace("mysql://", "mysql+pymysql://", 1)
        if jdbc_url.startswith("mysql+pymysql://"):
            return jdbc_url
        return f"mysql+pymysql://{user}:{password}@localhost:3306/travelbillingdb"


_DEVELOPMENT_JWT_SECRET = secrets.token_urlsafe(48)
settings = Settings()
