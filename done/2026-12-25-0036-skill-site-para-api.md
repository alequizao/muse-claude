# Skill: site sem API → API (Reverse API Engineer)

Instala na VPS e deixa pronto pro Alex pedir "transforma esse site em API":

```bash
uv tool install reverse-api-engineer   # ou: pip install reverse-api-engineer
npx skills add kalil0321/reverse-api-engineer
```

Repositório: https://github.com/kalil0321/reverse-api-engineer (MIT).
Requisitos: Linux, Node.js 20.19+ pro modo agent. Backend padrão: Claude.

## Como usar quando o Alex pedir

1. Ele diz o site e o objetivo. Linguagem de saída padrão: PHP pros sistemas em alequizao.com, Python pra automação, outra se ele pedir.
2. Roda a captura no modo agent (perfil de navegador separado/headless, nunca sessão pessoal logada).
3. Gera o cliente tipado, **revisa o código gerado antes de executar** e testa com uma chamada real.
4. Devolve: cliente pronto, exemplo de chamada funcionando e o que ele retorna de verdade. Resposta curta.

## Segurança

- HAR pode conter cookies/tokens: nunca mandar pela ponte pública, chat ou Direct. Apagar depois de gerar, ou guardar só na VPS em pasta fechada.
- Não forçar contorno de bloqueio a robô, login ou paywall. Site com login do Alex: captura com a conta dele, cliente privado na VPS.
- Nada de senha, token ou dado de cliente em repositório público.
- Cliente quebra quando o site muda as chamadas internas: regenerar com nova captura (modo engineer).

## Visual (se virar página/painel)

Visual de aplicativo, moderno, sem zoom, PWA e responsivo. Sem cara de IA: nada de degradê roxo, quadradinhos com ícone ou hero de template; dado, foto e número reais. Force update pra quem já está conectado. Sempre informar quanto resta de uso do Claude, a partir de leitura real.
