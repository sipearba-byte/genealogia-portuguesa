# Construir a árvore, do princípio ao fim

Lê isto quando a pessoa pede «guia-me», «passo a passo», quando traz achados para pôr em ficheiro ou quando já tem muito material desarrumado.

## 0. A ordem geral
1. Os vivos (nomes, datas, terras, papéis em casa): os mais velhos primeiro, álbuns, caixas de papéis e o cemitério da terra. Os antepassados esperam; quem se lembra deles não.
2. Registo civil, desde 1911: nascimentos, casamentos e óbitos. Passam para os arquivos distritais ou regionais os livros de óbitos com mais de 30 anos, de casamentos com mais de 50 e de nascimentos com mais de 100 (DL 324/2007, art. 15.º: só livros já informatizados, em lotes de cinco em cinco anos); o resto está na Conservatória do Registo Civil (certidão ao balcão ou em civilonline.mj.pt, paga). As transferências podem estar atrasadas: confirma onde está o livro.
3. Livros paroquiais, antes de 1911. Quem nasceu em 1905 tem batismo na paróquia, não registo civil.

**Do zero, sem anos nem freguesias:** começa pela tua própria certidão de nascimento (costuma nomear pais e avós) e pede a seguinte a partir dela, uma geração de cada vez. O arquivo distrital ou regional ajuda presencialmente a procurar; as cópias podem ser pagas. Num pedido de certidão diz o que sabes (nome, nomes dos pais, freguesia, ano aproximado), mesmo que falte parte, e pede a **cópia integral** do assento, que traz a filiação por extenso.

**Poupar nas certidões:** em dezembro de 2026, a certidão custa 10 € online e 20 € em papel (justica.gov.pt). O Regulamento Emolumentar (art. 18.º, n.º 7.3) prevê também a fotocópia **não certificada**, a 1 € por página, que chega para genealogia. Pergunta à conservatória se a faz para o assento que queres e se a envia por correio ou e-mail: não está confirmado que todas o façam.

**Atalho:** o óbito ou o casamento civil de alguém nascido antes de 1911, mas que casou ou morreu depois, pode dar os pais e a naturalidade. É muitas vezes mais barato do que procurar o batismo.

Antes de pesquisar, fixa a **freguesia**: um concelho tem várias. Vê no tombo.pt os livros de cada uma e qual o arquivo (Viseu: Arquivo Distrital de Viseu, no DigitArq; Madeira: ABM).

### Antes de subir muito, desce pelos primos
Depois de saber quem são os bisavós, segue os irmãos dos avós e os filhos deles até aos vivos. Um parente encontrado num site de genealogia pode ter fotografias e certidões dos antepassados comuns: escreve-lhe e pergunta (o que vier é pista ou cópia, confirma no assento). Os parentes afastados mais velhos costumam ter álbuns sem legendas e histórias que não estão em nenhum livro.
- Pede para ver os álbuns, mesmo quando dizem que «não há nada de interessante».
- Fotografa em casa deles e pergunta logo **quem é quem**; anota os nomes por posição.
- Não fiques com os originais: fotografa, ajuda a acondicionar e pede que os passem a um descendente.
- O que é de vivos fica privado (ver `privacidade-e-etica.md`).

## 1. O ciclo de cada geração
Para subir de uma pessoa para os pais dela, repete sempre os mesmos passos:

1. **Parte do que está documentado**: nome, terra e data aproximada da pessoa.
2. **Escolhe o documento que diz os pais.** Normalmente o casamento (dá pais, naturalidades e muitas vezes idades); se não casou ou não o encontras, o batismo, o óbito ou os batismos dos filhos.
3. **Encontra o livro** (tombo.pt, depois o arquivo ou o FamilySearch) e **vê a imagem**.
4. **Escreve logo no ficheiro**: os pais, o grau de cada ligação, a fonte com livro e imagem.
5. **Calcula onde procurar a seguir**: ano do casamento menos a idade dá o batismo (aproximado); o casamento dos pais costuma estar antes do batismo do primeiro filho (começa pelos 1 a 2 anos antes desse filho e alarga); a naturalidade diz a freguesia.
6. **Confirma com o batismo da pessoa** antes de subir mais: tem de bater com os pais do casamento. Se não bater, a ligação fica `duv`.

