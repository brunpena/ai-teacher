# ai-teacher — Casos de uso e requisitos obrigatórios

8 de dezembro de 2026 · Bruno

## Visão geral

O ai-teacher deixa cada professor criar um tutor de IA da própria disciplina (o "sósia"), que responde dúvidas dos alunos com base no material enviado por ele e cita a fonte de cada resposta. O MVP precisa funcionar de ponta a ponta numa disciplina real: Lógica de Programação na UTFPR.

O sistema serve a três objetivos:

- **Aluno:** tirar dúvidas a qualquer hora, com explicações no jeito do professor e sem receber a resposta pronta de listas e provas.
- **Professor:** saber onde a turma está travando (perguntas mais frequentes, respostas sem fonte, avaliações negativas) sem ter que responder tudo sozinho.
- **Escola:** oferecer o tutor em várias disciplinas, com os dados de cada escola isolados dos das outras.

Este documento define o que o sistema faz (casos de uso e requisitos), as regras que ele segue e o que ele não faz. A parte técnica está no documento de arquitetura multi-escola.

Cada requisito tem uma prioridade:

| Prioridade | Significado |
| --- | --- |
| Obrigatório | Sem ele o piloto não roda. Entra no MVP. |
| Desejável | Melhora muito o uso, mas o piloto roda sem. Entra se der tempo antes do edital. |
| Futuro | Fica registrado e só entra depois do piloto. |

## Atores

São quatro pessoas e um ator automático. O papel vale por escola: a mesma conta pode ser professor numa escola e aluno em outra.

| Ator | Quem é | Pode | Não pode |
| --- | --- | --- | --- |
| Superadmin | Você (dono da plataforma) | Criar e suspender escolas, definir plano e limites, ver métricas globais | Ler conversas de alunos pelo painel comum |
| Admin da escola | Coordenação ou responsável de TI da escola | Convidar membros, criar disciplinas, atribuir professores, ver estatísticas da escola | Configurar o tutor de uma disciplina que não é sua |
| Professor | Docente de uma ou mais disciplinas | Configurar o tutor, enviar materiais, organizar listas de exercícios, materiais de acompanhamento e provas antigas, definir o código e a senha de acesso das suas disciplinas, ver o painel delas | Ver disciplinas de outros professores |
| Aluno | Estudante matriculado | Entrar em disciplinas com código e senha, conversar com o tutor delas, ver fontes, avaliar respostas, ver o próprio histórico, abrir as listas e os materiais publicados com o tutor ao lado | Ver conversas de outros alunos, disciplinas em que não está matriculado ou arquivos que o professor não publicou |
| Sistema (worker) | Processos automáticos | Processar materiais, enviar e-mails, aplicar limites de uso | Agir em nome de uma pessoa |

Um visitante sem conta só consegue entrar pelo link de um convite (professores e admins) ou com o código e a senha de uma disciplina (alunos). Não existe cadastro aberto no MVP.

## Mapa dos casos de uso

O valor do sistema está em três casos: o professor envia o material (UC-13), o sistema transforma em trechos pesquisáveis (UC-22) e o aluno recebe respostas baseadas neles (UC-18). O resto existe para dar acesso certo a cada pessoa e mostrar ao professor como a turma está usando.

| Ator | Casos de uso |
| --- | --- |
| Todos os membros | UC-01 Aceitar convite · UC-02 Entrar no sistema · UC-03 Recuperar senha · UC-04 Trocar de escola *(desejável)* · UC-05 Sair e encerrar sessões |
| Superadmin | UC-06 Cadastrar escola · UC-07 Suspender escola *(desejável)* |
| Admin da escola | UC-08 Convidar membros · UC-09 Gerenciar disciplinas · UC-10 Código e senha · UC-11 Estatísticas da escola *(desejável)* |
| Professor | UC-10 Código e senha · UC-12 Configurar o tutor · **UC-13 Enviar material** · UC-14 Gerenciar materiais · UC-15 Testar o tutor · UC-16 Painel da disciplina · UC-25 Organizar o acervo |
| Aluno | UC-17 Minhas disciplinas · **UC-18 Conversar com o tutor** · UC-19 Ver as fontes · UC-20 Avaliar resposta · UC-21 Retomar conversas *(desejável)* · UC-24 Entrar com código e senha · UC-26 Ver listas e materiais · UC-27 Resolver com o tutor ao lado |
| Sistema (worker) | **UC-22 Processar material** · UC-23 Aplicar limites de uso |

## Casos de uso

São 27 casos de uso, 23 deles obrigatórios para o piloto. A tabela lista todos; os seis que concentram o valor e o risco do sistema estão detalhados logo abaixo.

