"""Storage compatível com S3 (RustFS local, Cloudflare R2 em produção).

Os arquivos não passam pela API: o navegador envia direto para uma URL
pré-assinada, e o worker baixa do storage para processar.

Dois clientes: um interno (`S3_ENDPOINT_URL`, ex.: http://storage:9000 dentro
do Docker) e um público (`S3_PUBLIC_URL`, ex.: http://localhost:9000), usado
só para assinar URLs que o navegador vai acessar. A assinatura inclui o host,
então ela precisa ser gerada com o endereço que o navegador enxerga.
"""

import asyncio
from functools import lru_cache
from urllib.parse import urlsplit
from uuid import UUID

import boto3
from botocore.client import BaseClient
from botocore.config import Config

from app.config import get_limits, get_settings


def _client(endpoint_url: str | None) -> BaseClient:
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


@lru_cache
def get_s3() -> BaseClient:
    return _client(get_settings().s3_endpoint_url)


@lru_cache
def get_s3_publico() -> BaseClient:
    settings = get_settings()
    return _client(settings.s3_public_url or settings.s3_endpoint_url)


def chave_material(escola_id: UUID, material_id: UUID, nome_arquivo: str) -> str:
    extensao = nome_arquivo.rsplit(".", 1)[-1].lower() if "." in nome_arquivo else "bin"
    return f"escolas/{escola_id}/materiais/{material_id}.{extensao}"


def _validade_url_segundos() -> int:
    return get_limits().validade_url_upload_minutos * 60


def gerar_url_upload(chave: str, content_type: str, expira_em: int | None = None) -> str:
    """URL para o navegador enviar o arquivo com `PUT` e o mesmo `Content-Type`.

    Validade padrão: `VALIDADE_URL_UPLOAD_MINUTOS` (config/limits.py).
    """
    return get_s3_publico().generate_presigned_url(
        "put_object",
        Params={"Bucket": get_settings().s3_bucket, "Key": chave, "ContentType": content_type},
        ExpiresIn=expira_em or _validade_url_segundos(),
    )


def gerar_url_download(chave: str, expira_em: int | None = None) -> str:
    return get_s3_publico().generate_presigned_url(
        "get_object",
        Params={"Bucket": get_settings().s3_bucket, "Key": chave},
        ExpiresIn=expira_em or _validade_url_segundos(),
    )


async def baixar_arquivo(chave: str) -> bytes:
    def _baixar() -> bytes:
        resposta = get_s3().get_object(Bucket=get_settings().s3_bucket, Key=chave)
        return resposta["Body"].read()

    return await asyncio.to_thread(_baixar)


async def info_arquivo(chave: str) -> dict | None:
    """Tamanho e tipo do arquivo enviado, ou None se ele não existir (upload não concluído)."""

    def _head() -> dict | None:
        try:
            return get_s3().head_object(Bucket=get_settings().s3_bucket, Key=chave)
        except get_s3().exceptions.ClientError:
            return None

    return await asyncio.to_thread(_head)


def origens_do_front(frontend_url: str) -> list[str]:
    """O front sem subdomínio e o de qualquer escola: `http://localhost:5173` e `http://*.localhost:5173`."""
    base = urlsplit(frontend_url.rstrip("/"))
    return [f"{base.scheme}://{base.netloc}", f"{base.scheme}://*.{base.netloc}"]


def garantir_bucket() -> None:
    """Cria o bucket (se faltar) e libera o upload direto do navegador (CORS).

    Usado no ambiente local (serviço `storage-setup` do docker compose). Em
    produção o bucket e o CORS são configurados no painel do R2.
    """
    settings = get_settings()
    s3 = get_s3()
    try:
        s3.head_bucket(Bucket=settings.s3_bucket)
    except s3.exceptions.ClientError:
        s3.create_bucket(Bucket=settings.s3_bucket)
    s3.put_bucket_cors(
        Bucket=settings.s3_bucket,
        CORSConfiguration={
            "CORSRules": [
                {
                    # Cada escola tem o próprio subdomínio (utfpr.localhost:5173)
                    "AllowedOrigins": origens_do_front(settings.frontend_url),
                    "AllowedMethods": ["PUT", "GET"],
                    "AllowedHeaders": ["*"],
                    "MaxAgeSeconds": 3000,
                }
            ]
        },
    )


async def apagar_arquivo(chave: str) -> None:
    await asyncio.to_thread(get_s3().delete_object, Bucket=get_settings().s3_bucket, Key=chave)