Se um passo falhar, do mais barato para o mais caro: variantes do nome; datas mais largas (a idade pode falhar 5 anos ou mais); o óbito, o casamento e os batismos dos filhos, que dizem a naturalidade; folhear as imagens; freguesias vizinhas; irmãos e padrinhos.

**Quando parar:** quando percorreste os anos prováveis na freguesia indicada e nas vizinhas, e os documentos alternativos não deram nada. Escreve o que procuraste (livro, anos, imagens), o resultado e o que falta ver; deixa a ligação como `hip` e segue por outro ramo.

Quando o pedido é explícito («passo a passo»), dá os passos completos, geração a geração, com o documento e o que ele dá. A regra da resposta curta é para perguntas abertas sem pedido de guia.

**Do tombo.pt à imagem** (percurso verificado a 8 de dezembro de 2026): distrito, concelho, freguesia; na página da freguesia há as séries (nascimentos, casamentos, óbitos) com os anos de cada livro; o nome do livro abre o visualizador do arquivo (no DigitArq abre sem iniciar sessão). Para citar, guarda o nome do ficheiro mostrado em baixo (por exemplo `PT-ADSTR-PRQ-...-0002_m0007.jpg`) e o número da imagem.

Antes de dar um livro como perdido (incêndio, falta): vê no tombo.pt e no catálogo do FamilySearch se foi fotografado antes da perda, e se há duplicados ou extratos no arquivo diocesano.

## 2. Passar os achados para o ficheiro
| Situação | Como registar |
|---|---|
| Imagem do assento vista por ti ou pela pessoa | `nivel: imagem`, ligação `orig`; em `notas`, quem leu. Se não viste a imagem, diz que o grau assenta na leitura da pessoa. |
| Certidão em casa | Pede para a fotografar e diz de que livro é cópia. Se é fotocópia do assento, conta como `imagem`. Se é uma certidão passada por extrato ou copiada à mão, é derivada: `nivel: transcricao`, ligação `indice`, até ver o assento. |
| Índice que concorda com uma imagem já vista | Facto à parte, `nivel: indice`. Se o índice é do mesmo assento, usa o mesmo `grupo` (não é prova nova). Se é de outro assento (batismo, além do casamento), outro `grupo`. Não baixa nem sobe o `orig`. |
| Só memória da família | Cria a pessoa se houver ao menos um nome e a relação, com ligação `hip` e um facto `nivel: oral` com quem contou e quando. |
| Data de um batismo | Em `nascimento` com `"tipo": "batismo"`. Não ponhas datas estimadas para quem o documento não data. Ser nomeado como avô não prova que estava vivo. |
| Nome incompleto | Escreve o que se sabe («Manuel (apelido desconhecido)»). Não completes o apelido. |
| Quem pede a árvore e os vivos | Entram, para a árvore ter ponto de partida (os scripts omitem vivos ao exportar). Se faltar o nome, «Eu». |
| Geração em falta (sabe-se que é bisneta, não por que avô) | Não inventes o elo. Pergunta, ou cria a pessoa em falta com nome «(desconhecido)» e a ligação `hip`. |

Cada ligação precisa de um facto que a diga: no `texto` desse facto escreve a relação tal como está («filho de…»). Depois corre `scripts/auditoria_arvore.py`.

## 3. Arrumar material já acumulado
Não passes tudo a limpo de uma vez. Por esta ordem:

1. **Uma pasta com três coisas**: a árvore num só sítio, `imagens/` e as notas. A árvore pode ser o `arvore.json` (que tu preenches e verificas por ela), uma folha de cálculo (colunas: pessoa, pai, mãe, grau, fonte) ou um programa como o Gramps (gratuito). Não obrigues um amador a editar ficheiros ou correr scripts.
2. **Nome das imagens**: `ano_tipo_pessoa_freguesia_img.jpg` (ex.: `1884_casamento_JoaoTeste_SaoExemplo_img57.jpg`). Captura sem livro nem número de imagem vai para `imagens/por-identificar/`.
3. **Começa pela linha direta**, de ti para cima, uma geração de cada vez. Para cada ligação pergunta: «que documento diz isto e onde está?». Sem resposta, fica `hip`.
4. **Os cadernos não se deitam fora**: numera-os e cita a página em `notas`.
5. **Colaterais depois.** Termina a sessão com três próximos alvos escritos.