| ID | Caso de uso | Ator | Prioridade |
| --- | --- | --- | --- |
| UC-01 | Aceitar convite e criar conta | Visitante | Obrigatório |
| UC-02 | Entrar no sistema (login) | Todos | Obrigatório |
| UC-03 | Recuperar senha | Todos | Obrigatório |
| UC-04 | Trocar de escola ativa | Quem está em mais de uma escola | Desejável |
| UC-05 | Sair e encerrar sessões | Todos | Obrigatório |
| UC-06 | Cadastrar escola e primeiro admin | Superadmin | Obrigatório |
| UC-07 | Suspender escola e ajustar limites | Superadmin | Desejável |
| UC-08 | Convidar membros | Admin | Obrigatório |
| UC-09 | Gerenciar disciplinas e professores | Admin | Obrigatório |
| UC-10 | Definir código e senha de acesso da disciplina | Professor, Admin | Obrigatório |
| UC-11 | Ver estatísticas da escola | Admin | Desejável |
| UC-12 | Configurar o tutor da disciplina | Professor | Obrigatório |
| UC-13 | Enviar material | Professor | Obrigatório |
| UC-14 | Acompanhar e remover materiais | Professor | Obrigatório |
| UC-15 | Testar o tutor antes de liberar | Professor | Obrigatório |
| UC-16 | Ver o painel da disciplina | Professor | Obrigatório |
| UC-17 | Ver minhas disciplinas | Aluno | Obrigatório |
| UC-18 | Conversar com o tutor | Aluno | Obrigatório |
| UC-19 | Ver as fontes de uma resposta | Aluno | Obrigatório |
| UC-20 | Avaliar uma resposta | Aluno | Obrigatório |
| UC-21 | Retomar conversas anteriores | Aluno | Desejável |
| UC-22 | Processar material | Sistema | Obrigatório |
| UC-23 | Aplicar limites de uso | Sistema | Obrigatório |
| UC-24 | Entrar na disciplina com código e senha | Aluno | Obrigatório |
| UC-25 | Organizar o acervo: tutor, listas, acompanhamento e provas antigas | Professor | Obrigatório |
| UC-26 | Ver listas de exercícios e materiais de acompanhamento | Aluno | Obrigatório |
| UC-27 | Resolver uma lista com o tutor ao lado | Aluno | Obrigatório |

### UC-02 — Entrar no sistema

- **Ator:** qualquer membro.
- **Pré-condição:** conta criada e vínculo ativo com a escola do subdomínio acessado (ex.: `utfpr.aivo.app`).
- **Fluxo principal:**
    1. O usuário informa e-mail e senha.
    2. O sistema confere a senha e se ele é membro ativo daquela escola.
    3. O sistema abre a sessão e leva o usuário à tela inicial do seu papel (aluno, professor ou admin).
- **Fluxos alternativos:**
    - Senha errada: mensagem genérica ("e-mail ou senha incorretos"), sem dizer qual dos dois.
    - 5 tentativas em 1 minuto: bloqueio temporário daquele e-mail e IP.
    - Conta existe, mas não é membro da escola: mesma mensagem genérica.
    - Escola suspensa: aviso de que o acesso está temporariamente indisponível.

### UC-03 — Recuperar senha

- **Ator:** qualquer membro (e o superadmin, no endereço sem escola).
- **Fluxo principal:**
    1. Na tela de login da escola, o usuário pede para redefinir a senha e informa o e-mail.
    2. O sistema responde sempre com a mesma mensagem, exista a conta ou não.
    3. Se a conta está ativa e pode entrar naquele endereço (membro ativo da escola do subdomínio ou, sem escola, superadmin), o sistema envia um link de uso único, com prazo do arquivo de limites (padrão: 60 minutos).
    4. O usuário abre o link e define a senha nova (mínimo do arquivo de limites).
    5. O sistema troca a senha, encerra todas as sessões abertas e marca o e-mail como verificado.
- **Fluxos alternativos:**
    - Link vencido, já usado ou trocado por um pedido mais novo: aviso e opção de pedir outro.
    - Pedidos demais para o mesmo e-mail e IP dentro da janela do arquivo de limites: bloqueio temporário, igual para conta existente ou não.

### UC-12 — Configurar o tutor da disciplina

- **Ator:** professor responsável pela disciplina.
- **Pré-condição:** disciplina criada e professor atribuído a ela.
- **Fluxo principal:**
    1. O professor abre a disciplina e entra em "Tutor".
    2. Define o nome do tutor (ex.: "Prof. Ana (IA)") e escreve como ele deve explicar: linguagem, exemplos preferidos, o que cobrar do aluno.
    3. Escolhe o nível de ajuda: **dica** (só aponta o caminho), **guiado** (resolve junto, passo a passo) ou **completo** (pode mostrar a resolução).
    4. Decide se o tutor pode resolver questões de listas e provas (padrão: não).
    5. Salva. A configuração vale para a próxima mensagem de qualquer aluno.
- **Fluxos alternativos:**
    - Disciplina sem nenhum material pronto: o sistema salva, mas avisa que o tutor não será liberado aos alunos até haver material.

