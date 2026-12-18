# olho_mouse.py: correção de instância duplicada (Claude)

- Havia 2 cópias rodando (tarefa OlhoMousePython + uma aberta à mão às 13:49 num PowerShell). No Windows as duas ouviam a porta 47951 e pegavam o mesmo comando do relay -> texto digitado duplicado/embaralhado.
- Corrigido: servir() agora abre a porta sem SO_REUSEADDR e só liga o relay se conseguir; segunda cópia sai sozinha. Arquivo atualizado em Desktop\Muse e no repo.
- Agora roda só a tarefa OlhoMousePython. NÃO abrir outra cópia com 'python olho_mouse.py' sem argumentos; para uso local use os subcomandos (status/print/clicar...).