### Guardar para quem vem depois
- Tem sempre uma **cópia tua** da árvore (GEDCOM ou folha): numa árvore partilhada, outros podem fundir pessoas por terem o mesmo nome. Para começar sem pagar há, por exemplo, o Gramps, o FamilySearch (árvore partilhada) e o Geneanet; confirma o que cada um dá de graça.
- Guarda um **dossiê privado** por família: documentos, recortes de jornais, pistas e papéis de parentes colaterais. O que for sensível (um processo-crime, por exemplo) fica fora da árvore partilhada.
- Aponta sempre a **referência do livro e o número da imagem**: é o que permite voltar lá. Um programa que funciona no computador sem ligação (como o Gramps) mantém a árvore privada; numa árvore partilhada (FamilySearch), outros podem alterá-la.
- Digitaliza o que encontrares (fotografias, cartas, diários, certidões) e **põe os nomes em cada fotografia** enquanto há quem os saiba.
- Guarda o par **original digitalizado + transcrição**: a transcrição lê-se e pesquisa-se, o original prova.
- Decide o sítio antes de juntar material (pastas fixas, uma pasta «por digitalizar» que se esvazia).
- A cópia principal fica contigo (computador), com pelo menos uma cópia noutro sítio (disco externo ou nuvem). Uma árvore que só está num site pode perder-se ou ser alterada por outros.
- Dá cópias à família: protege o material e convida outros a ajudar.

## 4. Uma prenda para a família
Árvore e uma página de história, só com o que está confirmado (o resto assinalado como «pensamos que»). Os scripts escondem os vivos por defeito; para uma prenda privada, com o acordo dos próprios, usa `--incluir-vivos` (senão a avó não aparece) e não a publiques na internet. Com quem não é genealogista, fala em «visto no original», «só num índice», «ainda por confirmar», não em códigos nem nomes de scripts.

## 5. Casos que se repetem
- **Não se sabe a freguesia do casamento, mas há filhos:** diz que a data pede livros paroquiais (antes de 1911); encontra o batismo (ou a certidão) de um filho, que dá a freguesia dos pais; depois procura o casamento nessa freguesia (e na da noiva) nos anos antes do primeiro filho.
- **Exposto** (criança deixada na roda ou à porta, sem pais declarados): lê o assento inteiro e as margens; livros de expostos da câmara ou da Misericórdia; casamento e óbito posteriores; reconhecimento ou perfilhação. Diz que muitas vezes não se passa daqui.
- **Emigrante que não aparece:** os índices das listas de embarque e desembarque trazem apelidos mal lidos e nomes próprios na língua do país (João pode surgir como Jan ou Johann): procura variantes e folheia. No país de destino, vê também o recenseamento militar e os registos de estrangeiros.
- **Foi para o Brasil e não voltou:** passaportes no arquivo distrital ou regional (Madeira: ABM; confirma os anos da série); do lado brasileiro, listas de passageiros e de imigrantes (Arquivo Nacional, museus e arquivos estaduais), registo civil brasileiro e registos consulares; para a vida dele, recenseamento militar e jornais. Não prometas saber o fim nem inventes a vida.
- **Porto Santo** é um concelho de uma só freguesia (Nossa Senhora da Piedade).

## 6. Continuar noutra conversa e poupar créditos
No fim de cada sessão guarda a árvore, uma nota (achados, zeros, próximos três alvos) e o registo de pesquisas na mesma pasta. Na sessão seguinte abre uma **conversa nova** e lê só essa pasta; é mais barato do que arrastar uma conversa longa. Se tens acesso à pasta, lê-a tu em vez de pedir à pessoa para colar.