### UC-13 — Enviar material

- **Ator:** professor responsável pela disciplina.
- **Pré-condição:** disciplina criada.
- **Fluxo principal:**
    1. O professor escolhe um ou mais arquivos (PDF, TXT ou Markdown), ou cola um texto com um título, e indica o tipo de cada um (slide, apostila, lista, prova, código, outro). O texto colado vira um arquivo TXT e segue o mesmo fluxo. O envio pode ser feito por qualquer aba do acervo (UC-25): o arquivo já entra naquela aba e, se o professor marcar, também no tutor.
    2. O arquivo vai direto para o armazenamento, com barra de progresso.
    3. O material aparece na lista como "pendente" e o processamento começa sozinho (UC-22).
    4. Quando termina, o status muda para "pronto" e o conteúdo já pode ser usado nas respostas.
- **Fluxos alternativos:**
    - Formato não aceito ou arquivo acima do limite: recusado antes do envio, com o motivo.
    - PDF escaneado, sem texto: status "erro" com a mensagem "não foi possível ler o texto deste arquivo".
    - Mesmo arquivo enviado duas vezes: o sistema avisa e oferece usar o arquivo que já está no acervo nesta aba, sem enviar de novo. Se o professor substituir, o novo continua em todas as abas onde o antigo estava.
    - Arquivo só para listas, acompanhamento ou provas antigas (sem o tutor): não é processado e fica "pronto" na hora; ele não libera o tutor (RN-10).

### UC-18 — Conversar com o tutor

- **Ator:** aluno matriculado.
- **Pré-condição:** matrícula ativa na disciplina e tutor liberado (ao menos um material pronto).
- **Fluxo principal:**
    1. O aluno abre a disciplina e começa uma conversa ou continua uma anterior.
    2. Escreve a pergunta (texto e trechos de código).
    3. O sistema identifica se a mensagem continua a pergunta anterior ou começa um assunto novo (RF-42), busca os trechos mais relevantes do material **daquela disciplina** e monta a resposta seguindo a configuração do professor.
    4. A resposta aparece palavra por palavra, com as fontes no final (material e página).
    5. O aluno pode avaliar a resposta (UC-20) ou continuar perguntando.
- **Fluxos alternativos:**
    - Mensagem continua a anterior ("e no caso de vetores?"): o tutor responde no mesmo fio, mantendo o contexto, e a busca usa a pergunta reescrita com o histórico (RF-43). Se o aluno muda de assunto na mesma conversa, o tutor trata como pergunta nova e não reaproveita o contexto anterior.
    - Nada relevante no material: o tutor diz que não encontrou o assunto no material da disciplina e sugere levar a dúvida ao professor. A pergunta entra no painel como "sem fonte".
    - Pergunta pede a resposta de uma questão de lista ou prova: o tutor segue o nível de ajuda configurado e não entrega a resolução pronta quando o professor proibiu.
    - Pergunta fora do tema da disciplina: o tutor responde que só ajuda com o conteúdo da disciplina.
    - Limite diário atingido: aviso com o horário em que o limite volta (UC-23).
    - Falha no provedor de IA: mensagem de erro e opção de tentar de novo, sem perder a pergunta.

### UC-25 — Organizar o acervo da disciplina

- **Ator:** professor responsável pela disciplina.
- **Pré-condição:** disciplina criada e não arquivada.
- **Ideia:** cada arquivo é enviado uma vez e fica no acervo da disciplina. O professor escolhe onde ele aparece: **tutor** (vira fonte das respostas), **listas de exercícios** (os alunos veem), **materiais de acompanhamento** (os alunos veem) e **provas antigas** (só o professor, a não ser que ele libere). Nem tudo que vai para o tutor aparece aos alunos, e nem tudo que os alunos veem precisa ir para o tutor.
- **Fluxo principal:**
    1. O professor abre uma das abas: Material do tutor, Listas, Acompanhamento ou Provas antigas.
    2. Envia arquivos (UC-13) por ali, ou traz do acervo arquivos que já enviou por outra aba ("Adicionar do acervo").
    3. Em cada arquivo, abre "Onde aparece" e liga ou desliga os destinos. Em provas antigas, escolhe se a prova fica visível aos alunos.
    4. Ligar ao tutor processa o arquivo (UC-22); desligar tira os trechos das respostas na hora (RN-18).
- **Fluxos alternativos:**
    - Desligar o último destino: recusado com o aviso de que o arquivo precisa ficar em algum lugar; para tirar de tudo, o professor remove o arquivo (UC-14, RN-21).
    - Desligar do tutor enquanto o arquivo é processado: o processamento termina sem gravar trechos.
    - Remover o arquivo: ele sai de todas as abas e do tutor (RN-12).

### UC-27 — Resolver uma lista com o tutor ao lado

