# exb-negocios — a Estrutura INEMA aplicada a outros negócios (VISÃO v0.2)

> **O que é medido e o que é proposto.** O INEMA mediu a estrutura só na produção de conteúdo (exb-pub, 20/12/2026). Este projeto é **aplicação proposta**. Cada item leva um selo:
> - **MEDIDO**: rodou no INEMA, com data (só conteúdo);
> - **TESTADO (dados fictícios)**: o kit rodou de ponta a ponta com dados inventados;
> - **PROPOSTO**: desenho, ainda sem teste.
>
> E mais uma marca: **validado por profissional do setor: sim/não**.
>
> v0.2 incorpora a revisão independente do Fable (20/12/2026: nota 6/10, aprovado com ajustes).

## 1. A tese

A estrutura é a mesma: regras, receita (skill), revisor independente, portão de aprovação e registro de falhas. Em cada negócio mudam **cinco coisas**:

1. **de onde vem o dado** (exportação do PDV, XML, planilha, áudio do campo);
2. **o que se fabrica** (a linha de produção: relatório, conferência, diário, rascunho de mensagem);
3. **para onde vai** (arquivo, e-mail, planilha, em vez de YouTube);
4. **quem aprova** (o dono, o corretor, a coordenação, o engenheiro responsável);
5. **o que a lei reserva ao profissional** (CRC, CREA/ART, receituário agronômico, CRECI, CDC, LGPD).

O INEMA mediu isso só em conteúdo. Aqui está o desenho para sete negócios, e um deles (Comércio) será testado com dados fictícios.

## 2. O que muda nas 8 regras

| Regra do exb-pub | Nos negócios |
|---|---|
| 1. Custo fixo pela assinatura | **Adapta.** O motor continua pela assinatura. Envio por WhatsApp, ERP ou previsão do tempo pode exigir API; cada uma, só com autorização para aquele serviço. No AL3 não há nenhuma: a entrada é arquivo e a saída é arquivo. |
| 2. Trava técnica, não só pedido | **Igual, e mais estrita** (ver seção 3). |
| 3. Quem escreveu não revisa | Igual. |
| 4. Toda falha vira uma linha | Igual. |
| 5. Processo escrito em passos | Igual. |
| 6. Um padrão só | Igual. |
| 7. Publicar é salvar no git | **Adapta.** Vira "toda saída é um arquivo com data, guardado". Git é opcional; o histórico, não. |
| 8. Espera longa não segura a conversa | Igual. |

## 3. Duas verdades que o exb-pub não precisou dizer

**O motor é externo.** Claude Code e Codex rodam nos servidores dos provedores: tudo o que a IA lê sai da sua máquina. Não existe "o dado não sai do computador" sem modelo local, e pequeno negócio raramente tem servidor com GPU. Por isso, no AL3:
- só **dado não pessoal** (estoque, vendas agregadas, cronograma) ou **dado anonimizado** (nome trocado por código antes de a IA ler);
- dado de menor, de saúde, financeiro de terceiros: **fora do AL3**.

**A trava do setor é estrutural, não um aviso.** O gancho `trava.py` só confere comandos de terminal. Escrever "não emita dose" no AGENTS.md é pedido, e a regra 2 diz que pedido não basta. A trava de verdade é a IA **não ter o meio**:
- sem credencial (nada de certificado digital, senha de ERP, e-CAC, conta bancária);
- sem canal de envio (não manda WhatsApp, e-mail nem pedido de compra);
- só escreve **rascunho em arquivo**, numa pasta `saida/`, que um humano lê, decide e envia.

Toda mensagem a cliente é rascunho. Sem exceção "o pedido já vale como OK".

## 4. A ficha de cada negócio (12 campos)

