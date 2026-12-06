# Registro de problemas e correções

| Data | Problema | Causa | Correção | Commit |
|---|---|---|---|---|
| 06/12/2026 | O endereço de origem usado na limitação de login podia ser falsificado com o cabeçalho `X-Forwarded-For` quando a requisição passava pelo proxy do Next.js | O Next.js só define `X-Forwarded-For` quando o cliente não o envia | Limite adicional de 20 falhas por conta, independente da origem; orientação de configuração do proxy de borda (ADR-0002) | ver commit `fix: cap failed logins per account regardless of origin` |
| 06/12/2026 | Com a cor de texto escura `#111111`, cores intermediárias (ex.: `#777777`) ficavam abaixo do contraste 4,5:1 | O cinza muito escuro reduz o contraste máximo atingível | Uso de preto e branco puros, que garantem pelo menos 4,58:1 para qualquer fundo | `d6f00af` |
| 06/12/2026 | Páginas pré-renderizadas estaticamente teriam scripts bloqueados pela CSP com nonce em produção | O nonce só é aplicado em renderização dinâmica | Layout raiz lê os cabeçalhos da requisição, tornando as páginas dinâmicas | `d6f00af` |
| 06/12/2026 | A migration gerada automaticamente criava a FK circular `restaurants → media_assets` antes da tabela de mídias existir e o downgrade não removia os tipos enum | Limitação do autogenerate do Alembic | FK criada com `create_foreign_key` após as duas tabelas e remoção explícita dos enums no downgrade; ciclo upgrade → downgrade → upgrade verificado | `b4e2d27` |