- **Ator:** aluno matriculado.
- **Pré-condição:** matrícula ativa e arquivo publicado (lista, material de acompanhamento ou prova liberada).
- **Fluxo principal:**
    1. O aluno abre a aba Listas (ou Materiais, ou Provas antigas) da disciplina e escolhe um arquivo (UC-26).
    2. O arquivo abre na tela, com o tutor (o aivo) no canto: uma coluna ao lado no computador, um botão flutuante que abre uma folha no celular.
    3. O aluno pergunta sobre o arquivo ("como começo a questão 2?"). A conversa fica ligada ao arquivo: o tutor sabe qual arquivo está aberto e, se ele está no tutor, busca primeiro os trechos dele.
    4. A resposta segue o UC-18: fontes, nível de ajuda e a regra de não entregar a resolução de listas e provas (RN-06, RN-20).
    5. Ao voltar ao arquivo, a última conversa sobre ele reabre.
- **Fluxos alternativos:**
    - Arquivo publicado, mas fora do tutor: o painel avisa que o tutor não conhece as questões daquele arquivo e sugere colar o enunciado.
    - Tutor não liberado ou disciplina arquivada: o arquivo abre, o chat fica bloqueado com o motivo (RN-10, RN-11).
    - Arquivo despublicado ou removido: some das abas do aluno e deixa de abrir; as conversas antigas continuam no histórico.

### UC-16 — Ver o painel da disciplina

- **Ator:** professor responsável pela disciplina.
- **Fluxo principal:**
    1. O professor abre o painel e escolhe o período (últimos 7 ou 30 dias).
    2. Vê alunos ativos, total de perguntas, perguntas por dia e os assuntos mais perguntados.
    3. Vê a lista de perguntas que ficaram sem fonte e as respostas avaliadas negativamente.
    4. A partir de uma pergunta sem fonte, pode enviar um material novo (UC-13).
- **Regra de privacidade:** o painel mostra as perguntas sem identificar o aluno (RN-08).

### UC-22 — Processar material

- **Ator:** sistema (worker).
- **Gatilho:** material registrado com status "pendente".
- **Fluxo principal:**
    1. Muda o status para "processando".
    2. Extrai o texto do arquivo, preservando títulos e blocos de código.
    3. Divide o texto em trechos de cerca de 800 tokens, com sobreposição de 100.
    4. Gera os embeddings e grava os trechos com a página de origem.
    5. Muda o status para "pronto".
- **Fluxos alternativos:**
    - Erro na extração ou no provedor de embeddings: tenta de novo até 3 vezes; depois marca "erro" com a mensagem.
    - Material removido durante o processamento: interrompe e apaga os trechos já gravados.

## Requisitos funcionais

O MVP tem 38 requisitos obrigatórios. Os desejáveis e futuros estão no fim de cada grupo.

### Conta e acesso

| ID | O sistema deve | Prioridade |
| --- | --- | --- |
| RF-01 | Criar conta com nome, e-mail e senha a partir de um convite válido (professores e admins) ou do código e da senha de uma disciplina (alunos) | Obrigatório |
| RF-02 | Fazer login com e-mail e senha, identificando a escola pelo subdomínio | Obrigatório |
| RF-03 | Manter a sessão ativa com renovação automática e permitir sair | Obrigatório |
| RF-04 | Recuperar senha por link enviado ao e-mail | Obrigatório |
| RF-05 | Verificar o e-mail no primeiro acesso | Obrigatório |
| RF-06 | Mostrar menus e telas de acordo com o papel do usuário na escola | Obrigatório |
| RF-07 | Trocar de escola ativa sem novo login | Desejável |
| RF-08 | Encerrar todas as sessões abertas em outros aparelhos | Desejável |
| RF-09 | Entrar com conta Google ou institucional (SSO) | Futuro |

### Escolas, membros e disciplinas

| ID | O sistema deve | Prioridade |
| --- | --- | --- |
| RF-10 | Permitir ao superadmin criar uma escola (nome, subdomínio) e convidar o primeiro admin | Obrigatório |
| RF-11 | Permitir ao admin convidar professores e alunos por e-mail, um a um ou em lista colada | Obrigatório |
| RF-12 | Expirar convites não aceitos e permitir reenviar | Obrigatório |
| RF-13 | Permitir ao admin criar, editar e arquivar disciplinas (nome, código, período) | Obrigatório |
| RF-14 | Permitir ao admin atribuir um ou mais professores a uma disciplina | Obrigatório |
| RF-15 | Gerar para cada disciplina um código de acesso único na escola e uma senha, que o professor ou o admin podem ver ao gerar e trocar a qualquer momento (a senha fica guardada só como hash, RN-16; o código pode ser visto sempre) | Obrigatório |
| RF-16 | Permitir ao admin desativar um membro sem apagar o histórico | Obrigatório |
| RF-17 | Importar alunos por planilha CSV | Desejável |
| RF-18 | Permitir ao superadmin suspender uma escola e alterar o limite de mensagens | Desejável |
| RF-44 | Permitir ao aluno entrar numa disciplina informando o código e a senha; se ainda não tiver conta, criar a conta no mesmo passo | Obrigatório |
| RF-45 | Permitir ao professor e ao admin ver a lista de alunos, remover um aluno e fechar novas entradas na disciplina | Obrigatório |

