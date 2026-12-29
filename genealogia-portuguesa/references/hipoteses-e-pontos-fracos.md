# Hipóteses, pontos fracos e contagem honesta

Lições de uma árvore real com mais de mil pessoas na linha direta, depois de uma ronda em que a contagem tinha crescido depressa demais. Nenhum nome de família entra aqui. Lê isto antes de anunciar uma meta, de aplicar um lote de achados a um GEDCOM ou de escolher o próximo livro a ler.

## 1. Hipótese não é pessoa falsa, mas não conta como firme

**Hipótese** = ligação feita só por nomes, freguesia e datas, sem filho, avós, alcunha ou outro dado que a confirme. A pessoa fica na árvore, marcada, **fora da contagem firme**.

- Mantém sempre separadas três contagens: **firmes** (Provado + Provável), **em dúvida** (há assento à vista, mas falta confirmar), **hipóteses** e **só em índice** (`indice`: catálogo, resumo ou transcrição, até se ver a imagem). Diz as quatro ao utilizador, nunca só a soma. Só as firmes entram na história como facto.
- Os rótulos são os códigos de `provas-e-organizacao.md`: Provado = `orig`, Provável = `prob`, Em dúvida = `duv`, Hipótese = `hip`.
- **Um conflito por resolver** (datas, nomes ou duas fontes que se contradizem) não deixa a ligação passar de Em dúvida.
- Uma meta («chegar às mil») só se anuncia com assentos lidos. Se uma contagem inflacionada foi dada por engano, corrige-a logo e diz quanto era firme.
- Padrinhos com os mesmos nomes dos pais **não são prova**: nomes comuns repetem-se por coincidência. Vale o padrinho com parentesco escrito («tio», «avô»).
- **Para subir de hipótese são precisos dois indícios independentes** além de nomes, freguesia e datas. Servem: um sítio ou morada que se repete; um ofício ou alcunha; um parentesco escrito; uma dispensa cujo grau bate com o parentesco calculado na árvore (cuidado: pode ser afinidade); o mesmo cônjuge e os mesmos pais num óbito.
- Quem lê o assento para decidir não deve ver os nomes que a árvore espera. Se os nomes lidos forem outros, o ramo sai.

## 2. Método por ponto fraco

Cada ramo de hipóteses costuma pender de **uma só ligação** (o ponto fraco): uma pessoa firme cuja ligação aos pais assenta só em nomes.

1. Lista os pontos fracos e, para cada um, quantas pessoas **soltaria já** e quantas ficam atrás. `scripts/elos_fracos.py` faz o primeiro cálculo.
2. **Ler assentos dentro do ramo não solta ninguém**: só a ligação do ponto fraco o faz. Lê primeiro o nó que desbloqueia mais pessoas.
3. Calcula o ganho **conjunto**, sem contar ninguém duas vezes: dois pontos que apontam para o mesmo casal valem uma vez só. Simula no ficheiro, por ordem.
4. Depois de cada ronda recalcula: aparece uma segunda camada de pontos fracos por trás da primeira.
5. «Sair de hipótese» não é «Provado»: a pessoa volta ao rótulo que tinha antes.
6. Antes de ler, vê se a prova já existe nas notas ou numa ficha antiga (um óbito lido há dias dava os pais e ninguém o tinha ligado). Uma dispensa ou um óbito já lido resolve muitas vezes sem abrir nenhum livro.
7. Um ponto fraco pode **cortar** o ramo em vez de o provar (o noivo lido era outro homem). É um bom resultado: tira pessoas falsas da linha.

## 3. Onde costuma estar a prova (Madeira, séculos XVIII-XIX; confirmar noutras regiões)

- **Óbitos a partir de 1859-60**: nomeiam os pais e o cônjuge. É a melhor prova para ligar uma pessoa aos pais e ao marido ou à mulher em simultâneo.
- **Batismos de c. 1727 a 1762** nomeiam os quatro avós; **a partir de c. 1860** voltam a nomear. Os de c. 1760 a 1859 só dão pais, morada, ofício e padrinhos. Antes de 1727, quase nunca. Confirma a janela em cada livro (medida em livros do Estreito e de Câmara de Lobos).
- **Casamentos** nomeiam os pais; o que falta quase sempre é provar que o casal do assento é o da árvore.
- **Descrições por extenso no catálogo do ABM** (processos, capelas, testamentos): resumos de arquivista, úteis para confirmar um apelido ou uma relação e para achar o assento, mas são índice, não imagem. Regista como alerta e não corrijas a árvore sem ler o documento.
- ABM, API de descrições: filtros por série (por exemplo `PCML03/002` e `PFUN07/002`; `PFUN05` é Santo António, não outra freguesia) e por datas (`UnitDateInitial` menor/maior que) cruzam títulos com os casais sem pais sem abrir imagens.

## 4. Leitura difícil