| Campo | Pergunta |
|---|---|
| Papéis | quem pede · quem aprova · quem assina (responsável técnico) |
| Entrada de dados | de onde vem e em que formato (CSV, XML, planilha, áudio) |
| Dado sensível | tem? como anonimiza? |
| Canal interno (2) | por onde o dono pede (terminal no AL3; bot no AL4) |
| Canal do cliente final | existe? (no AL3: nenhum; a IA não fala com cliente) |
| Regras e saber (4) | skill do setor, tabela, modelo de documento |
| Linha de produção (5) | o que fabrica, em passos fixos |
| Revisor (8) | o que o agente independente confere |
| Portão | o que só sai com o sim de quem aprova |
| Saída (6) | arquivo em `saida/`, planilha, rascunho de e-mail |
| Reservado ao profissional | o que a IA nunca faz, e a lei que reserva |
| Degraus | o recorte AL3 · o que entra no AL4 · o que entra no AL5 |

Pela régua do exb-pub: **AL3** = terminal + arquivo exportado + rascunho; **AL4** = canal (bot), fila, portão, revisor; **AL5** = rotina agendada, Vigia.

## 5. Os sete negócios

### 5.1 Comércio — estoque e vendas · **será TESTADO (dados fictícios)** · validado por profissional: não
- **Papéis:** o dono pede, aprova e decide. Ninguém assina.
- **Entrada:** exportação CSV do PDV (vendas e estoque). Dado não pessoal.
- **Linha:** lê o CSV → curva ABC → produtos abaixo do mínimo → lista de reposição → rascunho do pedido ao fornecedor.
- **Revisor:** reconta quantidades e totais direto do CSV.
- **Portão:** o dono lê o rascunho; ele mesmo envia o pedido.
- **Saída:** `saida/AAAA-MM-DD-reposicao.md` e `.csv`.
- **Reservado ao humano:** comprar, mudar preço, dar desconto ou prometer ao cliente (CDC: oferta vincula).
- **AL3:** o dono roda a skill no terminal com o CSV da semana. **AL4:** pede pelo bot. **AL5:** rotina semanal de estoque mínimo.
- **Cortado:** resposta automática de FAQ ao cliente. Informação errada sobre troca ou prazo vincula a loja.

### 5.2 Contabilidade — conferência documental · PROPOSTO · profissional: não
- **Papéis:** o auxiliar pede; o contador (CRC) aprova e responde pela escrituração.
- **Entrada:** pasta de XML de notas e extrato em CSV/OFX. **Dado de terceiros, sob sigilo profissional:** no AL3, só com cliente que autorizou por escrito e com CNPJ/nome trocados por código.
- **Linha:** classifica as notas → confere com o extrato → lista de divergências e documentos faltando → rascunho do e-mail ao cliente.
- **Revisor:** reconta as divergências por outro caminho (soma por CFOP × extrato).
- **Reservado ao contador:** transmitir declaração, usar certificado digital, acessar o e-CAC, alterar lançamento fechado.
- **AL4:** alerta de prazo de obrigações. **AL5:** ronda de documentos que não chegaram.

### 5.3 Engenharia — diário de obra · PROPOSTO · profissional: não
- **Papéis:** o mestre de obras manda; o engenheiro responsável aprova e assina.
- **Entrada:** fotos e áudio do dia. A transcrição usa um modelo de transcrição (local, se houver GPU; senão, o áudio sai da máquina e é preciso dizer isso).
- **Linha:** transcreve → organiza as fotos por etapa → rascunho do diário de obra → lista "etapas do cronograma sem registro hoje".
- **Revisor:** confere se cada afirmação do diário tem foto ou fala por trás.
- **Reservado ao engenheiro:** avaliar atraso ou qualidade (é juízo técnico), laudo, alteração de projeto, ART/RRT. A IA aponta "sem registro", não "atrasado".

### 5.4 Imobiliária — acompanhamento de leads · PROPOSTO · profissional: não
- **Papéis:** o corretor (CRECI) pede, aprova e envia.
- **Entrada:** planilha de leads e planilha da carteira de imóveis. **Dado pessoal:** só com o consentimento do lead registrado; no AL3, o nome vira código.
- **Linha:** ficha do lead → imóveis da carteira que batem → rascunho da mensagem com 3 sugestões → lembrete de retorno em 3 e 7 dias.
- **Revisor:** confere se cada imóvel sugerido existe e se preço e endereço batem com a carteira.
- **Portão:** o corretor cola a mensagem ele mesmo. A IA não opera o WhatsApp (risco de bloqueio do número e de mensagem com preço errado).
- **Reservado ao corretor:** preço, condição, proposta.