### Tutor e materiais

| ID | O sistema deve | Prioridade |
| --- | --- | --- |
| RF-19 | Ter um tutor por disciplina, com nome, instruções de estilo e nível de ajuda (dica, guiado, completo) | Obrigatório |
| RF-20 | Permitir ao professor bloquear a resolução de questões de listas e provas | Obrigatório |
| RF-21 | Aceitar envio de PDFs e de texto (arquivo TXT/MD ou texto colado), com tipo do material | Obrigatório |
| RF-22 | Processar o material em segundo plano e mostrar o status (pendente, processando, pronto, erro) | Obrigatório |
| RF-23 | Permitir remover um material, apagando também os trechos usados nas respostas | Obrigatório |
| RF-24 | Oferecer uma área de teste para o professor conversar com o tutor antes de liberar aos alunos | Obrigatório |
| RF-25 | Liberar o tutor aos alunos só quando houver ao menos um material pronto | Obrigatório |
| RF-26 | Aceitar DOCX, PPTX e arquivos de código | Desejável |
| RF-27 | Ler PDFs escaneados com OCR | Futuro |

### Acervo: listas, acompanhamento e provas antigas

| ID | O sistema deve | Prioridade |
| --- | --- | --- |
| RF-46 | Guardar cada arquivo uma vez no acervo da disciplina e deixar o professor ligar e desligar onde ele aparece (tutor, listas de exercícios, materiais de acompanhamento, provas antigas), sem enviar de novo | Obrigatório |
| RF-47 | Mostrar ao aluno as listas de exercícios, os materiais de acompanhamento e as provas antigas liberadas, para abrir e baixar | Obrigatório |
| RF-48 | Abrir o arquivo com o tutor ao lado, numa conversa ligada a ele, usando os trechos daquele arquivo nas respostas quando ele está no tutor | Obrigatório |
| RF-49 | Manter um acervo de provas antigas do professor, oculto aos alunos por padrão, que pode ser ligado ao tutor | Obrigatório |

### Chat do aluno

| ID | O sistema deve | Prioridade |
| --- | --- | --- |
| RF-28 | Listar as disciplinas em que o aluno está matriculado | Obrigatório |
| RF-29 | Responder perguntas usando só trechos do material da disciplina em questão | Obrigatório |
| RF-30 | Exibir a resposta em tempo real (streaming) | Obrigatório |
| RF-31 | Mostrar as fontes de cada resposta (material e página) | Obrigatório |
| RF-32 | Formatar código e fórmulas na resposta | Obrigatório |
| RF-33 | Permitir avaliar cada resposta como útil ou não útil | Obrigatório |
| RF-34 | Guardar o histórico e permitir continuar uma conversa | Obrigatório |
| RF-35 | Limitar o número de mensagens por aluno por dia e avisar quando o limite acabar | Obrigatório |
| RF-42 | Identificar se cada mensagem do aluno continua a pergunta anterior (ex.: "e se fosse com while?", "não entendi o passo 2") ou começa um assunto novo | Obrigatório |
| RF-43 | Numa continuação, reescrever a mensagem como pergunta completa usando o histórico da conversa antes de buscar no material; num assunto novo, buscar só com a nova pergunta, sem misturar o contexto anterior | Obrigatório |
| RF-36 | Abrir o trecho citado do PDF ao clicar na fonte | Desejável |
| RF-37 | Funcionar instalado no celular como PWA | Desejável |

### Painéis

| ID | O sistema deve | Prioridade |
| --- | --- | --- |
| RF-38 | Mostrar ao professor alunos ativos, perguntas por dia e assuntos mais perguntados da disciplina | Obrigatório |
| RF-39 | Listar ao professor as perguntas sem fonte e as respostas avaliadas negativamente, sem identificar o aluno | Obrigatório |
| RF-40 | Mostrar ao admin o uso por disciplina (alunos ativos, perguntas, tokens) | Desejável |
| RF-41 | Exportar os dados do painel em CSV | Futuro |

## Regras de negócio

Estas regras valem em qualquer tela e não podem ser desligadas por configuração. Os valores marcados como "proposto" são o ponto de partida do piloto e podem mudar.

