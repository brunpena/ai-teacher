"""Materiais da disciplina (UC-13, UC-14, UC-22, RF-21, RF-22, RF-23, RF-25, RN-12, RN-13).

Envio em dois passos, sem o arquivo passar pela API:
1. `gerar_upload` valida formato, tamanho, vaga e repetido e devolve uma URL
   pré-assinada; a chave do storage é sempre gerada aqui, nunca vem do cliente.
2. `confirmar` confere no storage que o arquivo chegou, cria o material
   "pendente" e enfileira `processar_material` (tasks.py).

Os outros módulos usam a seção "Para outros módulos" (o chat confere quais
fontes antigas ainda existem, RN-12; o `disciplinas` libera o tutor, RN-10).
"""

import logging
import uuid
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.core.redis import enfileirar
from app.core.storage import (
    apagar_arquivo,
    chave_material,
    gerar_url_download,
    gerar_url_upload,
    info_arquivo,
)
from app.core.tenancy import Tenant
from app.modules.disciplinas.models import Disciplina
from app.modules.disciplinas.service import DisciplinaService
from app.modules.materiais.models import Material
from app.modules.materiais.policies import (
    garantir_formato_aceito,
    garantir_nao_repetido,
    garantir_tamanho,
    garantir_vaga,
    titulo_padrao,
)
from app.modules.materiais.repository import MaterialRepository
from app.modules.materiais.schemas import (
    DownloadUrlOut,
    MaterialConfirmar,
    MaterialOut,
    UploadUrlOut,
    UploadUrlPedido,
)

logger = logging.getLogger("app.materiais")

TAREFA_PROCESSAR = "processar_material"


