# ADR-0008 — SeaweedFS como Object Storage S3 de desenvolvimento

- Situação: Aceita (substitui a escolha do MinIO no [ADR-0005](0005-media-storage.md) e no [ADR-0006](0006-local-development-environment.md))
- Data: 06/12/2026

## Contexto

O ambiente de desenvolvimento e a CI usavam a imagem `minio/minio`. Em 06/12/2026 o job de backend da CI falhou na etapa que inicia o storage (`docker run` com código de saída 125), e a consulta à API do Docker Hub mostrou que o repositório `minio/minio` não existe mais. A resposta foi "object not found" inclusive para a tag `latest`. O mesmo problema impediria o serviço `storage` do Docker Compose de iniciar.

A aplicação depende apenas da API S3 por meio da interface `MediaStorage` e do Boto3, então o servidor de desenvolvimento pode ser trocado sem alterar o código.

## Alternativas consideradas

| Opção | Observação |
|---|---|
| SeaweedFS (`chrislusf/seaweedfs`) | Imagem oficial mantida, gateway S3 integrado, credenciais por variáveis de ambiente e suporte a política de bucket |
| RustFS (`rustfs/rustfs`) | Imagem mantida; projeto mais recente |
| Garage (`dxflrs/garage`) | Imagem mantida; exige configuração de layout do cluster antes do uso |
| Servidor `moto` | Simulador para testes, sem persistência adequada ao ambiente de demonstração |

## Decisão

- Usar `chrislusf/seaweedfs:4.56` (versão fixada) no Docker Compose e na CI, com `weed server -s3`.
- As credenciais vêm de `S3_ACCESS_KEY_ID` e `S3_SECRET_ACCESS_KEY` (repassadas como `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY`). Sem credenciais válidas, a escrita é recusada.
- A porta S3 do container (8333) é publicada na porta 9000 do host (`STORAGE_HOST_PORT`), então `S3_ENDPOINT_URL`, `MEDIA_PUBLIC_BASE_URL` e a origem de mídias da CSP não mudam para quem executa o backend fora do container.
- A política de leitura pública restrita ao prefixo `restaurants/`, aplicada pelo backend quando `S3_AUTO_CREATE_BUCKET=true`, é respeitada pelo SeaweedFS.

## Verificação realizada

Com o binário `weed` 4.56 executado localmente (a mesma versão da imagem) e o adaptador `S3MediaStorage` do projeto:

- criação idempotente do bucket e aplicação da política;
- leitura anônima de `restaurants/…` retornou 200 com `Content-Type` e `Cache-Control` corretos;
- leitura anônima fora do prefixo e listagem do bucket retornaram 403;
- escrita anônima e escrita com credenciais inválidas foram recusadas;
- testes `tests/integration/test_storage_s3.py` aprovados.

A imagem Docker em si não pôde ser executada nesta máquina (ver registro de problemas). A primeira execução real da imagem ocorre na CI.

## Consequências

- Não há console web equivalente ao do MinIO. As mídias podem ser inspecionadas pela área administrativa ou por qualquer cliente S3.
- Em produção continua valendo qualquer provedor S3 com o bucket provisionado externamente (`S3_AUTO_CREATE_BUCKET=false`).
