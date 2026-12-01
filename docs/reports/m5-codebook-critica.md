# Manual breve de anotação de críticas a Lula e Bolsonaro

**M5 · Versão 0.2 proposta para revisão dos voluntários · 2026-12-01**

O objetivo é identificar avaliações negativas dirigidas a Luiz Inácio Lula da Silva ou Jair Bolsonaro na contribuição de quem escreveu a mensagem focal. A crítica pode tratar de conduta, caráter, competência, política pública ou responsabilidade por um acontecimento. A unidade é a **mensagem focal × candidato**. Registre um resultado para Lula e outro para Bolsonaro. [Taxonomia de origem](m1-political-language-taxonomy.md)

## Identifique a voz

Leia o corpo focal primeiro. Em uma resposta ou em um comentário de citação, use a mensagem de contexto fornecida para identificar referências ou interpretar a resposta. Atribua a avaliação à pessoa que escreveu o corpo focal quando essa pessoa a expressa ou adota. Registre uma crítica apenas reproduzida como fala atribuída. Um desmentido pode ter uma avaliação própria de outro alvo. Em uma republicação nativa, o corpo focal é o da mensagem original. Sua anotação descreve a voz de quem a escreveu. A ligação com quem republicou é registrada à parte.

## Identifique o alvo e a avaliação

- **Explícito** quando o texto focal identifica o candidato por nome, sobrenome, apelido ou hashtag diretamente identificável, como `#lulinha`. O contexto pode confirmar essa leitura.
- **Inferível** quando pronome, elipse ou referência indireta identifica o candidato com apoio suficiente do texto ou contexto. Marque `incerto` se houver uma referência plausível ainda ambígua, ou `ausente` se o candidato não for um referente da contribuição focal.
- **Apelidos depreciativos.** Um apelido usado como nome identifica o candidato. Para registrar crítica, busque uma avaliação na contribuição focal, como um predicado negativo ou um vocativo cujo uso como insulto seja identificável pela formulação ou pelo contexto. Use `Indeterminado` quando houver uma dúvida concreta sobre essa função. Aplique o mesmo critério a Lula e Bolsonaro.
- **Pessoas e instituições associadas.** Verifique quem recebe a avaliação. Se a crítica recair sobre um familiar, partido, apoiador ou instituição, registre o candidato como presente sem crítica quando ele for mencionado, ou como ausente quando não for um referente. Registre crítica própria se a contribuição atribuir ao candidato responsabilidade negativa. A posição gramatical e a proximidade entre o nome e a avaliação são pistas para identificar o referente.
- **Ironia e avaliação implícita.** Uma construção contrafactual, contraste, negação, concordância ou predicado avaliativo pode sustentar uma leitura negativa. Se houver indício concreto e a leitura continuar ambígua, marque `Indeterminado`. Se o candidato for identificável e faltar indício concreto de avaliação negativa, marque `Alvo presente, sem crítica própria`.
- **Contexto indisponível.** Considere a falta de uma mensagem anterior, imagem, vídeo ou link quando ela impedir resolver uma dúvida concreta sobre alvo, voz ou sentido. Um link indisponível, por si só, não torna a classificação indeterminada.

## Registre um rótulo por candidato

| Rótulo | Aplicação |
| --- | --- |
| **Crítica própria** | A contribuição focal expressa ou adota uma avaliação negativa do candidato ou lhe atribui explicitamente responsabilidade negativa. Inclui ironia interpretável com evidência textual suficiente. Uma mensagem pode conter elogio e crítica. |
| **Alvo presente, sem crítica própria** | O candidato é um referente identificável, mas a contribuição apenas informa, elogia, defende, menciona, pergunta sem imputação clara ou relata/rebate crítica alheia sem adotar uma avaliação negativa. |
| **Alvo ausente** | O candidato não é um referente da contribuição focal. A presença do nome só no contexto fornecido não basta. |
| **Indeterminado** | Há indício plausível de que o candidato possa ser o alvo ou de que uma avaliação possa ser crítica própria, mas referente, voz, sentido ou contexto permanecem incertos. |

## Sequência de decisão

1. Leia o texto focal e identifique, para cada candidato, se ele é um referente explícito, inferível, incerto ou ausente. Consulte o contexto quando ele puder resolver uma dúvida concreta.
2. Localize a avaliação, se houver, e verifique quem a formulou, a quem ela se dirige e se quem escreveu o texto focal a adotou ou rebateu.
3. Escolha o rótulo por candidato. Registre `Alvo ausente` quando ele não for um referente e `Indeterminado` quando uma dúvida fundamentada impedir a decisão.
4. Copie os trechos pertinentes e registre a suficiência do contexto separadamente para cada candidato.

## Campos a preencher

