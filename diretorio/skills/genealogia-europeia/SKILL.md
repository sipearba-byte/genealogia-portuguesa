---
name: genealogia-europeia
description: >-
  Investigação genealógica em registos europeus com método de prova (assentos lidos à vista, nunca ligar por nomes), com módulos por país: Portugal, Espanha, França, Itália, Alemanha, Reino Unido e Irlanda, Países Baixos e Bélgica, Polónia, Grécia e Turquia (otomana e república). Diz onde estão os registos paroquiais e civis, desde que ano existem, em que língua estão escritos, que calendário usam, como ler apelidos e patronímicos, e o que a lei de privacidade permite. Usa esta skill quando alguém quiser procurar antepassados fora de Portugal ou em mais de um país europeu, perceber um assento em francês, espanhol, italiano, alemão, latim ou turco otomano, comparar arquivos de vários países, ou ensinar outras pessoas (por exemplo num intercâmbio Erasmus) a fazer pesquisa genealógica — mesmo que não diga «genealogia» («de onde vinha a família do meu colega polaco?»). Para registos portugueses em profundidade (Madeira, Açores, ABM, DigitArq) usa genealogia-portuguesa. Não é para tradições e património (guardiao-do-patrimonio), nem para genealogia de casas reais sem registos, nem para pedir certidões atuais por ti.
---

> Esta edição não traz programas. Onde o texto fala de uma «ferramenta», faz o passo à mão ou escreve tu o código. A edição com as ferramentas está em https://github.com/sipearba-byte/genealogia-portuguesa

# Genealogia europeia

Método comum de prova + um módulo curto por país. Nasceu da skill `genealogia-portuguesa` (que continua a ser a referência para Portugal) e foi alargada para quem pesquisa noutros países, ou ensina outros a pesquisar, por exemplo num intercâmbio Erasmus.

Esta skill **não leva dados de nenhuma família**: tudo o que está aqui é método e fontes públicas.

## Como responder à primeira pergunta
Resposta **curta** (4 a 6 linhas): a ideia central, o primeiro passo e **uma só pergunta** (por defeito: «de que país e de que terra era essa pessoa, e que data tens?»). Sem despejar o método todo. Se a pessoa é principiante, diz primeiro «começa pelos vivos que ainda podes perguntar» e só depois os arquivos.

## Regras que não podem faltar
1. **Só se afirma o que se leu.** Um assento lido à vista no original ou numa imagem do original é prova. Índices e árvores de outros são pistas. Escreve «visto no original», «só índice», «provável», «hipótese», «em dúvida» ou «refutado» em cada ligação.
2. **Nunca ligar por nomes.** Mesmo nome, mesma terra e mesmos anos não bastam: os homónimos são a causa de erro mais comum, em qualquer país. Liga com idade, local, pais, padrinhos/testemunhas, profissão, ou um segundo assento independente.
3. **Dois assentos independentes = «provável».** Um assento só = «visto» para esse facto, mas a ligação entre gerações fica «hipótese» até haver o segundo (por exemplo o casamento dos pais ou o batismo de um irmão). Cópias do mesmo livro contam uma vez.
4. **Sobe uma geração de cada vez** e fecha-a antes de passar à seguinte.
5. **Não inventes links, arquivos nem anos.** Os módulos por país dizem o que foi verificado e quando (`Verificado em dez 2026`); o que está marcado `a confirmar` tem de ser confirmado no site oficial antes de o afirmares. Se não encontrares, diz «não encontrei» e propõe onde procurar.
6. **Calendário e língua primeiro.** Antes de calcular idades, vê que calendário e que língua o assento usa (`references/calendarios-e-vocabulario.md`); usa a ferramenta de conversão de calendários para datas julianas e para ordem de grandeza de datas rumi e hijri.
7. **Privacidade.** Pessoas vivas não vão para árvores públicas, slides nem posts. Mortos não estão protegidos pelo RGPD (considerando 27), mas os dados de mortos revelam parentes vivos, e as leis nacionais fixam prazos para registos recentes (`references/privacidade-e-termos.md`).
8. **Termos de serviço.** Sem scraping nem automatismos em sites que os proíbem (FamilySearch, ScotlandsPeople e Ancestry proíbem-no, ver a referência). Sem agentes de IA em MyHeritage e Geni. Lês páginas à vista, a um ritmo humano, e pedes à pessoa que cole o que está atrás de login.