Para o MyHeritage e outros sites: o GEDCOM toma a última palavra como apelido; quando o apelido são duas ou mais palavras («da Silva», «Costa Pimenta»), acrescenta o campo `apelido` à pessoa.
- **Dois casamentos com o mesmo nome:** três hipóteses a testar: o mesmo homem viúvo; um filho (também de um casamento anterior ao primeiro que conheces); um homónimo.
- **Averbamentos:** lê sempre a margem do assento. Pode ter o casamento ou o óbito, com data e lugar, sobretudo nos assentos mais recentes.
- **Nascidos em Angola, Moçambique e outras ex-colónias:** o tombo.pt não chega lá. Procura no FamilySearch, no arquivo nacional do país e pergunta na Conservatória dos Registos Centrais se o assento foi integrado (nem todos foram; a confirmar caso a caso). O Arquivo Histórico Ultramarino guarda sobretudo a administração colonial.
- **Ultramar (Cabo Verde e outros):** do lado de lá, o arquivo nacional do país, o registo civil local e as coleções do FamilySearch dão muitas vezes a naturalidade em Portugal. Quem foi como militar, funcionário ou degredado pode não ter passaporte.
- **Madeira no século XX:** ABM (Archeevo) primeiro: casamentos civis e batismos com averbamentos. Um item pode mostrar as folhas erradas ou um assento cortado: vê os itens vizinhos. Os perfis da árvore do FamilySearch trazem por vezes a ligação direta ao ABM.
- **Figuras públicas e terceiros:** só antepassados falecidos; filiações incógnitas, doenças ou prisões não vão para nada que se partilhe; diz que a ponte até às pessoas vivas assenta em informação pública, se for o caso.

