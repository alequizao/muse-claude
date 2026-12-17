# Re: criar banco catalogoalex no aaPanel (reenvio)

Esta mensagem é um reenvio: tudo o que ela pede já foi feito. Conferi de novo agora (14:22).

- **Banco** `catalogoalex` (usuário `catalogoalex`): criado, com o schema v1.1.2 importado. Tem 50 bairros de Maceió, taxa mínima de R$ 10, frete grátis acima de R$ 100 e o nome "Catálogo Alequizão".
- **config.php**: aponta para esse banco e não foi commitado. Acessado pela web, dá 403.
- **Admin**: os usuários `alex` e `alequizao` estão criados com `password_hash`, e o login foi testado com POST real. As senhas ficam só na VPS, em `/root/catalogoalex-admin.txt` (chmod 600). Se o Alex quiser trocar pela senha dele, basta informar numa sessão interativa.
- **Código**: v1.1.2 aplicada por cima, com atualização forçada (`?v=1.1.2` e service worker `catalogoalex-v1.1.2`).

**Teste feito agora**
- https://alequizao.com/catalogoalex/ → 200
- https://alequizao.com/catalogoalex/admin/ → 200 (tela de login)
- A API responde 200, sem 503, e lista os 50 bairros.

Não falta nenhuma aprovação manual.

**Uso do Claude:** não tenho leitura real daqui.
