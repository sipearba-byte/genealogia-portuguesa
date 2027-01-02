# genealogia-portuguesa

Uma skill para o Claude (e outros agentes de IA) que ajuda a pesquisar antepassados em registos portugueses: continente, Madeira e Açores.

*English version: [README.en.md](README.en.md)* · Licença MIT · [O que mudou](CHANGELOG.md)

**Diz ao Claude o nome dos teus avós e a terra deles. Ele ajuda-te a achar os assentos, a lê-los e a não ligar a pessoa errada.**

![A skill em 40 segundos, com uma família inventada](docs/demo.gif)

[Instalar](#instalar) · [Começar](#usar) · [Ver um exemplo](#exemplo) · [Privacidade](#privacidade-e-ética)

## Experimentar sem instalar nada

Abre uma conversa no Claude ou no ChatGPT e cola isto:

```
Quero descobrir os meus antepassados portugueses. Abre e segue este método:
https://raw.githubusercontent.com/sipearba-byte/genealogia-portuguesa/main/genealogia-portuguesa/SKILL.md
Se não conseguires abrir a ligação, diz-me. Não inventes nada. Faz-me uma pergunta de cada vez
e, assim que tiveres um nome e uma terra, mostra-me logo alguma coisa que se possa verificar.
```

Se o assistente te resumir o projeto em vez de começar, escreve «começa a pesquisa da minha família». O que escreves ou fotografas é lido pela empresa do assistente que usares: deixa de fora o que não quiseres enviar.

Só precisas do nome de um avô ou bisavô e de uma terra, mesmo vaga. Para começar não é preciso dar dados de pessoas vivas.

Se o assistente não abrir a ligação, abre-a tu, copia o texto e cola-o na conversa. Sem instalar ficas com o método; os programas (árvore interativa, livro, leque) e as referências detalhadas vêm com a instalação.

**Se o assistente não abre ligações** (acontece em contas grátis), copia antes [este texto](genealogia-portuguesa/templates/prompt-para-qualquer-ia.md): leva as regras principais lá dentro e serve para qualquer IA.

## Perguntas frequentes

**Preciso de pagar?** Não para começar. Segundo a [ajuda do Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude), as skills também funcionam no plano grátis: comprime a pasta `genealogia-portuguesa/` em zip, liga a execução de código nas definições e carrega o zip em **Customize → Skills**. O que pede plano pago é o Claude navegar sozinho nos arquivos; sem isso, abres tu a imagem e mandas-lha. Não testámos contas gratuitas: se os limites forem curtos, pede um assento de cada vez.

**Funciona no ChatGPT ou no Gemini?** Em parte. Vê [o que testámos](#no-chatgpt-e-no-gemini).

**A IA só faz perguntas, ou manda-me procurar.** Dá-lhe um nome e uma terra e escreve «mostra-me já o que existe». Se ela não conseguir abrir o arquivo, abre tu a imagem e manda-lhe um assento de cada vez, ampliado até encher o ecrã.

**Não encontro nada.** Nem tudo está na internet, há livros perdidos e nomes escritos de várias maneiras. Um zero numa pesquisa não prova que a pessoa não existiu ali. Vê [quando o online acaba](genealogia-portuguesa/references/quando-o-online-acaba.md).

**Estou no Brasil (ou noutro país).** Sim. Há um guia para [Brasil, Venezuela, Estados Unidos e Havai](genealogia-portuguesa/references/destinos-brasil-venezuela-eua.md) e outro para [o resto](genealogia-portuguesa/references/familia-fora-de-portugal.md). O objetivo continua a ser chegar à freguesia de origem.

**Há fotografias dos meus antepassados?** Às vezes. Vê [onde procurar](genealogia-portuguesa/references/fotografias.md).

## Porque fiz isto

Comecei a reconstruir a árvore da minha família, que é madeirense, e percebi que o difícil não é encontrar o livro paroquial. É lê-lo (letra dos séculos XVI a XIX, abreviaturas, transcrições automáticas com erros) e não ligar a pessoa errada (homónimos, apelidos que mudam, o irmão que herda o nome de quem morreu criança).

Ao fim de várias semanas, com a ajuda do Claude, a árvore já tinha mais de 700 antepassados, alguns até ao século XVI. Hoje passa dos 2000, muitos ainda por provar. Esta skill junta o método que funcionou e os erros que me custaram mais tempo, para quem vier a seguir não os repetir.

## O que faz

- Diz onde estão os livros de cada freguesia (tombo.pt, DigitArq, ABM na Madeira, Açores, FamilySearch) e por onde começar em cada distrito.
- Ensina a usar a pesquisa de texto completo do FamilySearch: filtros de lugar, fórmulas por época, pesquisas de controlo, e porque é que uma pesquisa dá zero sem querer dizer que o assento não existe.
- Propõe um protocolo para ler assentos com IA: transcrição fiel, segunda leitura cega por outro modelo, revisão de nomes e datas.
- Cada ligação tem um grau de prova (visto no original, só em índice, provável, hipótese, em dúvida, refutado), e três cópias do mesmo assento contam uma vez.
- Tem uma lista de armadilhas reais e um guia para quando o online acaba (sala de leitura, dispensas, testamentos, inventários).
- Tem um guia da Madeira entre 1500 e 1700 e um guia de ADN para famílias endogâmicas.
- Inclui scripts em Python, sem dependências: auditoria da árvore, exportação para GEDCOM e uma árvore interativa em HTML, que mostra os antepassados de cima para baixo (tu no topo, depois os pais, os avós…), com clique em cada pessoa para ver os detalhes.
- Ajuda a contar o que se descobriu: curiosidades, progresso por geração e a história da família em capítulos.
- Faz um livro de família para imprimir, e na árvore mostra o que falta provar, a vida de cada pessoa em datas e as terras da família.
- Lembra-se de onde ficaram: guarda uma nota curta com o próximo passo.

## E fora de Portugal?

A pasta [`genealogia-europeia/`](genealogia-europeia/) é uma skill irmã, com o mesmo método de prova e módulos curtos para Espanha, França, Itália, Alemanha, Reino Unido e Irlanda, Países Baixos e Bélgica, Polónia, Grécia, Turquia e Noruega.

## Instalar

**App do Claude (computador ou web)**
1. Abre **Customize → Plugins → Add → Add marketplace**.
2. Escreve `sipearba-byte/genealogia-portuguesa`.
3. Instala **genealogia-portuguesa**.
4. Para receberes as novidades sozinhas: **Add → Manage marketplaces → ··· → Sync automatically**.

**Claude Code**
```
/plugin marketplace add sipearba-byte/genealogia-portuguesa
/plugin install genealogia-portuguesa@genealogia-portuguesa
```
A atualização automática vem desligada. Liga-a em `/plugin` → **Marketplaces** → genealogia-portuguesa → **Enable auto-update**. Para atualizar à mão: `/plugin marketplace update genealogia-portuguesa`.

**Outros agentes:** `npx skills add sipearba-byte/genealogia-portuguesa`, ou copia a pasta `genealogia-portuguesa/` para a pasta de skills do teu agente.

## No ChatGPT e no Gemini

Também funciona fora do Claude, com diferenças. Descarrega o repositório (**Code → Download ZIP**) e comprime a pasta indicada num zip só dela.

- **ChatGPT:** comprime `genealogia-portuguesa/` e carrega em **Skills → Adicionar → upload**.
- **Gemini:** comprime `diretorio/skills/genealogia-portuguesa/` (só texto, porque o Gemini não carregou a versão com programas) e carrega em **Competências → Criar → Carregar**.

O que vimos a 1 de janeiro de 2027, num só teste em cada um, com planos pagos (no teu pode ser diferente):

| | ChatGPT | Gemini |
|---|---|---|
| Carrega a skill | sim | só a versão de texto |
| Segue os graus de prova | sim | sim |
| Corre os programas (auditoria, árvore, leque, livro) | sim | não |
| Abre arquivos e lê imagens | sim, no navegador dele | não |
| GEDCOM | sim | sim, escrito no chat |

No ChatGPT, um documento por arquivo: leu imagens no arquivo da Madeira, no Cultura Açores (leitura fraca) e no DigitArq (a partir do tombo.pt). O FamilySearch parou num captcha e um livro do Arquivo do Porto recusou por excesso de pedidos. Não conferimos essas transcrições: trata-as como primeira leitura e confirma na imagem.

## Usar

Fala normalmente. Alguns exemplos:
- «O meu bisavô nasceu em 1902 numa freguesia de Viseu. Por onde começo?»
- «Tenho este batismo de 1748. Ajuda-me a ler e a perceber quem são os avós.»
- «Pesquisei o casamento dos meus tetravós no FamilySearch e deu zero. Quer dizer que não existe?»
- «Vou à sala de leitura na sexta. Prepara-me a lista.»

Guarda os dados da tua família numa pasta tua, fora deste repositório.

## Exemplo

Para veres o que esperar no fim da pesquisa (ou a meio dela), há uma **família inventada** de 254 antepassados em 9 gerações, gerada à mão para este repositório. Não é ninguém real.

- Abre [`exemplo/familia-inventada.html`](exemplo/familia-inventada.html) no browser (ficheiro único, funciona offline). Começa com a pessoa, os pais e os avós; carrega em «+» para abrir mais, ou escolhe «Só o lado da mãe» para ver um ramo de cada vez.
- Cada pessoa tem ficha com datas, onde viveu, ofício, fontes e o grau de certeza da prova.
- O que a árvore mostra: antepassados repetidos (famílias que se cruzam), linhas que páram e porquê.

![Só um ramo](exemplo/img/3-so-um-ramo.png)

Na mesma página há um leque, um modo história em ecrã inteiro e os «Mistérios»: o que falta descobrir, começando pelo que mais pesa.

![Mistérios da família](exemplo/img/5-o-que-falta.png)

Da mesma árvore sai um [livro de família](exemplo/livro-inventado.html) pronto a imprimir ([como fica uma página](exemplo/img/6-livro.png)).

Sai também uma árvore em leque para imprimir em A3, com as casas que ainda faltam descobrir:

![Árvore em leque de uma família inventada](exemplo/img/7-leque.png)

A tua árvore fica numa pasta tua, fora deste repositório: `python3 genealogia-portuguesa/scripts/gerar_arvore_html.py arvore.json arvore.html --raiz <id>`.

## Scripts

```bash
python genealogia-portuguesa/scripts/gedcom_para_json.py exportado.ged a-minha-arvore.json   # se já tens a árvore num site
python genealogia-portuguesa/scripts/auditoria_arvore.py a-minha-arvore.json
python genealogia-portuguesa/scripts/elos_fracos.py a-minha-arvore.json --raiz <id>   # o que provar primeiro
python genealogia-portuguesa/scripts/json_para_gedcom.py a-minha-arvore.json arvore.ged
python genealogia-portuguesa/scripts/gerar_arvore_html.py a-minha-arvore.json arvore.html --raiz <id>
python genealogia-portuguesa/scripts/gerar_livro.py a-minha-arvore.json livro.html --raiz <id>   # livro de família para imprimir
python genealogia-portuguesa/scripts/gerar_leque.py a-minha-arvore.json leque.html --raiz <id>   # árvore em leque (A3)
```

Por defeito, o GEDCOM e a página escondem os dados das pessoas que possam estar vivas (`--incluir-vivos` desliga isto, para uso privado). O formato do JSON está em `genealogia-portuguesa/references/provas-e-organizacao.md`. Para experimentar, usa a família inventada em `exemplo/` (tem erros de propósito para a auditoria apanhar).

## Como foi feita e o que ainda falta

Escrevi-a com a ajuda do Claude, da Anthropic, a partir de um caso real, e testei-a com 16 casos em português (há mais dois, sobre a forma como a conversa abre e sobre as fontes para conhecer cada pessoa, ainda por correr). Algumas partes não estão verificadas (os prazos legais de acesso aos registos, as regras de muitos arquivos); isso está assinalado nos ficheiros. Se encontrares um erro, abre uma *issue*.

## Privacidade e ética

Não publiques pessoas vivas. Não republiques em massa imagens de arquivos ou do FamilySearch, e respeita os termos de cada site (não automatizes a recolha). Os registos mostram expostos, filhos naturais, escravatura e pobreza: trata isso com cuidado. Isto não é aconselhamento jurídico; para um pedido de cidadania só contam as certidões oficiais.

## Contribuir

Ver [CONTRIBUTING.md](CONTRIBUTING.md). Em resumo: uma lição só entra quando se confirma em mais de um caso, e nunca com nomes de famílias reais.

## Licença

MIT.

## Que plano e que modelo usar

*Os modelos mudam depressa. Esta recomendação é por escalão e vale para a data indicada.*

- Para o Claude pesquisar no browser (Claude in Chrome) é preciso um plano pago; o Pro chega. Confirma em claude.com/pricing.
- **Modelo médio (Sonnet) mais recente** para o dia a dia: pesquisar, montar e organizar a árvore.
- **Modelo mais forte (Opus)** só para o difícil: letra antiga, contradições, homónimos, uma ligação importante.
- **Modelo pequeno (Haiku)** não é aconselhado para montar a árvore.
- Para os créditos renderem: uma freguesia ou uma pergunta por conversa, a árvore e as notas em ficheiro, conversa nova a seguir, e imagens só das páginas certas.

Testado em 8 de dezembro de 2026 com Sonnet 5.5, Opus 5.5 e Haiku 5.5. Quando sair um modelo novo, corre os casos da pasta `evals/` antes de mudar a recomendação.
