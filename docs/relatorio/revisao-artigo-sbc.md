# Revisão do artigo SBC (03/12/2026)

Revisão do `Relatorio_Tecnico_CSBC.docx` (Drive, versão de 04/12 00:21 UTC) contra:
- o template SBC (`docs/relatorio/template-sbc/`);
- o enunciado de Sistemas Embarcados (`docs/Projeto-Embarcados_CesarSchool-CSBC.pdf`, seção 5 e critérios);
- o diário de progresso e o estado do repositório na `main` (7c42867 e 814a00c).

O texto é da equipe: aqui ficam só apontamentos. Cada item diz o problema, onde está e uma sugestão.

## 1. Formato do template SBC

| Regra do template | No artigo | Situação |
| --- | --- | --- |
| A4, margens 3,5 / 2,5 / 3,0 cm, sem cabeçalho e rodapé, sem número de página | A4, 3,5 / 2,5 / 3,0 cm; cabeçalho e rodapé vazios | ✅ |
| Times 12; título 16 negrito; seções 13 negrito; e-mails em Courier New 10 | Times, Courier e Helvetica presentes; tamanhos 16, 13, 12 e 10 | ✅ (conferir no PDF final) |
| Abstract e Resumo com no máximo 10 linhas cada, na primeira página | ~7 linhas cada | ✅ conferir que os dois cabem na 1ª página |
| Legenda de tabela acima, de figura abaixo, Helvetica 10 negrito | tabelas com legenda acima | ✅ |
| Citações no formato [Autor ano] | [Breiman 2001], [Quinlan 1986], [OASIS 2014]… | ✅ |
| Toda referência citada no texto | **Aosong (DHT11), Espressif (ESP32) e Hanwei (MQ-3 e MQ-135) estão na lista e não são citadas** | ⚠️ citar na Seção 2.1 (ex.: "um ESP32 [Espressif n.d.] lê um MQ-3 [Hanwei n.d.]…") ou tirar |
| Referências no estilo do template: `Autor (ano) "Título", Veículo, volume(número):páginas.` | Breiman e Quinlan usam "v. 45, n. 1, p. 5–32" (estilo ABNT) | ⚠️ no estilo SBC: `Machine Learning, 45(1):5–32.` |
| Duas referências com o mesmo autor e "n.d." (Hanwei) | indistinguíveis na citação | ⚠️ usar "n.d.a" e "n.d.b" |

## 2. Estrutura pedida pelo enunciado e pelos exemplos

O enunciado pede: **introdução, metodologia, resultados, códigos em apêndice**. O artigo tem as quatro. Comparando com os artigos do SBCUP e do WCAMA (indicados no enunciado), faltam peças que quase todo artigo desses eventos tem:

1. **Nenhuma figura.** O documento não tem imagem. Os artigos de exemplo trazem pelo menos o diagrama da arquitetura e uma foto do protótipo. Sugestões, todas já no repositório:
   - arquitetura (diagrama do README: ESP32 → Mosquitto → ingestor → PostgreSQL → API/tela; modelo e alerta);
   - foto da montagem e esquemático (`schematics/`);
   - print da tela ao vivo com a classe do modelo (`docs/evidencias/tela-ao-vivo.png`);
   - matriz de confusão do teste (`ml/reports/figuras/matriz_confusao.png`).
2. **Sem trabalhos relacionados.** As referências são só de ferramentas e de dois algoritmos. Uma subseção curta (2–3 parágrafos) com etilômetros de semicondutor e trabalhos de detecção de álcool com MQ-3 e aprendizado de máquina posiciona o protótipo. Precisa de referências reais, buscadas pela equipe.
3. **Pouco do que a disciplina avalia em "Funcionamento".** Os critérios citam comunicação MQTT, IPv6, coleta e dashboard, e o enunciado pede firmware com FreeRTOS. O artigo não menciona:
   - **FreeRTOS** (duas tarefas fixadas em núcleos, fila, `vTaskDelayUntil`);
   - os **tópicos MQTT**, o last will (status `offline`) e o QoS;
   - o **IPv6** (bônus: rede do Compose, Mosquitto em `[::]:1883`, coleta verificada em 03/12);
   - o **alerta pelo Telegram** (bônus);
   - o banco PostgreSQL e a API.
   Um parágrafo para cada, em 2.4, cobre o critério. Material em `docs/embarcados.md`.

## 3. Afirmações que não batem com o repositório

