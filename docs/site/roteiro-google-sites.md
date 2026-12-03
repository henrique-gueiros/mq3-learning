# Roteiro de montagem do Google Sites — Sopro Seguro

Site público para os avaliadores de Sistemas Embarcados e Machine Learning.
Montagem manual em sites.google.com (o Google Sites não tem API de escrita).
Todo texto abaixo vem dos documentos de `docs/`, do `README.md`, do `ARCHITECTURE.md`
e de `ml/reports/final.json`. Antes de publicar, a equipe revisa.

## 1. Visual (design system do frontend)

Fonte: `applications/frontend/src/styles/tokens.css` (Vercel / Geist, tema escuro).

| Papel | Hex |
| --- | --- |
| Fundo da página | `#000000` |
| Fundo de cartão / seção alternada | `#0a0a0a` / `#111111` |
| Linha / borda | `#242424` |
| Título (tinta) | `#ededed` |
| Corpo de texto | `#a1a1a1` |
| Destaque / link (azul) | `#3291ff` |
| Alerta (vermelho) — `sob_efeito` | `#ff5c5c` |
| Âmbar (aviso) | `#f5a623` |
| Verde-água (ok) — `sem_efeito` | `#45dec5` |
| Gradiente da marca (só no banner) | `#007cf0` → `#00dfd8` |

Cores por caso (gráficos, `src/dominio/casos.ts`, tema escuro): ar limpo `#3987e5`,
bebida `#d95926`, perfume `#199e70`, álcool 70% borrifo `#c98500`, álcool nas mãos
`#d55181`, enxaguante `#0ca30c`.

Fontes: Geist e Geist Mono não estão na lista do Google Sites. Use **Inter**
(títulos 600, corpo 400) — é o fallback declarado no próprio `tokens.css` — e, se quiser
números em monoespaçada, **Roboto Mono**.

Como aplicar no Google Sites:
1. Temas → **Simples** (ou "Diplomático") → "Personalizar": cor principal `#3291ff`,
   estilo escuro (fundo preto). Se o tema não aceitar fundo `#000000`, use o estilo
   "Escuro" e cor de seção "Ênfase 2".
2. Fonte do tema: Inter / estilo de fonte "Simples".
3. Banner da Início: imagem `docs/site/banner.png` (gerar a partir do gradiente, ver
   seção 8) ou a foto `schematics/montagem-fisica.jpg` com sobreposição escura.
4. Cabeçalho: tipo "Banner grande" só na Início; "Somente título" nas demais.
5. Navegação: superior, páginas na ordem abaixo.

Nome do site: **Sopro Seguro** · Subtítulo/rodapé: "CESAR School · 6º período · Grupo 15 em Projetos de Sistemas
Embarcados · Grupo 1 em Projetos 6 · 2026.2 · Protótipo acadêmico, não é etilômetro."

## 2. Página "Início"

Bloco 1 — banner (título + frase):
- Título: **Sopro Seguro**
- Frase forte: **"Álcool no ar não é álcool no hálito: o Sopro Seguro olha gás e umidade
  juntos para saber a diferença."**
- Botões: "Ver a solução" → página Solução · "Repositório" →
  https://github.com/henrique-gueiros/mq3-learning

Bloco 2 — texto em duas colunas (texto | imagem `schematics/montagem-fisica.jpg`):
> **O problema.** Um sensor de álcool sozinho dispara com perfume, álcool em gel ou
> enxaguante. Um detector para carro precisa separar o motorista que bebeu do vapor que
> só está no ambiente.
>
> **A solução.** Uma ESP32 com três sensores (MQ-3 para álcool, MQ-135 para gases e
> DHT11 para umidade) lê o sopro uma vez por segundo, envia por MQTT e um modelo de
> machine learning classifica cada tentativa em `sob_efeito` ou `sem_efeito`. A tela
> mostra o resultado e dá um alerta.

Bloco 3 — três cartões (ícone + título + 1 linha):
- **3 sensores, uma decisão** — álcool, gases e umidade avaliados juntos.
- **Ao vivo** — da placa à tela por Wi-Fi e MQTT.
- **Dados da própria equipe** — o modelo foi treinado só com coletas do grupo.

Bloco 4 — aviso (caixa de texto com borda âmbar `#f5a623`):
> Protótipo acadêmico. `sob_efeito` significa "bebeu nas condições do experimento".
> O sistema não mede mg/L, não substitui etilômetro oficial e não bloqueia o carro.

Bloco extra (topo da Início) — **botão "Abrir a aplicação"**, pedido pelo orientador
(prof. Eric Simões). Leva o avaliador ao frontend publicado. Enquanto não há deploy, o botão
aparece desativado com o selo "em breve: aguardando o deploy", ao lado de "Ver o código no
GitHub". **Quando houver deploy:** preencha `APP_URL` no topo de `docs/site/paginas/gen.py`,
rode `python3 docs/site/paginas/gen.py` e cole o novo `inicio.html` no embed da página Início
(editar embed → Embed code → colar → Next → Save).