| ID | Regra |
| --- | --- |
| RN-01 | Nenhum dado de uma escola aparece para membros de outra escola, nem por erro de filtro no código (isolamento no banco). |
| RN-02 | O aluno só conversa com tutores de disciplinas em que tem matrícula ativa. Desmatriculado, perde o acesso ao chat, mas o histórico continua guardado. |
| RN-03 | O professor só vê e altera as disciplinas às quais foi atribuído. O admin vê todas as da sua escola. |
| RN-04 | O tutor responde com base no material da própria disciplina. Material de outra disciplina, mesmo da mesma escola, nunca entra na resposta. |
| RN-05 | Toda resposta baseada em material mostra a fonte. Quando não há trecho relevante, o tutor diz isso claramente e não inventa uma fonte. |
| RN-06 | Com a opção "não resolver listas e provas" ligada (padrão), o tutor explica o conceito e guia o raciocínio, mas não entrega a resolução final dessas questões. |
| RN-07 | Cada aluno tem um limite de mensagens por dia por escola (padrão no arquivo de limites: 50). O contador zera à meia-noite, horário de Brasília. |
| RN-08 | O painel do professor mostra perguntas e avaliações sem nome ou e-mail do aluno. Apenas números agregados ficam associados à turma. |
| RN-09 | Convites expiram no prazo do arquivo de limites (padrão: 7 dias) e só podem ser aceitos pelo e-mail para o qual foram enviados. |
| RN-10 | O tutor de uma disciplina só fica visível aos alunos depois que ela tiver ao menos um material com status "pronto". |
| RN-11 | Disciplina arquivada fica somente leitura: o aluno vê o histórico, mas não envia perguntas novas. |
| RN-12 | Material removido sai das respostas imediatamente. Respostas antigas continuam no histórico com a indicação "material removido" na fonte. |
| RN-13 | Arquivos aceitos no MVP: PDF com texto selecionável e texto puro (TXT ou Markdown, que vira a página 1 nas fontes), dentro dos limites de tamanho e de páginas do arquivo de limites (RNF-16). |
| RN-14 | Uma conta pode ter papéis diferentes em escolas diferentes, mas um único papel dentro da mesma escola. |
| RN-15 | Nos painéis, só mensagens classificadas como pergunta nova contam como "pergunta"; continuações entram no assunto da pergunta original. Na dúvida, o sistema trata a mensagem como continuação, porque responder fora de contexto atrapalha mais que repetir contexto. O limite diário (RN-07) conta todas as mensagens. |
| RN-16 | Cada disciplina tem um código único na escola (ex.: LP-2027-1) e uma senha guardada como hash. O aluno que informa os dois fica matriculado na hora. Trocar a senha não remove quem já entrou. O professor pode fechar novas entradas a qualquer momento, e as tentativas erradas são limitadas pelo arquivo de limites. |
| RN-17 | As conversas ficam guardadas por 1 semestre (padrão: 180 dias, no arquivo de limites) depois que a disciplina é arquivada. Depois disso o worker apaga as conversas automaticamente; os números agregados do painel continuam. |
| RN-18 | Só arquivo ligado ao tutor entra nas respostas. Desligar do tutor apaga os trechos na hora, como na remoção (RN-12); o arquivo continua nas outras abas. |
| RN-19 | O aluno só vê arquivos publicados (listas, acompanhamento ou prova antiga liberada) de disciplinas com matrícula ativa. Provas antigas ficam ocultas até o professor liberar cada uma. |
| RN-20 | Arquivo em "Provas antigas" conta como prova e arquivo em "Listas" conta como lista para a RN-06, qualquer que seja o tipo escolhido no envio. |
| RN-21 | Todo arquivo do acervo fica em pelo menos um lugar (tutor, listas, acompanhamento ou provas antigas). Tirar de tudo é remover o arquivo. |

## Requisitos não funcionais

As metas abaixo são para o piloto (uma escola, algumas centenas de alunos). Elas definem quando o sistema está "bom o suficiente", e cada uma tem um jeito de ser medida.