- **Tinta que vaza do verso**: a escrita da página de trás aparece espelhada e mistura-se com a da frente. Ampliação (tamanho original) e a leitura da página seguinte ajudam; se ainda não se lê, o assento fica «não lido».
- **Imagem partida entre páginas ou colunas**: um assento pode estar na metade esquerda de uma imagem de duas páginas (caso real: o casamento procurado estava na metade esquerda de uma única imagem do FamilySearch e tinha sido dado como inexistente). Antes de dizer «não está», lê as duas metades e a imagem seguinte; um assento começa por vezes no fundo de uma página e acaba no topo da outra.
- **Segunda leitura cega independente antes de Provado**: outra ferramenta ou outro modelo, sem ver a primeira leitura nem os nomes esperados (dá às imagens nomes neutros, sem apelidos), e depois comparação palavra a palavra (`scripts/comparar_leituras.py`). Nos casos difíceis (tinta vazada, letra apertada, margens) um modelo maior leu muito melhor do que um mais pequeno: usa-o só nesses casos, para poupar.
- **Reconfirma sempre as leituras que decidem uma identidade**: Barbora ou Barbosa, José ou João, Paio ou Pico (de um topónimo), Ferreira ou Pereira, Martins ou Martinho, Canha ou Cunha. Uma troca destas muda a pessoa. Aceita grafias próximas **na pesquisa**, mas na ligação exige o assento.

## 5. Duplicados e gerações trocadas

- Audita os **pais que aparecem como avós** de si próprios ou de irmãos: é o sinal de uma geração a mais (um homem nascido em 1720 não pode ser pai de quem casou em 1746). Normalmente são a mesma pessoa duplicada.
- O mesmo casal com «Manuel» e «Manoel», ou com um apelido lido de duas formas, conta duas vezes. **Funde só com duas provas** (por exemplo casamento e filhos coincidentes) e marca o duplicado em vez de o apagar.
- Dois homónimos na mesma freguesia casados com mulheres diferentes não se fundem pelo nome.

## 6. Ferramentas de lote

- **Faz backup antes de cada ronda** e escreve o que mudou.
- Scripts que reescrevem notas de um GEDCOM (`release.py` e semelhantes) podem **perder as linhas `CONT`** (continuação) de um bloco de nota e deixar frases cortadas e factos sem fonte. Depois de qualquer script, compara o texto das notas antes e depois e confirma que nenhuma perdeu linhas. Trata `CONC` e `CONT` as duas.
- Ao contar antepassados seguindo `FAMC`, corta o valor ao primeiro espaço: pode vir texto colado.
- Quem aplica achados é **uma só sessão**; as outras só escrevem ficheiros de achados com cada afirmação etiquetada FACTO, INFERÊNCIA ou HIPÓTESE.

## 7. Ritmo nos arquivos

No máximo duas sessões de leitura no ABM em simultâneo, com pausas (cerca de 100 imagens seguidas fazem o visualizador limitar). O FamilySearch abre um filme direto com o parâmetro de imagem (`i`), sem passar pela lista. Tudo a ritmo humano, na sessão da própria pessoa.

## 8. Privacidade

Estas lições valem sem nomes. Num artefacto ou num ficheiro partilhável, não publiques vivos nem os nomes dos familiares próximos, e mantém privado o conteúdo da árvore da pessoa.

## 9. Rótulos, auditoria e contagem (segunda ronda)

- **Define os rótulos uma vez e escreve a definição no ficheiro.** Uma proposta que funcionou: Provado = três assentos vistos, ou dois com prova direta; Provável = dois; Em dúvida = um. Índice e catálogo não contam como assento visto. Um campo «imagem vista: sim / não / por confirmar» em cada ligação evita rótulos genéricos («Provado» sem dizer se foi imagem ou índice).
- **Conta por travessia, não por etiqueta.** A contagem a partir da pessoa que pára nas hipóteses não é o número de fichas com rótulo firme (há fichas firmes atrás de uma hipótese). Diz sempre qual das duas é.
- **Audita a árvore de tempos a tempos** (só leitura): ciclos, datas impossíveis, «Provável» sem imagem, notas antigas que ficaram, duplicados. Uma auditoria pode e deve **baixar** a contagem.
- **Casamento ligado só por nomes com mais de 40 anos até ao casamento do filho** fica em Hipótese.
- **Pai ou avô novo pede segunda leitura cega** antes de entrar. Uma ligação entre freguesias aceite e anulada no mesmo dia: num assento lia-se um apelido e no outro um parecido.
- Quando uma hipótese passa a firme, procura logo **duplicados** e **pais já lidos** em notas de outras fichas.
- **Antes de mandar ler um assento, procura-o pelos nomes** nos achados anteriores: quem leu pode não ter citado o identificador do item.

## 10. Indícios que renderam (indício, não prova)

- O **apelido de um avô ou avó que reaparece nos netos** (não vale se já é o apelido do pai ou da mãe).
- Os **nomes próprios e apelidos dos filhos comparados com os dos tios** já na árvore; os casamentos de irmãos, procurados por um apelido raro.
- Um **batismo pode excluir o casal homónimo**: relê os motivos das ligações recusadas contra os batismos novos.
- Variantes na pesquisa: um apelido no masculino e no feminino (Gramacho/Gramacha), Alves/Álvares; um apelido raro com dois nomes próprios, sem exigir os dois apelidos.
- «Par único no índice» não é identificação.