class MaterialService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = MaterialRepository(db)

    def _disciplinas(self) -> DisciplinaService:
        return DisciplinaService(self.db)

    # =====================================================================
    # Para outros módulos (disciplinas, chat)
    # =====================================================================

    async def contar_prontos(self, disciplina_id: uuid.UUID) -> int:
        return (await self.repository.contar_prontos([disciplina_id])).get(disciplina_id, 0)

    async def contar_prontos_por_disciplina(self, disciplina_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
        """Materiais prontos de cada disciplina (zero para quem não tem nenhum)."""
        contagem = await self.repository.contar_prontos(disciplina_ids)
        return {disciplina_id: contagem.get(disciplina_id, 0) for disciplina_id in disciplina_ids}

    async def disciplina_tem_material_pronto(self, disciplina_id: uuid.UUID) -> bool:
        """RN-10: o tutor só fica visível aos alunos com ao menos um material pronto."""
        return await self.contar_prontos(disciplina_id) > 0

    async def ids_existentes(self, ids: Iterable[uuid.UUID]) -> set[uuid.UUID]:
        """RN-12: dos materiais citados em respostas antigas, os que ainda existem na escola ativa.

        Quem não está no resultado foi removido: o chat mostra "material removido" na fonte.
        """
        return await self.repository.ids_existentes(ids)

    # =====================================================================
    # Envio (UC-13, RF-21, RN-13)
    # =====================================================================

    async def gerar_upload(
        self, tenant: Tenant, disciplina_id: uuid.UUID, dados: UploadUrlPedido
    ) -> UploadUrlOut:
        """Recusa antes do envio (formato, tamanho, vaga, repetido) e devolve a URL pré-assinada."""
        disciplina = await self._para_enviar(tenant, disciplina_id)
        limits = get_limits()
        garantir_formato_aceito(dados.nome_arquivo, dados.content_type, limits.tipos_aceitos)
        garantir_tamanho(dados.tamanho_bytes, limits.max_upload_mb)
        await self._garantir_vaga_e_repetido(disciplina, dados.sha256, dados.substituir_id)

        material_id = uuid.uuid4()
        chave = chave_material(tenant.escola_id, material_id, dados.nome_arquivo)
        validade = timedelta(minutes=limits.validade_url_upload_minutos)
        return UploadUrlOut(
            material_id=material_id,
            url=gerar_url_upload(chave, dados.content_type),
            headers={"Content-Type": dados.content_type},
            expira_em=datetime.now(UTC) + validade,
        )

    async def confirmar(
        self, tenant: Tenant, disciplina_id: uuid.UUID, dados: MaterialConfirmar
    ) -> MaterialOut:
        """Arquivo já no storage: cria o material "pendente" e enfileira o processamento (UC-22).

        Com `substituir_id`, o material antigo (trechos e arquivo) sai depois que o novo é criado.
        """
        disciplina = await self._para_enviar(tenant, disciplina_id)
        limits = get_limits()
        garantir_formato_aceito(dados.nome_arquivo, None, limits.tipos_aceitos)
        if await self.repository.existe(dados.material_id):
            raise ConflictError("Este material já foi registrado.", code="MATERIAL_JA_REGISTRADO")

        # A chave é recalculada aqui: o cliente só informa o id que recebeu no passo 1
        chave = chave_material(tenant.escola_id, dados.material_id, dados.nome_arquivo)
        info = await info_arquivo(chave)
        if info is None:
            raise AppError(
                "O arquivo não chegou ao armazenamento. Envie de novo.", code="ARQUIVO_NAO_ENVIADO"
            )
        try:
            mime = garantir_formato_aceito(dados.nome_arquivo, info.get("ContentType"), limits.tipos_aceitos)
            tamanho = int(info["ContentLength"])
            garantir_tamanho(tamanho, limits.max_upload_mb)
            antigo = await self._garantir_vaga_e_repetido(disciplina, dados.sha256, dados.substituir_id)
        except AppError:
            await _apagar_arquivo_sem_falhar(chave)  # recusado: o arquivo enviado não fica órfão
            raise

        material = Material(
            id=dados.material_id,
            escola_id=tenant.escola_id,
            disciplina_id=disciplina.id,
            enviado_por=tenant.usuario_id,
            titulo=dados.titulo or titulo_padrao(dados.nome_arquivo),
            tipo=dados.tipo,
            storage_key=chave,
            mime=mime,
            tamanho_bytes=tamanho,
            sha256=dados.sha256,
            status="pendente",
        )
        try:
            await self.repository.adicionar(material)
        except IntegrityError as exc:  # duas confirmações ao mesmo tempo
            await self.repository.rollback()
            raise ConflictError("Este material já foi registrado.", code="MATERIAL_JA_REGISTRADO") from exc
        if antigo is not None:
            await self.repository.remover(antigo.id)
        await self.repository.commit()

        if antigo is not None:
            await _apagar_arquivo_sem_falhar(antigo.storage_key)
        await enfileirar(TAREFA_PROCESSAR, str(tenant.escola_id), str(material.id))
        return MaterialOut.model_validate(material)

    # =====================================================================
    # Acompanhar e remover (UC-14, RF-22, RF-23, RN-12)
    # =====================================================================

    async def listar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> list[MaterialOut]:
        await self._disciplinas().obter_para_gerenciar(tenant, disciplina_id)
        return [MaterialOut.model_validate(m) for m in await self.repository.listar(disciplina_id)]

    async def detalhar(self, tenant: Tenant, disciplina_id: uuid.UUID, material_id: uuid.UUID) -> MaterialOut:
        await self._disciplinas().obter_para_gerenciar(tenant, disciplina_id)
        return MaterialOut.model_validate(await self._obter_da_disciplina(disciplina_id, material_id))

    async def url_download(
        self, tenant: Tenant, disciplina_id: uuid.UUID, material_id: uuid.UUID
    ) -> DownloadUrlOut:
        await self._disciplinas().obter_para_gerenciar(tenant, disciplina_id)
        material = await self._obter_da_disciplina(disciplina_id, material_id)
        validade = timedelta(minutes=get_limits().validade_url_upload_minutos)
        return DownloadUrlOut(
            url=gerar_url_download(material.storage_key), expira_em=datetime.now(UTC) + validade
        )

    async def remover(self, tenant: Tenant, disciplina_id: uuid.UUID, material_id: uuid.UUID) -> None:
        """Apaga o material, os trechos (cascata) e o arquivo. Sai das respostas na hora (RN-12).

        As respostas antigas guardam título e página em `mensagens.fontes`; o chat
        marca a fonte como "material removido" com `ids_existentes`.
        """
        disciplina = await self._disciplinas().obter_para_professor(tenant, disciplina_id)
        DisciplinaService.garantir_aberta(disciplina)
        material = await self._obter_da_disciplina(disciplina_id, material_id)
        await self.repository.remover(material.id)
        await self.repository.commit()
        await _apagar_arquivo_sem_falhar(material.storage_key)

    # =====================================================================
    # Processamento (UC-22), chamado pela tarefa do worker
    # =====================================================================

    async def iniciar_processamento(self, material_id: uuid.UUID) -> Material | None:
        """Marca "processando". None se o material não existe mais."""
        material = await self.repository.obter(material_id, travar=True)
        if material is None:
            await self.repository.rollback()
            return None
        material.status = "processando"
        material.erro = None
        await self.repository.commit()
        return material

    async def concluir_processamento(
        self,
        material_id: uuid.UUID,
        sha256: str,
        paginas: int,
        trechos: list[dict],
    ) -> Material | None:
        """Grava os trechos e marca "pronto", tudo numa transação. None se o material foi removido.

        A linha do material fica travada até o commit: uma remoção feita agora
        espera e depois apaga os trechos junto (cascata); uma remoção anterior
        faz a leitura voltar vazia e nada é gravado.
        """
        material = await self.repository.obter(material_id, travar=True)
        if material is None:
            await self.repository.rollback()
            return None
        await self.repository.apagar_trechos(material_id)  # sobra de uma tentativa anterior, se houver
        dono = {
            "escola_id": material.escola_id,
            "disciplina_id": material.disciplina_id,
            "material_id": material.id,
        }
        await self.repository.adicionar_trechos([{**trecho, **dono} for trecho in trechos])
        material.sha256 = sha256
        material.paginas = paginas
        material.status = "pronto"
        material.erro = None
        material.processado_em = datetime.now(UTC)
        await self.repository.commit()
        return material

    async def marcar_erro(self, material_id: uuid.UUID, mensagem: str) -> None:
        """Status "erro" com a mensagem para o professor, sem nenhum trecho."""
        await self.repository.rollback()  # descarta o que tiver ficado pela metade
        material = await self.repository.obter(material_id, travar=True)
        if material is None:
            await self.repository.rollback()
            return
        await self.repository.apagar_trechos(material_id)
        material.status = "erro"
        material.erro = mensagem
        material.processado_em = None
        await self.repository.commit()

    async def material_existe(self, material_id: uuid.UUID) -> bool:
        await self.repository.rollback()
        return await self.repository.existe(material_id)

    # =====================================================================
    # Internos
    # =====================================================================

    async def _para_enviar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        """Só o professor atribuído envia, e só em disciplina não arquivada (RN-03, RN-11)."""
        disciplina = await self._disciplinas().obter_para_professor(tenant, disciplina_id)
        DisciplinaService.garantir_aberta(disciplina)
        return disciplina

    async def _garantir_vaga_e_repetido(
        self, disciplina: Disciplina, sha256: str | None, substituir_id: uuid.UUID | None
    ) -> Material | None:
        """Confere o limite de arquivos e o arquivo repetido. Devolve o material a substituir."""
        antigo = None
        if substituir_id is not None:
            antigo = await self._obter_da_disciplina(disciplina.id, substituir_id)
        total = await self.repository.contar(disciplina.id)
        # Substituir não aumenta o total: o antigo sai quando o novo entra
        garantir_vaga(total - (1 if antigo else 0), get_limits().max_arquivos_por_disciplina)
        if antigo is None and sha256:
            garantir_nao_repetido(await self.repository.obter_por_sha256(disciplina.id, sha256))
        return antigo

    async def _obter_da_disciplina(self, disciplina_id: uuid.UUID, material_id: uuid.UUID) -> Material:
        material = await self.repository.obter(material_id)
        # De outra disciplina ou de outra escola (o RLS esconde): mesmo erro
        if material is None or material.disciplina_id != disciplina_id:
            raise NotFoundError("Material não encontrado.", code="MATERIAL_NAO_ENCONTRADO")
        return material


async def _apagar_arquivo_sem_falhar(chave: str) -> None:
    """O registro já foi resolvido; um arquivo que ficou para trás no storage não deve virar erro ao usuário."""
    try:
        await apagar_arquivo(chave)
    except Exception:
        logger.exception("Não foi possível apagar o arquivo %s do storage", chave)
