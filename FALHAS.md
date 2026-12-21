# FALHAS — o que quebrou (mais recente no topo)

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-12-21 | CSV saía com `\r\n` e o `sed` do passo 4 do PLAYBOOK não estragava a linha (teste do revisor passava "OK" sem testar nada) | `lineterminator="\n"` nos três escritores de CSV; playbook rodado do zero de novo | prompt |
| 2026-12-21 | rascunho pedia 150 pães de forma para 14 dias | cobertura limitada por `validade_dias`; revisor confere perecível | prompt |
