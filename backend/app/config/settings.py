from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
JWT_SECRET_LOCAL = "segredo-local-de-desenvolvimento-nao-use-em-producao"


class Settings(BaseSettings):
    """Configurações lidas do ambiente e do arquivo backend/.env.

    Variáveis vazias no .env contam como não definidas (usam o padrão).
    """

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    environment: Literal["local", "production"] = "local"

    # Banco: a API usa um usuário sujeito ao RLS; migrations e rotas de
    # superadmin usam o dono das tabelas (ignora o RLS).
    database_url: str | None = None
    migrations_database_url: str | None = None
    # Pooler do Supabase em modo transação (porta 6543) não aceita prepared statements
    database_disable_prepared_statements: bool = False

    # Redis: fila do worker, rate limit e contadores
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret: str = JWT_SECRET_LOCAL
    jwt_algorithm: str = "HS256"
    # Prazos dos tokens ficam em config/limits.py
    # Header secreto que só o servidor do SvelteKit envia (vazio = não exige)
    internal_key: str | None = None

    # Storage compatível com S3 (RustFS local, Cloudflare R2 em produção)
    s3_endpoint_url: str | None = None
    s3_public_url: str | None = None  # endereço que o navegador enxerga (URLs pré-assinadas)
    s3_bucket: str = "materiais"
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_region: str = "auto"

    # LLM (qualquer API compatível com OpenAI: Ollama, OpenAI, OpenRouter, Groq...)
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"
    llm_model: str = "qwen3.5:4b"
    llm_timeout_seconds: float = 120.0
    # Raciocínio dos modelos que "pensam" antes de responder (enviado como `reasoning_effort`).
    # Vazio: não envia. "none" no Ollama desliga o raciocínio do qwen3.5, que senão gasta o
    # max_tokens pensando e devolve a resposta vazia. Provedor sem suporte: deixe vazio.
    llm_reasoning_effort: str | None = None

    # Embeddings: se a URL ou a chave ficarem vazias, usa as mesmas do LLM
    embedding_base_url: str | None = None
    embedding_api_key: str | None = None
    embedding_model: str = "bge-m3"

    # E-mail por SMTP, enviado pelo worker (core/email.py).
    # Sem host, o worker escreve o e-mail no log (só em dev).
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_usuario: str | None = None
    smtp_senha: str | None = None
    # starttls (587), ssl (465) ou nenhuma (só para o Mailpit local)
    smtp_seguranca: Literal["starttls", "ssl", "nenhuma"] = "starttls"
    smtp_timeout_seconds: float = 30.0
    email_remetente: str = "aivo <nao-responda@aivo.app>"
    # Endereço do front sem subdomínio; links de escola viram https://<slug>.<host>
    frontend_url: str = "http://localhost:5173"

    # Superadmin garantido a cada subida da API (SuperadminService.garantir_superadmin_do_env).
    # Vazio: não cria nada. A senha só vale na criação; depois, troque pela tela de conta.
    superadmin_email: str | None = None
    superadmin_senha: str | None = None

    # Observabilidade
    sentry_dsn: str | None = None
    langfuse_public_key: str | None = None
    langfuse_secret_key: str | None = None
    langfuse_host: str = "https://cloud.langfuse.com"
    log_level: str = "INFO"

    @model_validator(mode="after")
    def _exigir_segredos_em_producao(self) -> "Settings":
        if self.environment == "production":
            if self.jwt_secret == JWT_SECRET_LOCAL or len(self.jwt_secret) < 32:
                raise ValueError("JWT_SECRET precisa ter 32+ caracteres em produção")
            if not self.internal_key:
                raise ValueError("INTERNAL_KEY é obrigatória em produção")
            if not self.smtp_host:
                raise ValueError("SMTP_HOST é obrigatório em produção")
            if self.smtp_seguranca == "nenhuma":
                raise ValueError("SMTP_SEGURANCA=nenhuma não é aceito em produção")
        return self

    @property
    def resolved_embedding_base_url(self) -> str:
        return self.embedding_base_url or self.llm_base_url

    @property
    def resolved_embedding_api_key(self) -> str:
        return self.embedding_api_key or self.llm_api_key


@lru_cache
def get_settings() -> Settings:
    return Settings()