## 3. Página "Problema"

Título: **Beber e dirigir: o risco que o sensor sozinho não resolve**

Texto:
> Dirigir depois de beber é visto como um dos problemas mais graves de segurança no
> trânsito. Na pesquisa da equipe com o público jovem, 82% já estiveram no carro com um
> motorista que tinha bebido e 45% presenciam essa situação com frequência ou muita
> frequência. 82% acham que até uma pequena quantidade de álcool já prejudica a
> direção, e a gravidade do problema recebeu nota média 4,8 de 5. A causa mais citada
> (73%) é o excesso de confiança do motorista: "eu consigo dirigir mesmo tendo bebido".

Subtítulo: **Por que um sensor de álcool não basta**
> Nos primeiros testes (20/10), aproximar do MQ-3 um copo com papel embebido em álcool
> em gel fez as partes por milhão subirem de forma acentuada, enquanto a umidade e a
> temperatura ficaram praticamente paradas. Já o sopro fazia a umidade subir de repente.
> Perfume borrifado perto do sensor também mexe nos gases. Um detector que reage a
> qualquer álcool no ar acusaria quem só passou álcool nas mãos. O problema que a equipe
> escolheu é este: **decidir se a variação é compatível com o hálito de quem bebeu**, e
> não apenas detectar álcool no ar.

Caixa de números (3 cartões grandes, número em `#ededed`, legenda em `#a1a1a1`):
`82%` já andaram com motorista que bebeu · `73%` apontam excesso de confiança · `55%`
aceitariam um sistema no carro "dependendo de quais dados forem coletados".
Rodapé da caixa: "Fonte: pesquisa da equipe com usuários (base da protopersona)."

## 4. Página "Solução"

Título: **Como o Sopro Seguro funciona**

Bloco 1 — diagrama (imagem `docs/site/arquitetura.png`, ver seção 8). Legenda em 4
passos:
1. **Placa** — ESP32 lê MQ-3 (GPIO 34), MQ-135 (GPIO 35) e DHT11 (GPIO 4) cerca de uma
   vez por segundo, com FreeRTOS.
2. **MQTT** — a placa publica por Wi-Fi no broker Mosquitto; um ingestor grava as
   rodadas no PostgreSQL.
3. **Modelo** — ao fim do sopro, o servidor do modelo extrai as características da
   tentativa (pico, subida, tempo até o pico e recuperação de cada sensor) e um Random
   Forest decide entre `sob_efeito` e `sem_efeito`.
4. **Tela e alerta** — a tela React mostra ao vivo o PPM do MQ-3, o MQ-135 e a umidade,
   e exibe o resultado com alerta.

Por trás: Apache Airflow prepara o dataset das rodadas coletadas e o MLflow registra
cada treino; tudo sobe com um único Docker Compose.

Bloco 2 — **Como resolve o problema**
> O hálito de quem bebeu traz junto álcool, outros gases e vapor d'água. Perfume e álcool
> em gel trazem álcool sem a subida súbita de umidade. Por isso a decisão não é um
> limiar de PPM: o modelo olha o formato da curva dos três sensores juntos. Perfume,
> álcool 70% (borrifo e nas mãos) e enxaguante foram coletados de propósito para o
> modelo aprender a separá-los de quem bebeu.

Bloco 3 — **Diferenciais** (tabela de 3 colunas):

| | Bafômetro / etilômetro comum | Interlock de ignição | Sopro Seguro |
| --- | --- | --- | --- |
| O que usa | Um sensor de álcool | Etilômetro ligado à partida | MQ-3 + MQ-135 + umidade |
| Perfume / álcool em gel por perto | Pode acusar | Pode acusar | Coletados no treino como `sem_efeito` |
| Decisão | Limiar de concentração | Limiar e bloqueio | Modelo de ML sobre a curva do sopro |
| Dados ao vivo | Não | Registro no aparelho | Tela ao vivo via MQTT |
| Custo | Variável | Alto, instalação dedicada | Componentes de baixo custo (ESP32 e sensores MQ) |

Nota abaixo da tabela: "A comparação descreve o princípio de cada solução. O Sopro
Seguro é protótipo: não mede mg/L e não bloqueia o carro."

Bloco 4 — **Benefícios** (lista com ícones):
- Menos alarme falso por vapor no ambiente (perfume, álcool em gel, enxaguante).
- Retorno imediato e objetivo ao motorista e aos passageiros.
- Transparência: a tela mostra exatamente o que é medido (PPM, MQ-135 e umidade) —
  requisito apontado pela persona.
