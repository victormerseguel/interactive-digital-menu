# ADR-0007 — Mídias de demonstração geradas localmente

- Situação: Aceita
- Data: 06/12/2026

## Contexto

O seed precisa de fotografias e vídeo de demonstração com uso permitido. Não há acervo próprio de fotografias disponível no momento.

## Decisão

- As mídias do seed são geradas por script (`backend/scripts/generate_demo_media.py`): ilustrações vetoriais rasterizadas com Pillow e um vídeo curto MP4 (H.264, sem áudio) produzido com ffmpeg a partir dessas imagens.
- As mídias geradas ficam versionadas em `backend/seed_media/`, para que o seed funcione sem ffmpeg.
- O conteúdo é identificado como ilustrativo e pode ser substituído por fotografias próprias do estabelecimento pela área administrativa.

## Consequências

- Licença de uso garantida (autoria própria).
- Visual menos realista que fotografias reais. A substituição por fotos próprias é recomendada antes das rodadas de validação externa.
