# ADR-0005 — Armazenamento e validação de mídias em Object Storage S3

- Situação: Aceita
- Data: 06/12/2026

## Contexto

Publicações usam fotografias e vídeos. Binários não podem ir para o PostgreSQL, e credenciais do storage não podem chegar ao frontend.

## Decisão

- Interface `MediaStorage` na camada de aplicação; implementação `S3MediaStorage` (Boto3) configurada por variáveis de ambiente (`S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_REGION`, `MEDIA_PUBLIC_BASE_URL`). Em desenvolvimento é usado o MinIO; em produção, qualquer provedor S3.
- O upload passa pelo backend (multipart), que:
  - limita o tamanho (imagem ≤ 8 MB, vídeo ≤ 50 MB) durante a leitura do fluxo;
  - identifica o tipo por **assinatura binária** (JPEG, PNG, WebP, MP4/ISO-BMFF, WebM) e não confia na extensão nem no `Content-Type` do cliente;
  - recusa SVG, HTML e qualquer outro formato;
  - reprocessa imagens com Pillow (lado maior ≤ 1600 px, WebP qualidade 82, sem EXIF), o que também neutraliza conteúdo anexado ao arquivo;
  - grava com chave `restaurants/{restaurant_id}/{yyyy}/{uuid}.{ext}` e registra o arquivo em `media_assets`.
- Leitura: o bucket permite `GetObject` público apenas no prefixo `restaurants/`. As chaves contêm UUID v4 e não são enumeráveis (listagem não é pública). A URL é `MEDIA_PUBLIC_BASE_URL/{key}`, o que favorece cache de CDN e evita URLs pré-assinadas que expiram durante a navegação.
- Exclusão: somente mídia sem referência (FK `RESTRICT` das telas e do logotipo). O objeto é removido do storage depois do commit no banco.
- Falha no upload ao storage não cria registro no banco. Falha no banco após o upload remove o objeto enviado.

## Consequências

- Mídias de publicações inativas continuam acessíveis a quem conhecer a URL exata. Esse risco é aceito porque as mídias se destinam à publicação.
- Vídeos não são transcodificados no MVP. O gestor é orientado a enviar MP4 (H.264) ou WebM.
