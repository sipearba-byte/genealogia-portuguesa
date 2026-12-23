# Hipóteses, pontos fracos e contagem honesta

Lições de uma árvore real com mais de mil pessoas na linha direta, depois de uma ronda em que a contagem tinha crescido depressa demais. Nenhum nome de família entra aqui. Lê isto antes de anunciar uma meta, de aplicar um lote de achados a um GEDCOM ou de escolher o próximo livro a ler.

## 1. Hipótese não é pessoa falsa, mas não conta como firme

**Hipótese** = ligação feita só por nomes, freguesia e datas, sem filho, avós, alcunha ou outro dado que a confirme. A pessoa fica na árvore, marcada, **fora da contagem firme**.

- Mantém sempre separadas as contagens: **firmes** (Provado + Provável + Em dúvida com assento à vista) e **hipóteses**. Diz as duas ao utilizador, nunca só a soma.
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
- **Segunda leitura cega independente antes de Provado**: outra ferramenta ou outro modelo, sem ver a primeira leitura nem os nomes esperados, e depois comparação palavra a palavra (`scripts/comparar_leituras.py`). Nos casos difíceis (tinta vazada, letra apertada, margens) um modelo maior leu muito melhor do que um mais pequeno: usa-o só nesses casos, para poupar.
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
