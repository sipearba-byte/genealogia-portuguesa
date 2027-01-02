# Madeira: o que o ABM e a Travessa dão por endereço

*Testado a 15 de dezembro de 2026, por endereço, sem browser. Os arquivos mudam os sítios e os parâmetros: se um endereço der erro ou página vazia, repete uma ou duas vezes (o Archeevo às vezes devolve a página vazia à primeira) e, se continuar, usa o formulário do site.*

Tudo o que o índice mostra é **pista até leres a imagem**. Índice nunca é prova (ver `provas-e-organizacao.md`).

## 1. Ferramentas (o que passou e o que não passou)
- Uma ferramenta de leitura de páginas web que corra no servidor (por exemplo `web_fetch`) passou no Archeevo. Na Travessa também passa, **mas o `robots.txt` dela não deixa** (secção 2): aí é a pessoa que pesquisa. Num teste, um segundo leitor de páginas devolveu o Archeevo vazio, porque a lista de fundos é gerada em JavaScript, mas leu bem a Travessa e as páginas do Geneanet.
- Um pedido direto (`curl`) a estes sítios foi recusado pelo proxy do ambiente de teste. Não é uma regra dos sítios: se te acontecer, usa a ferramenta de leitura de páginas.
- O Digitarq (Torre do Tombo) **não dá resultados por endereço**: é uma aplicação em JavaScript. Precisa de browser.
- O FamilySearch, por endereço, só devolve «JavaScript is required»: precisa de browser com a sessão da própria pessoa (ver `familysearch-texto-completo.md`).
- Letras com acento nos endereços: `â`=`%C3%A2`, `á`=`%C3%A1`, `ã`=`%C3%A3`, `ç`=`%C3%A7`, espaço=`%20`.

## Bases por nome da direção regional (ver primeiro)
Além da Travessa e do Archeevo, há páginas de pesquisa por nome em `drabl.madeira.gov.pt/pesquisa/` (verificadas a 31 de dezembro de 2026; antes em `abm.madeira.gov.pt`). Pesquisa-se no formulário, à mão.

| Base | Cobre | Campos úteis | Atenção |
|---|---|---|---|
| `casamento/` | paróquias 1539–1911; conservatórias 1911–1962 | marido, mulher, paróquia, data, livro | a partir de 1860 não está conferida; os paroquiais não trazem os pais |
| `baptismo/` | todas as freguesias, 1860–1911 | filho, pai, mãe, paróquia, ano | não está conferida |
| `passaportes/` | 1860–1975 | requerente, cônjuge, naturalidade, destino, pais de ambos, data de batismo | o melhor atalho para um emigrante e a família dele |
| `imp/` | imposto sobre sucessões e doações, 1860–1975 (1.ª Repartição de Finanças do Funchal) | nome, freguesia, data de óbito | o processo diz o que a pessoa deixou e a quem; com menos de 75 anos o acesso é condicionado |

Um resultado é uma pista: confirma no assento ou no processo. Se escreveres ao arquivo, os pedidos de cópias de registos têm limite (30 por pedido, com 5 dias de intervalo).

## 2. Travessa (`travessa-abm.madeira.gov.pt`)
Índice genealógico do ABM (batismos, casamentos, passaportes).

> **É a pessoa que pesquisa aqui, não a IA.** O `robots.txt` da Travessa proíbe a todos os agentes (`User-agent: *`) os caminhos `/pesquisa`, `/ir/`, `/search`, `/genealogia/`, `/pessoas` e os mapas em `.json` — ou seja, tudo o que está descrito nesta secção (verificado a 2 de janeiro de 2027). Pelo princípio 10 da skill, a IA não os lê nem os liga por script: monta o endereço, pede à pessoa que o abra e cole o resultado, e segue pelo Archeevo (`arquivo-abm.madeira.gov.pt`), que não tem essa proibição.

**O que é e o que não é:**
- É um **mapa de casamentos**: dá o livro, o fólio e o número do registo no Archeevo. Os casamentos paroquiais estão indexados desde 1564 (Estreito de Câmara de Lobos) e 1570 (Câmara de Lobos), **mas sem os pais dos noivos**.
- **Não é um atalho para irmãos.** O índice de batismos só começa em 1821 (Câmara de Lobos), 1699 (Estreito de Câmara de Lobos) e 1860 (Curral das Freiras). Para antes, só a leitura das imagens.
- Passaportes (de 1860 a 1975) e registos civis trazem pais: servem para netos e bisnetos.
- A Travessa **não dá o número da imagem**. O número do registo é o mesmo da descrição no Archeevo (`https://arquivo-abm.madeira.gov.pt/descriptions/<número>`).

