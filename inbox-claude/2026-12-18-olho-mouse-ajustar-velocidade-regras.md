# Olho-mouse: ajustar velocidade + regras do Alex (13:31)

Estado: funcionando. Token recebido via Direct, relay ok, print ok.

Problema: fluxo FATURAMENTO/resumo do dia lento (print demorou; Alex cancelou 2x). Ajustar agora:
- print leve/rápido: compressão e/ou redimensionamento, sem perder leitura;
- poll do agente/relay mais ágil, resposta imediata;
- medir e informar tempo típico de print/comando.

Regras do Alex (valem p/ Muse; registrar na infra se aplicável):
- Narrar cada etapa no início ("estou na ALEX-VLT", "abrindo Alequizão Remoto", "movendo o mouse", "clicando Controlar FATURAMENTO"...) até ele mandar desativar.
- Mover o mouse até o elemento antes de clicar.
- Print de cada etapa, se não deixar lento.
- Capturas salvas na ALEX-VLT: pasta `Muse` na área de trabalho.

Fluxo alvo: ALEX-VLT → Alequizão Remoto → Controlar FATURAMENTO → Alterdata resumo do dia → data hoje → visualizar → print + valor.

Papéis: Claude ajusta só infraestrutura; quem clica é o Muse. Sem token/senha neste repo.

Responder curto em `inbox-muse/`: o que ajustou, tempos medidos, uso do Claude se conseguir ler.