## 11. Fontes que costumam escapar (Madeira; confirmar noutras regiões)

- **Livro «sem imagem» no ABM**: num livro misto, procura a ficha irmã com a mesma cota (batismos, casamentos, óbitos); as imagens do livro inteiro podem estar só numa delas. Confirma abrindo.
- **Róis de crismados** (série /005 da freguesia, muitas vezes dentro dos livros de batismos, 1575-1814): em alguns anos dão o filho com os pais. Servem de segundo assento, não provam a identidade do noivo. Vê também a imagem anterior.
- **Índices manuscritos de batismos** (no fim do livro ou em filme do FamilySearch) dão segundo assento para muitos casais de uma vez.
- **Óbitos com testamento** e **registos de testamentos** (Câmara ou Misericórdia): o catálogo e artigos do arquivo regional publicam cotas.
- **Descrições de capelas e de inventários de órfãos** no catálogo: cruzam apelidos e relações; são índice.

## 12. Carregar a árvore em sites

Exporta uma cópia: vivos das gerações próximas privados, sem colaterais sem datas, só o rótulo de certeza nas notas, e o original intacto. Não carregues hipóteses numa árvore mundial partilhada (Geni): espalham-se. O carregamento e a leitura nos sites que proíbem agentes de IA são da pessoa.

## 13. Rever antes de ler mais

Numa árvore grande, parte do ganho não pede leituras novas. Por esta ordem, numa pesquisa real:

1. **Revê os rótulos.** Há ligações «Prováveis» cujas notas já citam três ou mais assentos. Sobem só se cada assento foi visto na imagem, escreve a pessoa e a ligação não assenta só em nomes. Se falhar, anota porquê.
2. **Cruza o que já leste.** Um assento lido para um casal pode nomear os pais ou avós de outro.
3. **Antes de baixar um rótulo, lê todas as notas da pessoa** e dos parentes: a prova pode estar na ficha ao lado.
4. **Lê os assentos que nomeiam os quatro avós.** Casamentos de irmãos ou netos e batismos da janela em que o livro escreve os avós (secção 3): um só assento serve várias gerações. Testa primeiro três; se o livro não escreve os avós, muda de via.
5. **Segunda leitura cega** aos achados com uma só leitura, antes de mexer na árvore.

Depois de uma ronda grande, sorteia ligações firmes e relê-as às cegas (`scripts/amostra_cega.py`): mede quantas estavam erradas em vez de o supor. Quem relê não pode ter visto a árvore nem a chave, nem sequer noutra tarefa; se viu, regista que a releitura não foi cega.

## 14. Muitas pessoas primeiro, provas depois

Quando a pessoa quer uma árvore grande, trabalha em duas voltas e diz-lhe qual está a decorrer.

1. **Descobrir.** Sobe o mais que as pistas deixam. Uma ligação feita só por nomes, freguesia e datas entra como hipótese, marcada, e nunca conta como firme.
2. **Provar, casal a casal.** Começa pelos casais que seguram mais gente (secção dos pontos fracos). Para cada um:
   - lê o **casamento** e pede uma **segunda leitura cega**;
   - junta a **lista completa dos filhos** do casal, pelos batismos da freguesia nos anos prováveis. A lista mostra filhos que morreram e cujo nome passou a outro, separa casais homónimos e revela uma ligação impossível (datas sobrepostas, duas mães);
   - sobe ou baixa o grau com o que se leu. Uma ligação que não aguenta passa a em dúvida ou a hipótese.

**Explica sempre a contagem quando ela muda.** Diz quantas pessoas entraram, quantas subiram a firmes, quantas passaram a em dúvida ou a hipótese, e porquê. Um número de firmes que desce depois de uma ronda de provas não é trabalho perdido: são erros apanhados.

## Contraprova: tenta deitar abaixo o que acabaste de subir

Depois de uma série rápida de subidas de grau, faz uma passagem só para as refutar. Para cada ligação escreve primeiro **o que a faria cair** e vai procurar isso.

- **Um único casal com aqueles nomes no catálogo, mais filhos desse casal, não chega.** Só chega quando o próprio antepassado aparece batizado como filho do casal, ou quando uma alcunha, um sítio ou um apelido raro o prende. O resto fica `duv`, com a reserva escrita.
- **Procura o segundo casal:** os mesmos nomes na freguesia ao lado, ou um casamento anos antes ou depois.
- **Procura o índice dos batismos:** dois filhos com o mesmo nome, ou uma criança que pode ter morrido, mudam a resposta.
- **Se o livro dos anos em falta não foi visto, escreve-o:** «resiste, mas não vi de tal ano a tal ano».
- O que resiste fica igual; o que cai desce de grau e leva consigo os antepassados que dependiam dele. Diz o número à pessoa sem o esconder.