- Hardware barato e arquitetura aberta, pronta para evoluir.

Bloco 4b — **Visão: dentro do carro**:
> A ideia é deixar o dispositivo instalado no carro. O motorista sopra antes de sair; se
> o modelo classificar o sopro como `sob_efeito`, a tela mostra o resultado e dá o
> alerta. No futuro, esse resultado poderia impedir a partida do carro.
> - **Hoje:** protótipo com alerta, em bancada. Nada é bloqueado.
> - **Passo futuro (não implementado):** desligar o carro, ligando o resultado ao sistema
>   de partida. Exigiria testes com mais pessoas, validação ética e integração com o carro.
> - **Alarme falso? Sopre de novo.** Como num bafômetro, se o alerta aparecer o motorista
>   espera alguns minutos e sopra outra vez. Um alarme falso isolado não decide nada: quem
>   não bebeu volta a dirigir normalmente. No passo futuro, o carro só deixaria de ligar
>   se o alerta se repetisse.

Bloco 4c — **Para quem**:
> - **Pais de recém-habilitados:** apoio para quem acabou de tirar a carteira.
> - **Frotas de locadoras:** para que quem aluga não saia com o carro depois de beber,
>   evitando acidentes e prejuízo para a empresa.

Bloco 5 — **Resultados do modelo** (fonte: `ml/reports/modelo_producao.md`, 02/12/2026):
> Random Forest com MQ-3, MQ-135 e DHT11. Avaliação deixando um arquivo de fora por vez
> (cada arquivo testado sem ter sido visto no treino):
> - Recall de `sob_efeito`: **87,8%**
> - Acerto em `sem_efeito`: **99,6%**
> - Acurácia balanceada: **93,7%**
> - Precisão de `sob_efeito`: **82,4%**
>
> Só com a placa atual (depois do ajuste de voltagem): alerta em 4 de 4 sessões de
> bebida; 0 a 2 alertas falsos em 4,3 horas de ar parado e perfume. Sopros sem álcool
> de 3 pessoas que o modelo nunca viu: 6 de 6 corretos.

Cartão junto dos resultados — **Muito desempenho para sensores simples**:
> Esses resultados vêm de sensores MQ de baixo custo, bem mais simples que o sensor de um
> bafômetro profissional. Para esse hardware, num projeto acadêmico, o desempenho é muito
> bom. E, como no bafômetro profissional, uma nova tentativa cobre um alarme falso, como
> orientou o prof. Diego Bezerra.

Bloco 6 — **Por que priorizamos o recall**:
> 1. Deixar passar alguém que bebeu é o erro mais grave; por isso o recall de
>    `sob_efeito` é a métrica principal.
> 2. Um alarme falso tem conserto simples, como num bafômetro: a pessoa espera alguns
>    minutos e sopra de novo. Quem não bebeu volta a dirigir normalmente; um alarme falso
>    sozinho nunca decide.
> 3. Como o modelo acerta 99,6% de quem não bebeu, dois alarmes falsos seguidos são muito
>    improváveis, desde que haja alguns minutos entre os sopros. Quem bebeu tende a dar
>    positivo nos dois.
> 4. A tela só alerta com 3 janelas seguidas (cerca de 9 s) como `sob_efeito`, o que já
>    filtra erros isolados.

## 5. Página "Persona"

Título: **Bianca, 20 anos** (protopersona)

Coluna esquerda: avatar ilustrado (ícone de pessoa do Google Sites ou ilustração
neutra; sem foto de pessoa real).

Coluna direita:
> Jovem adulta, tem CNH e usa o carro no dia a dia; quando não dirige, recorre a
> aplicativos. Raramente dirigiu depois de beber — o que a marca é ter sido passageira
> de quem bebeu, algo que vê com frequência no seu círculo. Acredita que pouco álcool
> já compromete a direção e que a causa principal é o excesso de confiança do
> motorista. Acha a fiscalização mediana e não confia em medidas isoladas: a solução
> combina fiscalização, tecnologia, transporte alternativo e educação. Aceitaria um
> sistema no carro **se souber quais dados são coletados e por quê**.

Citação em destaque:
> "O fator social é muito forte: em certos círculos onde isso não é normalizado,
> ninguém faz; em outros, todo mundo faz."

**Dores** (3 cartões):
- Convive com o risco sem controle sobre a decisão de quem dirige.
- Não confia que uma única medida resolva.
- Receia monitoramento sem transparência sobre os dados.

**Jornada** (linha do tempo horizontal de 6 etapas; use "Recolhíveis" ou 6 cartões):
1. **Antes de sair** — planeja a noite sem definir a volta; app de transporte é o plano B.
2. **Durante o consumo** — bebe em contexto social, com forte influência do grupo.
3. **Decisão de dirigir ou embarcar** — o motorista decide pela própria percepção
   (hipótese); a passageira depende de terceiros que nem sempre intervêm.