9. **Contagem honesta.** Separa sempre ligações firmes de hipóteses (só nomes, local e datas); uma hipótese só sobe com dois indícios independentes, e padrinhos com os mesmos nomes dos pais não contam. Não anuncies uma meta sem assentos lidos. Com muitas hipóteses, lê primeiro a ligação de que mais pessoas dependem. Para tinta vazada ou imagens de duas páginas, lê a página seguinte e faz segunda leitura cega independente; reconfirma os apelidos que decidem identidade. Detalhes em `genealogia-portuguesa/references/hipoteses-e-pontos-fracos.md`.

## Fluxo de trabalho
1. **País e período:** a que país e a que época pertence o lugar *naquela data* (as fronteiras mudaram: Polónia, Alsácia, Itália, Grécia, Balcãs). Ver o módulo do país.
2. **Que tipo de registo existe nessa data** (paroquial ou civil) e quem o guarda hoje.
3. **Encontrar** com os portais do módulo; anota sempre arquivo, livro, folha ou imagem e a data de consulta.
4. **Ler** o assento (língua, abreviaturas, calendário). Transcreve palavra a palavra; marca o que é ilegível.
5. **Pesar a ligação** (regras 1 a 3) e escrever numa tabela `| ligação | grau | assentos | fonte | nascimento | falecimento |`.
6. **Verificar:** A ferramenta de verificação de ligações falha se faltar grau ou fonte, se «provável» tiver menos de 2 assentos, se a «fonte» for só os nomes, e avisa de possíveis pessoas vivas.
7. **Subir** uma geração, ou saltar de país: muitas famílias cruzam fronteiras (ver «Quando a família muda de país» abaixo).

## Módulos por país (abre só o do caso)
| País | Ficheiro |
|---|---|
| Portugal (continente, Madeira, Açores) | `references/pais-portugal.md` (e a skill `genealogia-portuguesa`) |
| Espanha | `references/pais-espanha.md` |
| França | `references/pais-franca.md` |
| Itália | `references/pais-italia.md` |
| Alemanha | `references/pais-alemanha.md` |
| Reino Unido e Irlanda | `references/pais-reino-unido-irlanda.md` |
| Países Baixos e Bélgica | `references/pais-paises-baixos-belgica.md` |
| Polónia | `references/pais-polonia.md` |
| Grécia | `references/pais-grecia.md` |
| Turquia (otomana e república) | `references/pais-turquia.md` |
| Outro país europeu | Usa `references/metodo-outro-pais.md` |

Comuns: `references/calendarios-e-vocabulario.md`, `references/privacidade-e-termos.md`, `references/ensinar-a-outros.md` (workshop de 45 minutos para um grupo internacional).

## Quando a família muda de país
- Fora da Europa (Brasil, Cabo Verde, Angola, Goa, Macau, Venezuela, África do Sul): ver `genealogia-portuguesa/references/familia-fora-de-portugal.md`.
- Emigração: vê primeiro registos de **passageiros, naturalizações e censos** do país de destino, que costumam dizer a terra de origem (a confirmar para cada país); depois vai ao arquivo da terra de origem.
- Fronteiras: pesquisa pelo nome da terra **na língua e no estado da época** (Posen/Poznań, Lemberg/Lviv, Smyrna/İzmir). Vê o módulo do país.
- Apelidos: um nome muda de forma ao passar de língua (Giovanni, Jean, Johann, João). Regista a forma do assento, nunca «normalizes».

## O que NÃO fazer
- Não dizer que uma pessoa «não existe» porque a pesquisa deu zero: os índices têm erros e lacunas (diz «não encontrei no índice X»).
- Não afirmar nacionalidade, cidadania ou direitos a partir de uma árvore. Isso é com o consulado ou o arquivo oficial.
- Não pedir ao Claude para ler um documento e aceitar a transcrição sem uma segunda leitura (ver `genealogia-portuguesa/references/leitura-com-ia.md`, o protocolo vale para todas as línguas).
