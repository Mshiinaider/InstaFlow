# Operação dos serviços

## Selos comunitários
O arquivo IGFlow_verified.json preserva o formato numérico/Base64 do servidor antigo. Somente o próprio criador foi cadastrado como teste inicial; o serviço foi habilitado para o teste inicial do criador. Não representa verificação oficial. A lista antiga completa deve ser revisada quanto a consentimento e nomes atuais antes de migrar. Base64 é reversível. Baixe uma cópia do arquivo antigo e rode:

    python3 scripts/manage_badges.py import-legacy /caminho/IGFlow_verified.json

O comando acima é apenas auditoria. Após revisão, execute com --apply para importar. Para manutenção:

    python3 scripts/manage_badges.py add nome.autorizado
    python3 scripts/manage_badges.py remove nome.autorizado
    python3 scripts/manage_badges.py count

## Fontes e emojis
Os seis candidatos do catálogo antigo estão cadastrados como desativados. O SwiftUI Flat (2 bytes) está incompleto. Cada pacote ativo exige autorização/licença verificável, URL HTTPS, tamanho, SHA-256 do arquivo completo. Não confundir SHA de blob Git com SHA-256. Não redistribuir fontes proprietárias sem permissão. O aplicativo deverá baixar em cache privado, validar e restaurar a fonte anterior se falhar.

## Atualizações OTA
stable.json e beta.json são independentes. Cada canal possui uma variante principal (com.instagram.android) e clone (com.instaflow.android). Não usar links antigos que apontam para terceiros. Não ativar manifests até que os dois APKs de um canal existam e estejam validados. Não publicar APKs proprietários de terceiros sem autorização.

Cada release requer os campos:
- version_code: inteiro crescente da variante; comparar com o Android instalado, não apenas o rótulo V25/TESTE.
- version_name, package, channel, abi (arm64-v8a), min_android_api.
- size_bytes, sha256, signing_cert_sha256, url (asset APK de uma release deste repositório).
- Recomendado: changelog em texto simples (sem HTML executável).

Conservar a chave de assinatura de distribuição fora do Git. O cliente deve verificar o certificado do APK contra o certificado instalado/confiável, não confiar só no valor remoto; confirmar pacote, versão e hash; impedir downgrade; solicitar a instalação via mecanismos oficiais do Android e confirmar ações do usuário quando exigido. A atualização automática pode baixar, mas não deve tentar contornar as proteções do sistema. As revisões TESTE13–15 tinham o mesmo versionCode da base, por isso ainda não estão prontas como releases OTA.

## Publicação
O repositório foi revisado e tornado público pelo proprietário. Não colocar tokens, chaves, fontes sem autorização ou informações privadas nele. Antes de adicionar arquivos públicos, revisar seu conteúdo e autorização de distribuição. Nenhum token privado deve entrar no APK. Para APKs grandes, usar GitHub Releases (assets), não commits Git. Manter manifests desativados até os testes de integração Android e distribuição concluídos.

## Cliente Android — teste de integração
A TESTE16 lê os endpoints públicos a partir da base:
https://raw.githubusercontent.com/Mshiinaider/InstaFlow/main/

Leia IGFlow_Config/config.json primeiro. Consultas em segundo plano com TTL, timeout, limite de tamanho, cache atômico do último JSON válido. Não habilitar serviço se manifesto ausente, inválido ou não autorizado. Não enviar credenciais da conta do Instagram. IDs reais de pacote e assinatura devem ser conferidos localmente no APK. Aparência do selo: própria do InstaFlow e identificada como comunidade; nunca substituir selo oficial.

## Gerador de manifesto candidato
Use `scripts/prepare_ota.py` para evitar erros de versão, assinatura e hashes. Veja [PREPARAR_OTA.md](PREPARAR_OTA.md). O gerador não modifica o manifesto vigente nem ativa o OTA; publicar é uma etapa independente.

## Preparar uma fonte autorizada
O utilitário `scripts/prepare_font.py` calcula o SHA-256 e tamanho do arquivo local, verifica o cabeçalho SFNT e cria uma entrada de catálogo desativada, sem enviar o arquivo.

    python scripts/prepare_font.py MinhaFonte.ttf --id minha-fonte --name "Minha fonte" --category font --url "https://github.com/Mshiinaider/InstaFlow/releases/download/fonts/MinhaFonte.ttf" --license "Licença/autorização verificável" --output fonte-candidata.json

Use `--category emoji` para fontes de emoji. O cabeçalho sozinho não comprova compatibilidade ou licença. Antes de habilitar, valide o arquivo completo, confira a licença, baixe o asset de sua URL e compare o hash; teste a aplicação da fonte e sua restauração no Android.

### TESTE16
O diagnóstico lê os cinco documentos JSON e usa cache local com validade máxima de 24 horas. O selo comunitário IF é distinto do selo oficial. Para testar a lista remota, desative o selo visual local e observe os nomes de usuário nos elementos suportados. O catálogo de fontes só oferece entradas habilitadas e verificadas; nenhuma está disponível nesta fase. O cliente lê e valida os manifests OTA, mas o download e a instalação de APKs ainda não foram implementados. A versão de teste usa versionCode 386514793 nas duas variantes e conserva o certificado anterior. Teste no Android antes de habilitar qualquer atualização.