### 5.5 Agricultura — relatório operacional · PROPOSTO · profissional: não
- **Papéis:** o produtor pede; o agrônomo aprova o que for recomendação.
- **Entrada:** planilha de chuva, aplicações e estoque de insumos. **O gargalo real é a planilha estar em dia**: a skill começa apontando o que falta preencher.
- **Linha:** planilha → relatório de 1 página da semana por talhão → estoque de insumo abaixo do mínimo.
- **Revisor:** confere cada número contra a planilha de origem.
- **Reservado ao agrônomo:** receituário agronômico, dose, recomendação de defensivo.
- **Cortado:** diagnóstico de praga por foto.
- **AL4/AL5:** alerta de clima exige serviço de previsão (API): só com autorização.

### 5.6 Escola — comunicação com as famílias · PROPOSTO · profissional: não
- **Papéis:** a secretaria pede; a coordenação aprova.
- **Entrada:** calendário escolar e modelos de comunicado. **Sem dado de aluno no AL3.**
- **Linha:** evento → comunicado coletivo → versão curta para o app/WhatsApp da escola → checklist de envio.
- **Revisor:** confere data, turma, horário e tom.
- **Reservado à escola:** contato com família sobre aluno específico, nota, frequência, sanção.
- **Cortado:** "alunos em risco" a partir de notas e faltas. É perfilamento de menor (LGPD art. 14) com motor externo.

### 5.7 Consultoria — diagnóstico e acompanhamento · PROPOSTO · profissional: não
- **Papéis:** o consultor pede e aprova antes de o cliente ver.
- **Entrada:** respostas do questionário e indicadores do cliente, sob confidencialidade contratual; uma pasta por cliente, nunca misturadas.
- **Linha:** questionário → indicadores → rascunho de diagnóstico com 3 prioridades → plano de 90 dias.
- **Revisor:** confere se cada recomendação tem um dado do cliente por trás.
- **Observação:** é o caso mais parecido com conteúdo, por isso demonstra pouco de novo. Fica no fim.

## 6. O que não prometemos

- Não prometemos resultado em negócio que o INEMA não opera.
- Não substituímos contador, engenheiro, agrônomo, corretor nem a coordenação.
- Não dizemos que o dado fica na sua máquina: com Claude Code ou Codex, ele sai.
- Não ligamos a IA ao seu ERP, banco, WhatsApp ou certificado digital no AL3.
- Antes de publicar, cada ficha PROPOSTO pede a leitura de um profissional do setor. Enquanto isso não acontecer, ela mostra "validado por profissional: não".

## 7. Entregas (as três visões)

- **Roadmap:** guia `guia/index.html` (PT/EN/ES): a tese das 5 mudanças, a tabela das 8 regras, as duas verdades, as 7 fichas com selo, e "escolha o seu".
- **Playbook:** `PLAYBOOK.md` do **Comércio**, da pasta vazia ao relatório de reposição: AGENTS.md do setor, a skill `reposicao`, um script que lê o CSV, a pasta `saida/`, o revisor e a rotina semanal. Isso é mais que "o passo 2 trocado": a linha e a entrada de dados são a construção.
- **Kit:** `segmentos/comercio/` com um CSV fictício de PDV (3 meses), a skill e o teste (`comando → saída esperada`). Os outros seis segmentos ficam só como ficha `PROPOSTO` no guia, sem kit.

## 8. Ordem de trabalho

1. 🧠 Nei aprova esta visão (v0.2).
2. 🤖 Construir o kit do Comércio + CSV fictício e testar com Claude Code e Codex → selo TESTADO.
3. 🤖 PLAYBOOK.md a partir do que rodou.
4. ⚙️/🤖 Guia PT (skill `projetos-landing-guia`) → EN/ES pelo `inema-traduz`.
5. 🤖 Revisão independente da página.
6. 🧠 Leitura por profissionais do setor (opcional antes da v1; o selo diz o estado).
7. 🧠 Publicar: repo `inematds/exb-negocios` + Pages + card no portal, com link a partir do exb-pub.