| Campo | Como preencher |
| --- | --- |
| `alvo` e `rotulo` | Use as categorias acima e preencha os dois campos para cada candidato. |
| `evidencia_alvo` | Copie o menor trecho que identifica o referente. Quando a identificação depender do contexto, indique a origem do trecho e, se houver, copie a retomada no texto focal. A evidência de alvo e a de crítica podem ser lidas em conjunto. |
| `evidencia_critica` | Preencha somente para **Crítica própria**. Copie o menor trecho focal suficiente, preservando a grafia e incluindo negações ou marcas de concordância relevantes. Em “Isso mesmo!”, a evidência focal é a concordância. A avaliação adotada está na mensagem de contexto. |
| `fala_atribuida` | Use `citada/relatada`, `rebatida` ou `adotada` quando a avaliação negativa vier de outra voz. A adoção pode ser explícita ou inequívoca no contexto fornecido. Combine **Crítica própria** com `adotada` quando a crítica registrada for aquela que o autor focal adotou. Se ele formular sua própria crítica à fala citada, use `não se aplica` para essa crítica. Use também `não se aplica` quando nenhuma avaliação negativa de outra voz se aplicar ao candidato. |
| `suficiencia_contexto` | Marque `dispensável` quando o texto focal bastar, `usado e suficiente` quando o contexto for necessário e resolver a dúvida, ou `necessário e insuficiente` quando faltar informação decisiva. A leitura do contexto, por si só, não determina o rótulo. |
| `incerteza` | Em **Indeterminado**, registre o menor trecho que produz a dúvida, quando houver, e explique o motivo. Exemplos incluem referente ambíguo, voz incerta, ironia, mídia indisponível ou trecho possivelmente incompleto. Reticências também podem ser pontuação expressiva. |
| `tempo_segundos` | Registre por item apenas o tempo ativo efetivamente medido, incluindo a leitura do texto e do contexto e o preenchimento dos campos. Se não houver medição confiável, deixe o campo vazio e informe a limitação à coordenação. |

Preserve a chave do item, o texto focal e o texto de contexto tal como aparecem no arquivo. Se o contexto vier vazio, mantenha-o vazio. A convenção proposta para esta versão é deixar evidências e incerteza vazias quando o campo não se aplicar. Reserve `não se aplica` para `fala_atribuida`. Campos obrigatórios vazios indicam que ainda falta anotação. Evite usar travessão como marcador.

Um registro sem corpo recuperável pertence ao fluxo de cobertura. Não preencha um rótulo textual quando o corpo não foi apresentado. Uma crítica factual ou uma alegação falsa pode receber o mesmo rótulo textual de crítica. Este manual mede avaliação expressa.

## Exemplos de calibração

Exemplos inventados para mostrar fronteiras de decisão.

| Corpo focal e contexto quando necessário | Lula | Bolsonaro | Evidência decisiva |
| --- | --- | --- | --- |
| “Lula perdeu a chance de explicar a proposta.” | Crítica própria | Alvo ausente | A contribuição atribui diretamente uma falha a Lula. |
| “Bolsonaro chega ao estúdio às 20h.” | Alvo ausente | Alvo presente, sem crítica própria | Informação sem avaliação. |
| “O comentarista chamou Bolsonaro de incompetente.” | Alvo ausente | Alvo presente, sem crítica própria | A avaliação pertence ao comentarista. |
| “Disseram que Lula foi desonesto. Essa acusação é injusta.” | Alvo presente, sem crítica própria | Alvo ausente | A contribuição rebate a crítica citada. |
| “Chamaram Bolsonaro de despreparado. Concordo, ele nem respondeu à pergunta.” | Alvo ausente | Crítica própria | “Concordo” e a justificativa adotam a avaliação. |
| “Lula fugiu da pergunta e Bolsonaro inventou outra desculpa.” | Crítica própria | Crítica própria | Há avaliação separável dos dois candidatos. |
| Resposta “De novo fugindo da pergunta...” a “O que acharam da resposta do Lula sobre emprego?” | Crítica própria | Alvo ausente | O contexto fixa o alvo e o comentário fornece a avaliação. |
| “Lula explicou bem, mas sua proposta ignora quem está sem trabalho.” | Crítica própria | Alvo ausente | A segunda oração expressa avaliação negativa apesar do elogio. |
| “Grande resposta... 🙄” em uma conversa sobre respostas dos dois candidatos, sem a mensagem anterior recuperada | Indeterminado | Indeterminado | Há possível avaliação irônica, mas o alvo é desconhecido. |
| “Os apoiadores de Bolsonaro interromperam o debate, que desrespeito.” | Alvo ausente | Alvo presente, sem crítica própria | O candidato é referido. A avaliação recai sobre os apoiadores. |
| “Maravilha, hein, Bolsonaro? Mais uma promessa jogada fora.” | Alvo ausente | Crítica própria | A segunda frase esclarece a avaliação irônica. |
| “Bozo chegou ao debate.” | Alvo ausente | Alvo presente, sem crítica própria | O apelido funciona como nome. |
| “Bolsonaro é um palhaço.” | Alvo ausente | Crítica própria | A expressão predica uma avaliação negativa de Bolsonaro. |
| “Se Lula fizesse tudo que promete, o Brasil seria a maior potência do mundo…” | Crítica própria | Alvo ausente | A construção contrafactual implica que Lula não cumpre tudo o que promete. |
| “Isso mesmo!”, em resposta direta a “Lula foi irresponsável nessa decisão.” | Crítica própria | Alvo ausente | A resposta adota inequivocamente a avaliação alheia. |
| “A mansão de Jair Renan é um absurdo.” | Alvo ausente | Alvo ausente | A avaliação é dirigida à mansão de Jair Renan. |

## Encerramento da calibração

A concordância independente original informada pela coordenação foi de **89,58%**. Preserve as respostas originais e as estimativas de tempo registradas na calibração. Exclua tempos estimados da análise quantitativa de duração. As decisões discutidas depois da leitura independente orientam esta revisão. A concordância da etapa principal será calculada com as respostas independentes dessa etapa.

Antes de iniciar a etapa principal, confirmem a convenção de campos vazios e a redação das regras. Depois, usem a mesma versão do manual e preencham cópias separadas do pacote, sem consultar as respostas da outra pessoa. [Plano do piloto](m5-criticism-annotation-pilot.md)
