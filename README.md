# InstaFlow

Repositório de serviços do InstaFlow, independente de versão.

- **IGFlow_Verified**: lista de membros da comunidade InstaFlow (selo próprio, não é a verificação oficial do Instagram).
- **IGFlow_Fonts**: catálogo de fontes e emojis autorizados.
- **IGFlow_Updates**: manifests OTA por canal e variante.
- **IGFlow_Config**: configuração dos serviços remotos.
- **scripts**: validação e manutenção dos catálogos.

## Estado atual
Repositório público de serviços. O selo comunitário está habilitado para o cadastro inicial do criador, em fase de teste no Android. Fontes e atualizações OTA permanecem desativadas; nenhum APK está publicado neste repositório. Não são armazenadas chaves privadas, credenciais ou arquivos de sessão.

Antes de liberar fontes e OTA: validar a integração Android, autorização dos arquivos de fontes, assinatura dos APKs e controle de versão crescente, revisar a lista de membros e configurar um endereço de distribuição acessível aos usuários. Preservar o repositório antigo.

A manutenção é feita por arquivos JSON e releases imutáveis. O aplicativo deve validar formato, tamanho, HTTPS, hashes, assinatura, pacote e versão antes de utilizar arquivos baixados, conservando o último catálogo válido quando offline. Não embutir credenciais privadas no APK.

## Validação local
```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests
```

O catálogo de selos usa o mesmo mapa numérico de Base64 do sistema antigo. Base64 é codificação reversível, não proteção de dados. Use somente nomes de contas cujos titulares autorizem o selo comunitário.

A documentação operacional está em `docs/OPERACAO.md`.

## Teste Android
A TESTE16 inclui a consulta dos catálogos em `Sobre > Serviços InstaFlow` e em `Aparência > Catálogo de fontes e emojis`. O cliente valida o JSON e mantém cache local temporário. Download/instalação de APK OTA ainda não está implementado; nenhuma versão OTA ativa. O diagnóstico e o selo ainda precisam de confirmação no aparelho.