**Como se pesquisa** (`https://travessa-abm.madeira.gov.pt/pesquisa?vista=genealogia&...`):
- `q="Nome Apelido"`, com aspas, para frase exata; acentos e grafias antigas equivalem. Sem aspas e com vários nomes, devolve lixo.
- `serie=Casamentos` ou `serie=Batismos+e+nascimentos` ou `serie=Passaportes`.
- `local=Paróquia+do+Estreito+de+Câmara+de+Lobos` (valor exato da faceta). **A faceta «Câmara de Lobos» apanha também o Estreito de Câmara de Lobos**: confirma a paróquia na linha de cada resultado.
- `de=ANO&ate=ANO` (não `ano_de`/`ano_ate`, que são ignorados em silêncio). `ordem=data-asc` mostra onde começa o índice de uma paróquia (junta `de=1500` para tirar datas «0000»). `p=2,3…` pagina de 10 em 10, até 100 páginas.
- Os campos `a.pai` e `a.mae` só encontram registos com os pais estruturados: devolvem 0 onde o texto livre acha. Prefere `q=`.
- Para ler a lista sem lixo, pede só o corpo dos resultados (o seletor `#results-body`, com ligações).

**Usos que rendem:**
1. Ver, de uma só vez, **todos os homónimos** de um casal numa paróquia (`ordem=data-asc&ate=ANO`) e excluí-los antes de gastar leituras.
2. Achar o fólio do casamento de um casal e ir direto à imagem.
3. Estreito de 1699 a 1860: batismos com pai e mãe no título, para famílias do século XVIII.

## 3. Archeevo do ABM (`arquivo-abm.madeira.gov.pt`)
- **Guia de fundos** (`/staticcontent?identifier=fondsguide`): lista os fundos com datas e número de itens. Só passa com a ferramenta de leitura de páginas certa.
- **Lista por código:** `/descriptions?filter.ReferenceCode.Like=PT/ABM/<prefixo>` funciona como «começa por». É preciso o código completo do fundo (um prefixo curto como `PT/ABM/JO` dá 0).
- **Texto livre no âmbito e conteúdo:** `&filter.ScopeContent.ContainsAllWords=<palavras>` (não `ScopeAndContent`, que dá erro). Combina com `&filter.UnitTitle.ContainsAllWords=<nome>` e `&page=N`.
- **Pais dos noivos escritos na ficha:** parte das fichas de casamento traz os pais dos noivos no âmbito e conteúdo, coisa que a Travessa não mostra. Procura aí por `nubente pai` junto com o nome: pode dar irmãos e um segundo assento para o mesmo casal sem abrir imagens. É uma pista até leres o assento.
- Prefixos confirmados (freguesias do concelho de Câmara de Lobos e da Ribeira Brava, como exemplo):

| Fundo | Prefixo | Datas |
|---|---|---|
| Juízo dos Órfãos do Funchal e Ponta do Sol e seu termo | `PT/ABM/JOFUN` | 1581–1833 |
| Juízo dos Órfãos da Calheta / de Machico | `PT/ABM/JOCLT` / `PT/ABM/JOMCH` | 1612–1834 / 1596–1832 |
| Juízo dos Resíduos e Provedoria das Capelas | `PT/ABM/JRC` | 1504–1914 |
| Paróquia de Câmara de Lobos / Estreito / Curral das Freiras | `PT/ABM/PCML01` / `PCML03` / `PCML02` | 1570 / 1562 / 1813 a 1911 |
| Paróquia do Campanário / Ribeira Brava / Tábua | `PT/ABM/PRBR01` / `PRBR02` / `PRBR04` | 1598 / 1539 / 1587 a 1911 |
| Conservatórias do registo civil (Câmara de Lobos, Ribeira Brava, Ponta do Sol) | `CRCCML`, `CRCRBR`, `CRCPTS` | 1911 a ~1980 |
| Governo Civil / Tribunal da Comarca do Funchal | `GCFUN` / `TJCFUN` | 1835–1979 / 1876–1936 |

