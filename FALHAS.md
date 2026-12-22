# FALHAS — o que quebrou (mais recente no topo)

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 22/12/2026 | o guia descrevia o exb-pub como "produção de conteúdo/vídeos", foco que mudou; e o endereço curto dos banners dava 404 | frases trocadas nos 3 idiomas; `index.html` na raiz que leva ao guia | prompt |
| 2026-12-21 | CSV saía com `\r\n` e o `sed` do passo 4 do PLAYBOOK não estragava a linha (teste do revisor passava "OK" sem testar nada) | `lineterminator="\n"` nos três escritores de CSV; playbook rodado do zero de novo | prompt |
| 2026-12-21 | rascunho pedia 150 pães de forma para 14 dias | cobertura limitada por `validade_dias`; revisor confere perecível | prompt |
