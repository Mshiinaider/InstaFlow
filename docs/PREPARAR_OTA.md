# Preparar uma atualização OTA real

O utilitário `scripts/prepare_ota.py` recebe os APKs anteriormente instalados e os novos APKs (Principal e Clone). Ele usa **Android SDK Build Tools** (`aapt2` e `apksigner`) para validar o pacote, ABI, versão, assinatura e integridade, calcula SHA-256 e gera um JSON candidato **desativado**.

Exemplo:

    python scripts/prepare_ota.py --channel beta --tag teste16 \
      --principal InstaFlow-Principal.apk --clone InstaFlow-Clone.apk \
      --previous-principal Principal-anterior.apk --previous-clone Clone-anterior.apk \
      --output beta-candidato.json

Se necessário, use `--aapt2` e `--apksigner` com os caminhos dos executáveis locais. No Windows, rode em uma linha ou use o mecanismo de continuação de linha do PowerShell.

O comando recusa APKs com certificado diferente, pacote incorreto, versão sem incremento, versão inferior ao manifesto atual ou assinatura não verificada. O arquivo de saída não substitui a configuração em produção.

## Roteiro para publicar
1. Usar a próxima versão com versionCode realmente crescente, para ambas as variantes.
2. Testar instalação sobre versão anterior e login, notificações, chamadas, Stories, Reels e Direct.
3. Revisar o JSON candidato. Hospedar somente APKs cuja distribuição esteja autorizada, como assets de uma release GitHub.
4. Confirmar que os links públicos baixam exatamente o arquivo esperado (tamanho, SHA-256 e assinatura).
5. Testar a integração Android e só então habilitar o canal beta e a flag OTA. Manter stable desativado até aprovação do beta.
6. Para atualização, o aparelho precisa conferir novamente todos os dados, usar o instalador do Android e respeitar as confirmações do sistema.

Não enviar chaves, senhas, credenciais de acesso, fontes sem licença ou APKs não autorizados ao GitHub.
