# genealogia-europeia

Skill para o Claude (e outros agentes) que ajuda a pesquisar antepassados em registos europeus com método de prova: **só assentos lidos à vista, nunca ligar por nomes, dois assentos independentes = «provável»**.

Módulos por país: Portugal, Espanha, França, Itália, Alemanha, Reino Unido e Irlanda, Países Baixos e Bélgica, Polónia, Grécia, Turquia (otomana e república), Noruega.

- `SKILL.md`: método comum e fluxo de trabalho.
- `references/`: um ficheiro por país, calendários e vocabulário, privacidade e termos de serviço, workshop de 45 minutos.
- `scripts/verificar_ligacoes.py`: verifica uma tabela de ligações (grau, fonte, «provável» com 2 assentos, ligação por nomes, possíveis vivos).
- `scripts/conv_calendario.py`: juliano ↔ gregoriano e ordem de grandeza rumi/hijri.
- `tests/`: `python3 -m unittest discover -s tests`.

**English summary.** A method-first genealogy skill for European records. Common rules (read-the-record, never link by name alone, two independent records = "probable"), plus short per-country modules (record types, where they are, language, calendar, name traps, privacy) and two small stdlib-only scripts with tests. Facts are marked verified (v) with the official source or "to confirm" (c). It contains no family data. It respects archive terms of service (no scraping) and GDPR (living people are never published).

Verificado em dezembro de 2026. Endereços e regras mudam: confirma no site oficial antes de afirmar.