- **Órfãos:** não há juízo de órfãos próprio de Câmara de Lobos, Estreito, Campanário ou Ribeira Brava; essas freguesias aparecem dentro do JOFUN, no campo «Freguesia:» do âmbito e conteúdo. Exemplo medido: o Estreito de Câmara de Lobos tinha 121 inventários (1762–1833), cujo título já traz os dois cônjuges e, muitas vezes, genros e filhas. O Campanário tinha 27 itens (1701–1834), com **petições de emancipação que nomeiam pai e mãe**: são certidões de filiação grátis.
- **Resíduos e Capelas (JRC):** o melhor fundo por item para o século XVII. As descrições trazem «Dados biográficos» (cônjuge, filhos, netos) e o último administrador. Cuidado: «Estreito» mistura o de Câmara de Lobos, o da Calheta e o de Santa Cruz.
- **Notariais:** o Archeevo **não tem índice de escrituras** (só três cartórios com um registo de fundo cada). Os livros de notas estão descritos só num inventário em PDF (`/api/media?filename=IDD_55_e_55_A_NOT.pdf`): Câmara de Lobos de 1767, Ribeira Brava de 1694, Ponta do Sol de 1734. Sem índice nominal, só servem com nome e data aproximada.
- **Padres (habilitações de genere, dispensas):** não há itens em linha no ABM. O arquivo do Paço Episcopal está só em microfilme (há um catálogo impresso de 1999), e o do Cabido da Sé está na Torre do Tombo. A via em linha que existe é o Repositório Histórico do Santo Ofício (habilitações de familiares, com pais e naturalidades).
- **Jornais:** o fundo do *Diário de Notícias* no Archeevo só tem 1988–1997. Os jornais do século XIX precisam de browser (a Biblioteca do ABM carrega os resultados por JavaScript).

## 4. Outras ajudas verificadas
- **Geneanet**, pesquisa em todos os registos por endereço (`pt.geneanet.org/fonds/individus/?nom=<apelido>&place__0__=Madeira&go=1`): funciona e separa árvores, livros e jornais. As árvores de terceiros são **pista**.
- **Geneall** não tem pesquisa por endereço (as páginas de famílias são abertas).
- O **Nobiliário de Noronha** (1745, letras G a V) está digitalizado na Biblioteca Nacional; é manuscrito e não pesquisável. Lê-se à mão.

## 5. Ordem de pesquisa por elo (Madeira, séculos XVII e XVIII)
1. Casamento do casal no mapa da Travessa → imagem → margens e pais.
2. Batismo do filho mais velho e dos irmãos; o casamento dos pais recua cerca de 25 anos (±5) em relação ao primeiro filho.
3. Se o livro tem **índice manuscrito no fim**, usa-o antes de varrer o corpo (num caso real o batismo estava na imagem 186 de 482 e a hipótese inicial de ano estava errada).
4. Só depois, fontes não paroquiais (órfãos, capelas, passaportes).

## 6. Ligações antigas que deixaram de abrir, e livros sem índice
Em 2026 há quem se queixe de que ligações para registos do ABM guardadas em árvores deixaram de abrir e de não saber achar a página num livro grande. Não apagues a ligação antiga: é uma pista.
0. **Ligação morta** (do DigitArq antigo ou de um arquivo distrital): cola o endereço no Arquivo.pt (`arquivo.pt`), que guarda cópias antigas de páginas portuguesas. Costuma servir para recuperar a descrição e a cota, não as imagens.
1. **Aproveita o que a ligação ou a nota ainda dizem:** freguesia, tipo de livro, ano, número do livro, folha, número de registo ou de imagem.
2. **Se tens o nome e a data,** pede à pessoa que procure o casamento na Travessa: dá o livro, a folha e o número da descrição, e o endereço novo é `/descriptions/<número>`. Um número tirado de uma ligação antiga pode não ser o mesmo: abre e confirma a freguesia, o tipo e os anos antes de o usar.
3. **Se só tens o livro e o ano,** abre uma imagem a meio, lê a data do assento, e corta ao meio o intervalo que sobra. Seis ou sete imagens chegam para um livro de 500. Livros com várias secções (batismos, casamentos, óbitos no mesmo volume) recomeçam as datas: confirma primeiro onde começa cada secção.
4. **Índice manuscrito no fim ou no princípio do livro:** o número que indica é a folha, não a imagem. Com uma página por imagem, a imagem anda perto do dobro da folha; com duas, perto da folha. Mede a diferença numa imagem com a folha à vista e soma-a.
5. **Quando achares,** guarda a referência completa (ver `provas-e-organizacao.md`, «Referências que não se partem»).