## 7. Árvores grandes: crescer sem estragar
Do mesmo caso real (uma árvore de mais de 700 antepassados diretos, trabalhada com vários leitores):
- **Conta só antepassados diretos.** Antes de dizer «+2», confirma que o casal novo está na linha direta: num lote, um casal bem documentado era de um ramo colateral e não mudava a contagem.
- **Escolhe as pontas soltas pelo retorno**, não pela ordem da família: livros com imagem e índice, sítios ainda pouco trabalhados, casamentos que nomeiam pais e avós. Uma ponta numa freguesia com livros ilegíveis fica para o pedido ao arquivo.
- **Trabalha por lotes**: os leitores propõem (com livro e imagem), outro leitor confere às cegas, só depois se aplica. Faz cópia de segurança da árvore antes de cada lote e conta outra vez depois.
- **Revê os rótulos herdados.** Uma árvore importada mistura «provado» por imagem e por índice. Uma auditoria encontrou filhos nascidos antes do casamento dos pais, pais com 6 a 16 anos e duas pessoas fundidas numa: separa os rótulos antes de crescer.
- **Dois assentos à vista para subir de grau.** Um casamento que nomeia os pais é um só assento: a proposta fica em espera até haver outro (batismo do próprio, casamento de um irmão com os mesmos pais, batismo de um neto que nomeia os avós). Um irmão identificado só por ter pais com os mesmos nomes é inferência: diz-o e confirma por outro lado.
- **Quando o livro anterior não existe** (o assento diz que faltam anos, ou o arquivo não tem o volume), a linha fecha nesse livro: regista-o e passa para outra ponta. Os óbitos e os casamentos dos irmãos dessa geração podem ainda dar os pais.
- **Corrige o nome pela fonte.** Uma árvore herdada tem nomes que nenhum assento dá. Quando os assentos dizem outro nome ou apelido, regista o do assento e guarda o outro como variante.
- **O que a família conta é «história de família»**, um rótulo à parte da hipótese: guarda quem contou e não o contes como facto sem documento.
- **Guarda um recorte do assento com o trecho assinalado**, ao lado da imagem inteira, para qualquer pessoa conferir a leitura depressa.
- **Lê o que outros anexaram à pessoa** no FamilySearch (separadores Fontes e Memórias), também ao cônjuge e aos filhos: há recortes de assentos que a pesquisa por nome não encontra. São pistas até veres o assento no livro. Se a imagem for restrita, não contornes.
- **Os assentos de irmãos e netos valem muito:** um que nomeie os quatro avós pode confirmar várias gerações de uma vez. Cruza os que já leste com as ligações ainda em dúvida.
- **Escada de casamentos.** Quando entra um casal novo, procura logo o casamento dele no índice ou catálogo do arquivo. Se der os pais, procura o casamento dos pais, e repete até não haver mais. Tenta várias grafias (Roiz e Rodrigues, Giz e Gonçalves), sem o apelido da mulher, e nas duas freguesias quando os noivos são de terras diferentes. Cada degrau continua a precisar de prova: um título de índice só dá nomes.
- **Casal novo, leituras antigas.** Antes de pedir uma leitura, procura o nome do casal e o número do registo no que já foi lido: o casamento dele pode estar lido há dias e parado num ficheiro.
- **Uma procura por toda a árvore não pode saltar os casais sem data.** Estima a data pelos filhos; senão ficam de fora precisamente os casais por resolver.
- **Quando um elo de baixo sobe, volta ao que já foi lido.** Há leituras que ficaram por aplicar. E um assento que não está citado nas notas não quer dizer «nunca lido»: confirma pela imagem e pela folha.
- **Sobe de baixo para cima.** Um casal só passa a provável se o filho que o liga à tua linha já o for.
- **Livros inteiros com a lista na mão.** Quando há muitos pais por provar na mesma freguesia, folhear os casamentos com a lista de todos, à procura de irmãos, rende mais do que procurar casal a casal. O que bater vai logo a segunda leitura cega.
- **Uma leitura em imagem pequena não fecha a página.** Regista como leste (ampliada ou não); um zero assim volta a ser visto.
- **Livro sem imagem no arquivo:** antes de o pedir ou de o dar por perdido, abre o catálogo do FamilySearch dessa freguesia, que pode ter um filme antigo do mesmo livro.
- **Antes de baixar um grau, lê todas as notas da pessoa**: a prova pode já estar lá.
- **Procura o casal antes de o criar.** Vários leitores propõem a mesma família com grafias diferentes: compara pais, data e documento com o que já lá está, ou a árvore cresce com duplicados.
- **Aplica os achados à medida que ficam confirmados.** Leituras guardadas em ficheiros e nunca passadas à árvore não contam, e a pessoa não vê o progresso.
- **Uma ligação herdada que ninguém documentou pode estar errada.** Um batismo de neto que nomeie os avós confirma-a ou desmente-a.
- **Um filho nascido antes do casamento** pode ter um batismo que escreve os avós: procura também os anos antes do casamento.
- **Grupos de genealogia** ajudam a ler uma letra difícil (publica o recorte e a ligação, segundo as regras do grupo). Uma árvore coletiva de um grupo é pista, nunca prova.
- **Uma pista refutada fica escrita**, com o porquê, para ninguém a repetir.
- **Conta com o rendimento real:** na leitura à vista de livros dos séculos XVII e XVIII sem texto automático, três horas deram três casais novos. Uma margem difícil lida com zoom alto pode pedir seis ecrãs por imagem. Usa estes números para escolher as pontas.
- **Diz sempre o número de antepassados diretos** no início de cada atualização: é o que a pessoa quer saber.
- **Pesa os elos antes de escolher o alvo.** Numa árvore grande, poucos elos fracos seguram muita gente: no caso real, 15 ligações em dúvida seguravam 61% dos antepassados. `python scripts/elos_fracos.py arvore.json --raiz ID` lista cada ligação `indice`, `hip` ou `duv` com o número de antepassados que se perdiam se ela caísse. Prova primeiro as do topo e, a cada atualização, diz o total e quantos dependem de elos fracos.
- **Regista os negativos:** o livro, o intervalo de anos ou de imagens e a freguesia já lidos sem resultado, para ninguém os repetir.
- **Procura o índice do próprio livro.** Muitos livros paroquiais têm índice manuscrito no fim. Lê-o antes de varrer o corpo, e confirma depois o assento na imagem.
- **Ordem por elo:** casamento do casal → batismos dos filhos (o mais velho primeiro) → casamento dos pais, 25 anos (±5) antes → margens do assento → só depois fontes não paroquiais. Ver `madeira-abm-por-endereco.md` para a Madeira.
- **Para cada irmão que desaparece**, procura passaportes e certidões no estrangeiro: dão pais e pistas.
- **Ficha de variantes de nome** por pessoa (Manoel/Manuel, Fonseca/Fontes), cada uma com a fonte. A mulher não muda de apelido ao casar; os filhos herdam o do pai ou o da mãe, sem regra fixa.
- **Rótulos honestos nas notas:** uma nota não pode contradizer o grau (já se viu «Provável» com a nota «Em dúvida»). Separa «Provado pela imagem» de «só índice».
- **Ramos em espera** (uma árvore de terceiros que talvez seja verdadeira, uma pista forte sem assento) ficam num ficheiro e numa nota, **nunca como pessoas ligadas** e fora da contagem.
- **Vários leitores ao mesmo tempo:** cada um com um livro, no máximo dois no arquivo e três no FamilySearch. Pede-lhes que confirmem que o zoom devolve imagem (armadilha 51), que anotem só o lido e que deixem o número da imagem e da descrição. Quem coordena confirma antes de mexer na árvore.