| # | Onde | O artigo diz | No repositório | Sugestão |
| --- | --- | --- | --- | --- |
| 1 | 2.2 e 4 | "o sopro através de papel encharcado com álcool em gel foi estabelecido como **caso positivo**" | No treino, álcool em gel é **`sem_efeito`**; a classe positiva vem só de `drink`. O sopro através do papel com gel não é condição anotada nem foi avaliado pelo modelo. O README diz "sem_efeito: … álcool em gel, borrifo". | Diferenciar os dois casos: gel **perto do sensor** (sem umidade) é negativo; sopro **através** do papel com gel foi escolhido como demonstração do positivo, mas é hipótese, não testada pelo modelo. Senão o leitor vê duas regras opostas para "álcool em gel". |
| 2 | Abstract, Resumo e 2.2 | "um trecho só conta como sopro se o MQ-3 e a umidade sobem em relação aos 15 s anteriores" (26/11) | O modelo servido recorta os sopros por **3 amostras com PPM ≥ 0,6** (bebida) ou **umidade ≥ 60%**; a regra das subidas (`ml/src/regra_subida.py`) ficou **fora da produção**. | Tirar do resumo ou dizer que foi testada e não entrou. |
| 3 | 2.4 | "O Grafana fica para a conferência da coleta" | O Grafana foi **removido em 24/11**; a tela React substituiu (ARCHITECTURE.md). | Trocar por "o Grafana foi usado até 24/11, quando a tela própria o substituiu". |
| 4 | 2.4 | "12 rodadas e 16.221 leituras" | Hoje a API mostra **15 rodadas e 16.399 leituras** (as 3 sessões de sopro sem álcool entraram em 03/12). | Atualizar, ou datar o número. |
| 5 | Abstract, Resumo, 3 e Tabela 3 | Resultados = validação deixando um arquivo de fora de **26/11** (0,919 → 0,946; precisão 0,765) | Resultado atual (`ml/reports/final.json`, 03/12): teste com arquivos nunca vistos, **F1 macro 0,920, acurácia balanceada 0,905, recall de bebida 0,814 (96/118), precisão 0,881, AUC 0,985**; na validação cruzada a floresta (0,914) supera KNN (0,878), árvore (0,874) e o baseline (0,497). | Usar o teste de 03/12 como resultado principal e a comparação de modelos como tabela; os números de 26/11 podem ficar como histórico. |
| 6 | 2.4 e 4 | "A placa ainda não publica no ar" | O firmware publica no MQTT (testado na placa, `docs/embarcados.md`); o que não existe é a placa ligada ao **deploy** na nuvem. | "A placa publica no broker da rede local; a demonstração na nuvem usa o streaming de trechos reais." Do jeito atual, o avaliador de Embarcados pode ler que a placa não usa MQTT. |
| 7 | 2.3 | alerta "com 3 janelas seguidas" | Vale no **modo contínuo** (placa sem sopro marcado); com sopro marcado, cada sopro decide. | Acrescentar "no modo contínuo". |
| 8 | 2.2 e 4 | "Nos arquivos de bebida e de perfume, os sopros de treino não foram marcados" | Correto. Falta dizer que nos arquivos de bebida várias pessoas sopraram em sequência, com um código só. | Uma frase, ligada às limitações. |

## 4. Texto

- **Considerações finais repetem a Seção 2** (enxaguante, sopros não marcados, ganho de 30%) e não trazem conclusão nem trabalhos futuros. Sugestão: 1 parágrafo do que o protótipo entrega, 1 de limitações (generalização por arquivo, poucas sessões de bebida, recorte por umidade em 3 arquivos, enxaguante como caso raro e específico) e 1 de trabalhos futuros (código por pessoa, segunda placa, marcação do sopro na placa).
- **Resultados misturam diário e métrica.** A Seção 3 começa com a correção de tensão de 05–10/11, que é metodologia. Sugestão: resultados só com números finais, tabela e figura.
- **"Precisão e acurácia ficaram mais de 30% acima"** (24/11) sem valor absoluto. Dar os números ou tirar.
- **Tabela 4:** as porcentagens (7%, 20%, 79%) são P(sob efeito) do modelo de 02/12; com o modelo de 03/12 podem mudar. Conferir na aba Modelo antes de fechar.
- **Abstract em inglês:** "Leaving one file out, balanced accuracy went from 0.919 to 0.946" não diz de quê para quê. Se trocar pelos números de 03/12, a frase fica autoexplicativa.
- **Nome do professor:** o enunciado grafa "Jymmy Barreto"; o artigo escreve "professor Jimmy".

## 5. Declaração de uso de IA

O enunciado permite IA **só para revisão do texto**, com declaração. O artigo declara Grok no Cursor. Se outras ferramentas revisaram o texto (por exemplo, esta revisão feita com Claude, no Claude Code), elas também entram na lista. A declaração trata do texto; não precisa listar o que foi usado no código.

## 6. Entrega

- Nome do arquivo pedido: **`Projeto_Embarcados_GrupoX.pdf`** (trocar X pelo número do grupo; o checkpoint usa "grupo15").
- O enunciado pede o PDF em `docs/` do repositório.