4. **Trajeto** — não há retorno objetivo sobre o estado do motorista.
5. **Consequência** — danos a terceiros, acidentes e mortes.
6. **Falta de intervenção no momento certo** — em aberto (hipótese); se existir, a
   aceitação depende de transparência nos dados. → **Onde o Sopro Seguro entra.**

Nota metodológica (texto pequeno): "Bianca representa quem observa ou é afetado pelo
problema, não o motorista infrator frequente. Base: pesquisa da equipe (68% entre 18 e
22 anos)."

## 6. Página "Equipe"

Título: **Quem fez o Sopro Seguro** — Grupo 15 em Projetos de Sistemas Embarcados e
Grupo 1 em Projetos 6 (CESAR School)

Cartões (nome · papel · GitHub), fonte: `Checkpoint Embarcados Grupo15.pdf`:

| Nome | Responsabilidade | GitHub |
| --- | --- | --- |
| Luis Felipe Perylo Benicio (representante) | Decisões do projeto, dashboard/frontend e coleta de dados | LFPerylo |
| Henrique Wanderley Gueiros | Dashboard e coleta de dados | henrique-gueiros |
| Felipe Barros de Carvalho | Coleta de dados | fbclipe |
| Artur Barros Dowsley | Coleta de dados e circuito | Artur-Dowsley |
| Samuel Lucas de Abreu Gouveia | Circuito, documentação e coleta de dados | sam-abreu |

Disciplinas: Projetos de Sistemas Embarcados, Grupo 15 (prof. Bella Nunes e Jymmy
Barreto); Machine Learning (prof. Diego Bezerra); Projetos 6, Grupo 1 (prof. Eric
Simões, orientador).
Botão: "Código no GitHub" → https://github.com/henrique-gueiros/mq3-learning

(E-mails ficam de fora do site público, a menos que a equipe queira incluir.)

## 7. Página "Protótipo"

Título: **O protótipo**

Galeria / carrossel (Inserir → Imagens; ou Carrossel):
1. `schematics/montagem-fisica.jpg` — "Montagem: ESP32, um MQ-3, um MQ-135 e um DHT11 em
   uma protoboard, alimentação corrigida para cerca de 4,8 V em 10/11."
2. `schematics/esquematico-circuito.png` — "Esquemático do circuito."
3. Print da tela ao vivo (`docs/evidencias/tela-ao-vivo.png`) — "Tela ao vivo: PPM do
   MQ-3, MQ-135 e umidade."
4. Print da aba Modelo e da Análise (`docs/evidencias/tela-modelo.png`, `tela-analise.png`) — "Comparação entre casos e resultado do modelo."

Linha do tempo curta (do relatório de progressão):
15/10 montagem · 20/10 primeiros testes · 22/10 janela de 60 s · 27/10 entra o MQ-135 ·
03/11 início da coleta rotulada · 10/11 correção de tensão (3,8 V → 4,8 V) ·
17–24/11 pipeline no Airflow e tela React.

Opcional: vídeo curto de uma tentativa (subir no YouTube como "não listado" e inserir).

Bloco extra — **Dados coletados por nós**:
> Nos reunimos mais de 5 vezes fora da faculdade para coletar os dados, montar o dataset
> e treinar o modelo. Todas as sessões foram gravadas pela própria placa; não há dado
> sintético no treino nem no teste.
> - 22 arquivos de sessão (05/11, 12/11, 13–14/11 e 27/11)
> - 9.457 janelas de treino e 3.261 de teste
> - Casos: ar limpo, perfume, álcool em gel e no ar, conversa, bebida e sopros sem
>   álcool de 3 pessoas

## 8. Imagens a preparar

| Arquivo | Uso | Origem |
| --- | --- | --- |
| `schematics/montagem-fisica.jpg` | Início, Protótipo | repositório |
| `schematics/esquematico-circuito.png` | Protótipo | repositório |
| `docs/site/arquitetura.png` | Solução | exportar o diagrama `docs/site/arquitetura.svg` como PNG |
| prints da tela | Protótipo | capturar com o compose no ar |
| banner | Início | retângulo 1600×400 com gradiente `#007cf0`→`#00dfd8` sobre preto, ou a foto |

## 9. Checklist antes de publicar

- [ ] Equipe revisou todos os textos (regra do projeto: relatório é da equipe).
- [ ] Nenhuma frase afirma "embriaguez" medida ou mg/L.
- [ ] Números conferidos com `ml/reports/final.json` e com a protopersona.
- [ ] Publicar → "Qualquer pessoa pode ver"; copiar o link para a entrega.
