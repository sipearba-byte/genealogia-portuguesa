# Ler manuscritos com IA: protocolo

*Verificado em dezembro de 2026.*

## O que se sabe (e o que não se sabe)

- **Não existe nenhuma medição publicada** da taxa de erro de um modelo de IA em registos paroquiais portugueses. Os números que existem são de outros documentos e outras línguas. Por isso: **faz um piloto antes de confiar num livro** (secção 3).
- O modelo de reconhecimento de manuscritos aberto para português antigo é o **"Portuguese Handwriting 16th–19th centuries"** (projeto TraPrInq, no Transkribus): cerca de 5% de erro por carácter no seu conjunto de validação, treinado em processos da Inquisição (1536–1821). Mantém grafia e abreviaturas. Testado em registos paroquiais de Coimbra sem taxa publicada; a autora conclui que a revisão humana continua indispensável. A conta gratuita do Transkribus dá alguns créditos por mês (≈1 por página manuscrita).
- Em manuscritos ingleses dos sécs. XVIII–XIX, os modelos multimodais de topo já leem melhor do que o reconhecimento especializado (erros de 1–5% por carácter). O erro mais comum (~60%) é a **normalização**: o modelo escreve a forma mais provável em vez da que está no papel. Nomes e números são uma minoria dos erros — mas são os que importam.
- O erro inverso também existe: o modelo **inventa arcaísmos** que não estão na fonte.
- **Pedir ao mesmo modelo que se corrija não ajuda**, e corrigir só a partir do texto (sem a imagem) pode piorar.
- O que mais ajuda é **comparar leituras de modelos de famílias diferentes** e rever só onde discordam: num estudo em inglês, as divergências cobriram ~4% do texto e apanharam ~3/4 dos erros restantes.
- A transcrição automática do FamilySearch (texto completo) tem erros; o próprio FamilySearch manda verificar a imagem. Também troca papéis: num assento açoriano, deu à criança os pais da madrinha (relato de utilizadores). Usa-a só para encontrar o assento.
- **Quando duas ou três leituras concordam, podem estar todas erradas.** No estudo de 2026 com três modelos, cerca de 33 erros passaram por todos porque todos leram o mesmo errado. A concordância diminui a revisão, não a dispensa nos nomes, datas, pais e padrinhos.
- Os modelos têm enviesamento para o inglês: os números ingleses não se transferem diretamente para um pároco rural de 1640.

## Protocolo

1. **Segmentar**: um assento de cada vez (o nome na margem e a data são as âncoras). Em projetos grandes, ~1 em cada 6 "registos" extraídos automaticamente eram dois assentos fundidos — e o padrinho de um passava para o outro.
2. **Transcrição diplomática** primeiro: tal como está escrito, com as abreviaturas, sem corrigir. Marca `[?]` nas leituras incertas e `[ilegível]` no que não se lê. Nunca completes um nome "pelo contexto". Dá a cada linha uma confiança (alta, média, baixa), para se rever primeiro as baixas na imagem; a confiança dada pelo modelo não é prova.
3. **Segunda leitura cega**: outro modelo, de outra família (ou o modelo do Transkribus como testemunha não-IA), sem ver a primeira leitura.
4. **Comparar** (`scripts/comparar_leituras.py`) e rever à vista só as divergências — e **sempre** nomes, datas e números, mesmo quando concordam.
5. **Expandir abreviaturas** com um glossário, guardando as duas formas (`Glz` → `Gonçalves`). Nunca normalizar apelidos.
6. **Extrair** para o esquema fixo do tipo de assento (`templates/assento.json`), com o trecho de origem em cada campo.
7. **Verificar**: campos obrigatórios presentes (ex.: batismo sem pai nem nota de "pais incógnitos" → suspeito), datas coerentes com o livro e com os assentos vizinhos, nenhum nome copiado do assento ao lado.
8. Marca o facto com `nivel: "transcricao"` até alguém confirmar na imagem; aí passa a `imagem`.

## Tamanho da imagem

Os modelos reduzem as imagens grandes antes de as ver. Nos modelos Claude recentes o limite é de cerca de 2576 píxeis no lado maior e 4784 quadrados de 28 por 28, segundo a documentação da Anthropic (janeiro de 2027). Uma página de 1900 por 2800 já passa do limite.

- Corta a página em pedaços com uma faixa repetida e lê-os no tamanho original (`scripts/cortar_pagina.py`). Para modelos antigos, usa o limite de 1568.
- Num teste em três páginas da Inquisição, legíveis, o mesmo modelo errou 1,7, 2,6 e 4,6 letras em 100 com a página inteira e 1,2, 2,4 e 3,8 com duas tiras. O ganho é pequeno e gasta o dobro das imagens: vale a pena em páginas grandes ou de letra miúda.
- Descarregar o original é sempre melhor do que ampliar uma imagem pequena.

## Piloto por livro

Antes de processar um livro inteiro: 10–20 assentos lidos à vista por uma pessoa, comparados com a leitura do modelo. Regista a taxa de erros **em nomes, datas e filiações** (não por carácter). Se for alta, o livro é revisto assento a assento.

## Problemas de página

- Páginas com **duas colunas** (passaportes, bilhetes de identidade, róis): o modelo pode atribuir a uma pessoa o bloco de outra. Confirma a que coluna pertence cada bloco.
- **Notas marginais** (morte em criança, legitimação, casamento posterior) são lidas à parte e ligadas ao assento.
- **Cópias em mau estado**: o mesmo assento pode existir noutra cópia do livro (original e traslado); procura a outra.

## Divulgação

Quando partilhares, diz que a transcrição foi proposta por IA e verificada — ver `privacidade-e-etica.md`.

## Quando a imagem não aparece
Se a captura diz que a imagem foi removida, está em branco ou o zoom devolve só o fundo, **não há leitura**: qualquer texto que o modelo produza é invenção. Confirma que a imagem existe antes de ler, faz um zoom por imagem e apaga as notas escritas a partir de capturas vazias. Ver armadilha 51.

## Usar o que a pessoa já confirmou como teste

Assentos que a pessoa já leu e confirmou servem de teste: pede a leitura sem mostrar os nomes e compara. Mede duas coisas em separado, porque falham de maneiras diferentes: **encontrou o assento certo?** e **leu-o bem?** Um assento bem transcrito da criança errada é o pior erro. Onde as leituras discordam, volta à imagem: nem a primeira leitura nem a confirmada ganham sem se ver. Vê também quantos erros estavam assinalados com `[?]`.

## Imagens «melhoradas» por IA generativa

Nunca leias nomes numa imagem que uma IA generativa redesenhou para ficar «mais legível»: o modelo pode inventar letras com ar convincente. Usa só ampliação, contraste, escala de cinzentos ou subtração do verso, que não criam traços novos, e confirma sempre no original.