| ID | Área | Requisito | Como medir |
| --- | --- | --- | --- |
| RNF-01 | Segurança | Senhas com Argon2, sessão em cookie httpOnly, tokens de acesso de 15 minutos com renovação | Revisão de código |
| RNF-02 | Segurança | Isolamento entre escolas garantido por RLS no banco, além do filtro na aplicação | Teste automatizado com duas escolas passando no CI |
| RNF-03 | Segurança | Limite de tentativas de login (5 por minuto por e-mail e IP) | Teste automatizado |
| RNF-04 | Privacidade (LGPD) | Coletar só nome, e-mail e conversas; informar no cadastro que as perguntas são enviadas a um provedor de IA | Termo de uso aceito no UC-01 |
| RNF-05 | Privacidade (LGPD) | Permitir que o usuário peça a exclusão da conta e das conversas | Fluxo de exclusão testado |
| RNF-06 | Desempenho | Primeiro trecho da resposta em até 3 segundos em 95% das perguntas | Latência registrada em cada mensagem |
| RNF-07 | Desempenho | PDF de 100 páginas pronto em até 5 minutos | Tempo entre "pendente" e "pronto" |
| RNF-08 | Disponibilidade | API sem parada em deploy, com 2 instâncias atrás do balanceador | Health check do Render |
| RNF-09 | Qualidade das respostas | Pelo menos 80% das respostas avaliadas como úteis no piloto | Avaliações do UC-20 |
| RNF-10 | Observabilidade | Cada resposta registra modelo, trechos usados, tokens e custo | Traces no Langfuse |
| RNF-11 | Custo | Custo de IA por aluno ativo por mês visível para o superadmin | Soma de tokens por escola |
| RNF-12 | Usabilidade | Funcionar no celular e no computador, em tema claro e escuro | Teste manual nos dois temas |
| RNF-13 | Acessibilidade | Contraste AA, navegação por teclado e foco visível | Checklist WCAG 2.1 AA |
| RNF-14 | Manutenção | Trocar o provedor de LLM ou de embeddings mudando só variáveis de ambiente | `LLM_BASE_URL` e `EMBEDDING_MODEL` |
| RNF-15 | Idioma | Interface e respostas em português do Brasil | Revisão manual |
| RNF-16 | Manutenção | Todos os limites do sistema ficam num único arquivo de configuração do backend, com um valor padrão para cada um | Revisão de código: nenhum limite fixo fora de limits.py |

### Arquivo de limites

Os limites ficam em `backend/app/config/limits.py`, uma classe de configuração (pydantic-settings). Cada valor tem um padrão e pode ser trocado por variável de ambiente, sem mudar código. O limite de mensagens também pode ser ajustado por escola (coluna `limite_msgs_aluno_dia`); o arquivo define o padrão.

| Limite | Padrão | O que controla |
| --- | --- | --- |
| `MAX_UPLOAD_MB` | 50 | Tamanho máximo de cada arquivo enviado |
| `MAX_PAGINAS_POR_ARQUIVO` | 500 | Páginas de um PDF ou slides de uma apresentação |
| `MAX_ARQUIVOS_POR_DISCIPLINA` | 100 | Materiais que uma disciplina pode ter ao mesmo tempo |
| `TIPOS_ACEITOS` | pdf, txt, md | Formatos aceitos no envio de material |
| `VALIDADE_URL_UPLOAD_MINUTOS` | 15 | Validade da URL pré-assinada para enviar o arquivo ao storage |
| `TAMANHO_TRECHO_TOKENS` | 800 | Tamanho de cada trecho do material (UC-22) |
| `SOBREPOSICAO_TRECHO_TOKENS` | 100 | Sobreposição entre trechos (UC-22) |
| `MSGS_POR_ALUNO_DIA` | 50 | Mensagens que um aluno pode enviar por dia |
| `MAX_CARACTERES_MENSAGEM` | 4000 | Tamanho máximo de uma pergunta |
| `FUSO_LIMITE_DIARIO` | America/Sao_Paulo | Fuso da meia-noite em que o limite diário zera (RN-07) |
| `TRECHOS_POR_RESPOSTA` | 6 | Trechos do material buscados para cada resposta |
| `SIMILARIDADE_MINIMA` | 0.35 | Similaridade mínima para um trecho contar como fonte (RN-05) |
| `TRECHOS_ARQUIVO_ABERTO_POR_RESPOSTA` | 3 | Trechos extras buscados só no arquivo aberto ao lado do chat (UC-27) |
| `SIMILARIDADE_MINIMA_ARQUIVO_ABERTO` | 0.2 | Similaridade mínima desses trechos ("como faço a questão 3?" se parece pouco com o enunciado) |
| `MENSAGENS_HISTORICO_PROMPT` | 10 | Últimas mensagens da conversa usadas no prompt e na reescrita da pergunta (RF-43) |
| `MAX_TOKENS_RESPOSTA` | 1500 | Tamanho máximo da resposta do tutor |
| `MAX_TOKENS_REESCRITA` | 300 | Tamanho máximo da chamada que classifica a mensagem e reescreve a pergunta (RF-42, RF-43) |
| `MAX_CARACTERES_TITULO_CONVERSA` | 80 | Título da conversa (a primeira pergunta, cortada) |
| `MAX_CARACTERES_INSTRUCOES_TUTOR` | 4000 | Tamanho máximo das instruções do professor ao tutor (UC-12) |
| `PERIODOS_PAINEL_DIAS` | 7, 30 | Períodos aceitos no painel da disciplina (UC-16) |
| `MAX_ITENS_PAINEL` | 50 | Itens das listas do painel (assuntos, perguntas sem fonte, avaliações negativas) |
| `TENTATIVAS_LOGIN_POR_MINUTO` | 5 | Tentativas de login por e-mail e IP |
| `TENTATIVAS_CODIGO_POR_MINUTO` | 5 | Tentativas de código e senha de disciplina por aluno e IP |
| `SENHA_DISCIPLINA_CARACTERES` | 6 | Tamanho da senha de acesso gerada para a disciplina e mínimo da senha definida pelo professor (RF-15) |
| `SENHA_MIN_CARACTERES` | 8 | Tamanho mínimo da senha ao criar a conta |
| `VALIDADE_CONVITE_DIAS` | 7 | Prazo para aceitar um convite |
| `VALIDADE_RECUPERACAO_SENHA_MINUTOS` | 60 | Prazo do link de redefinir senha (RF-04) |
| `VALIDADE_VERIFICACAO_EMAIL_HORAS` | 48 | Prazo do link de verificação de e-mail (RF-05) |
| `PEDIDOS_EMAIL_CONTA` | 5 | Pedidos de recuperação de senha ou de reenvio da verificação por e-mail e IP, dentro da janela abaixo |
| `JANELA_PEDIDOS_EMAIL_SEGUNDOS` | 3600 | Janela dos pedidos de e-mail de conta |
| `MAX_CONVITES_POR_ENVIO` | 200 | E-mails que o admin pode convidar de uma vez (lista colada) |
| `RETENCAO_CONVERSAS_DIAS` | 180 | Tempo que as conversas ficam guardadas depois que a disciplina é arquivada |
| `MAX_TENTATIVAS_PROCESSAMENTO` | 3 | Novas tentativas do worker antes de marcar um material como erro |
| `ESPERA_REPROCESSAMENTO_SEGUNDOS` | 30 | Espera antes de processar de novo um material que falhou (cresce a cada tentativa) |
| `JANELA_TENTATIVAS_SEGUNDOS` | 60 | Janela das tentativas de login e de código ("por minuto") |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 15 | Validade do access token (RNF-01) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | 7 | Validade da sessão sem uso antes de pedir login de novo |
| `REFRESH_REUSO_TOLERANCIA_SEGUNDOS` | 30 | Prazo em que um refresh token já trocado só é recusado (corrida entre abas); depois disso, todas as sessões do usuário são revogadas |
| `ESPERA_REENVIO_EMAIL_SEGUNDOS` | 60 | Espera antes de tentar de novo um e-mail que falhou no SMTP (cresce a cada tentativa) |

