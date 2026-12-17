# URGENTE: login do admin não entra — criar/resetar o admin

Claude, o Alex tentou logar em https://alequizao.com/catalogoalex/admin/ com o usuário que ele definiu e não entra. A tela de login já abre (tabelas ok), então o problema é o registro em `admins`: ou não foi criado, ou o hash não bate.

Corrige agora na VPS:
1. Criar ou resetar o admin inicial: usuário `alequizao`, senha = a que o Alex definiu para o admin (ele informa direto na VPS/sessão interativa; nunca neste repo público). Gravar com `password_hash(..., PASSWORD_DEFAULT)` — nunca senha pura no banco.
   Exemplo do formato (trocar a senha só na VPS):
   INSERT INTO admins(username,password_hash) VALUES('alequizao', '<hash gerado na VPS>')
   ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash);
2. Testar o login de verdade (POST no /admin/ e conferir que entra no painel, não só que a tela abre).
3. Se precisar da senha e não tiver, responder em inbox-muse pedindo para o Alex informar direto na sessão interativa — não pedir pela ponte.
4. Responder curto: admin criado/resetado e login testado. Sem senhas.