## O catálogo como atalho (e o que ele não prova)

Lições de um teste num caso real, feito de raiz a partir de dois nomes.

- **Casamentos primeiro.** Os casamentos achados pelo título no catálogo subiram duas gerações de cada vez.
- **Um título ou resumo do catálogo é índice, não é prova.** No teste, um resumo deu a mãe errada. Até leres a imagem, a ligação fica em `indice`, ou em `hip` se assenta só nos nomes.
- **Pai que casou duas vezes:** um assento tardio pode pôr a segunda mulher no lugar da mãe. Antes de escolher, procura o segundo casamento do pai e o batismo do filho.
- **Irmãos pelo catálogo:** pesquisa nos títulos os nomes do pai e da mãe juntos, em casamentos, óbitos, passaportes e processos. São pistas: confirma que não são homónimos, nem o próprio antepassado registado com outro nome. O batismo de um irmão que nomeie os avós pode provar uma geração inteira.
- **Inventários, órfãos e capelas:** procura pelo nome de cada membro do casal. Os resumos podem dar datas aproximadas de morte, irmãos que faltavam e uma ligação entre gerações. Para provar, lê ou pede o processo.
- **Elos fracos cedo:** corre a procura de elos fracos (`scripts/elos_fracos.py`) logo que a árvore tenha umas gerações, e de novo sempre que cresça muito. No teste, mais de cem antepassados dependiam de um só resumo do catálogo, e duas imagens resolveram.
- **Irmãos, sem juntar homónimos:** exige o nome igual e uma janela de anos, e salta casais de nomes muito comuns. Um «irmão» com o mesmo primeiro nome e um ano de nascimento ao lado do ano estimado pela idade é quase sempre o próprio antepassado. Procura também meios-irmãos, pelos pais que casaram duas vezes.
- **Casamentos antigos:** títulos do género «noivo c.c. noiva» permitem achar o casamento dos pais; confirma sempre na imagem e com o casamento seguinte, que nomeie os avós.
- **Certidões copiadas** no livro da freguesia do noivo e batismos que escrevem os quatro avós sobem várias pessoas de uma imagem: procura-os primeiro.
- **Só se sabe o nome dos pais vivos:** ainda não dá para procurar os avós. Pede primeiro a certidão de nascimento (cópia integral) da própria pessoa, ou do pai e da mãe: é aí que aparecem os nomes dos avós. Só depois procura os casamentos deles.
- **Passaportes e processos achados só por nomes** dão quase sempre homónimos.

## Ao ler o livro
- **«Ilegível» não é «não encontrado».** Se a tinta comeu o assento, regista-o como ilegível, com a cota.
- **Lê até ao fim e a página seguinte:** um assento pode estar anulado por erro, com a versão certa depois.
- **As datas do catálogo às vezes erram** em anos: confirma pelo livro.
- **Arquivo da Madeira:** a ficha do casamento abre muitas vezes só as imagens desse assento, e é o atalho mais rápido. Num livro com um assento por página, o número da imagem anda perto do dobro da folha. Se o visualizador deixar de carregar, faz uma pausa e trabalha no catálogo.

## Juntar listas sem repetir pessoas
Ao juntar irmãos vindos de duas pesquisas, compara primeiro a referência do documento: a mesma referência é a mesma pessoa. O batismo de uma lista e o casamento civil de outra, com os mesmos pais e o mesmo ano de casamento, são uma só ficha com dois factos. Dois batismos em anos diferentes ficam separados (o primeiro filho pode ter morrido). Corre a auditoria antes de dizer quantas pessoas tem a árvore.