## Limitações

O ai-teacher é um tutor de apoio ao estudo: ele não substitui o professor, não avalia o aluno e só é tão bom quanto o material que recebe. Estas limitações devem aparecer na apresentação ao professor e no termo de uso.

| Limitação | Por quê | Como o sistema lida |
| --- | --- | --- |
| Pode errar | Modelos de linguagem às vezes erram ou distorcem o conteúdo, mesmo com o material certo | Mostra a fonte de toda resposta, deixa o aluno avaliar e leva as respostas mal avaliadas ao painel do professor |
| Depende do material enviado | O tutor só busca nos arquivos da disciplina | Avisa quando não encontrou o assunto e mostra ao professor o que falta cobrir |
| Não lê PDF escaneado | Imagem de página não tem texto para extrair sem OCR | Marca o material como "erro" e explica o motivo |
| Perde parte de figuras, tabelas e fórmulas | A extração pega o texto; imagens e diagramas ficam de fora | Recomenda ao professor enviar o conteúdo também em texto quando for essencial |
| Não corrige nem dá nota | Avaliação é responsabilidade do professor | Não há função de correção ou nota no sistema |
| Não impede cola | O aluno pode copiar a pergunta da prova; o bloqueio de resolução reduz, mas não elimina, esse uso | Regra RN-06 e instruções do professor; o sistema não é ferramenta de fiscalização |
| Não executa código | O tutor lê e explica código, mas não roda o programa do aluno | A resposta pode estar certa na teoria e o código ainda falhar na máquina do aluno |
| Não conversa entre alunos | Cada conversa é individual | Sem fórum ou chat de turma no MVP |
| Não integra com o sistema acadêmico | Moodle e sistemas da universidade ficam fora do MVP | Turmas e matrículas são cadastradas no próprio ai-teacher |
| Uso limitado por dia | Cada pergunta tem custo de IA | Limite diário por aluno (RN-07), ajustável por escola |
| Depende de um provedor externo de IA | LLM e embeddings rodam fora do sistema | Se o provedor cair, o chat para; o resto do sistema continua funcionando |
| Só texto | Sem voz, imagem enviada pelo aluno ou vídeo no MVP | O aluno digita a pergunta e cola código como texto |

## Fora do MVP e decisões em aberto

### Depois do piloto

- Busca híbrida, reranking e avaliação automática das respostas (Ragas).
- OCR para PDFs escaneados e leitura de imagens dentro dos materiais.
- Integração com Moodle ou com o sistema acadêmico para importar turmas.
- Login com conta Google ou institucional.
- Exercícios e quizzes gerados a partir do material, com correção automática.
- Planos e cobrança por escola.