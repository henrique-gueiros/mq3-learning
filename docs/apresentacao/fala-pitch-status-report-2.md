# Fala do pitch: Status Report 2 (Sopro Seguro)

Roteiro de fala por slide, no estilo pitch. Total previsto: cerca de 8 minutos, sem o vídeo. Os números vêm de `ml/reports/modelo_producao.md` (02/12/2026) e da pesquisa da equipe. A mesma fala está nas notas do apresentador de cada slide.

## 1. Capa
Boa noite. Imaginem sair de uma festa e não saber se quem vai dirigir bebeu. Nós somos o Sopro Seguro, Grupo 1 de Projetos 6 e Grupo 15 de Projetos de Sistemas Embarcados. Construímos um detector de álcool para carros com uma ESP32, três sensores e machine learning. E a nossa ideia cabe numa frase: álcool no ar não é álcool no hálito.

## 2. O problema
Começamos ouvindo pessoas. Na nossa pesquisa, 82% já andaram com um motorista que tinha bebido. 73% apontam o excesso de confiança como a principal causa: a pessoa acha que está bem. E aqui está a oportunidade: 55% aceitariam um sistema no carro, desde que saibam quais dados ele usa. Só que existe um problema técnico. Um sensor de álcool sozinho dispara com perfume, com álcool em gel, com um borrifo de álcool 70%. Ele vê álcool no ar, não no hálito. Foi esse o problema que escolhemos resolver.

## 3. Persona
Essa é a Bianca, 20 anos, tem CNH e muitas vezes é passageira de quem bebeu. Ela resume bem a realidade: "em certos círculos ninguém faz; em outros, todo mundo faz". A Bianca não controla quem dirige e não confia num número solto de um aparelho. Mas ela aceitaria um sistema no carro, se souber exatamente o que ele mede. Ela representa 68% da nossa pesquisa, que tem entre 18 e 22 anos.

## 4. A solução
Como resolvemos? Em vez de confiar num sensor só, usamos três: o MQ-3, que sente álcool, o MQ-135, que sente outros gases, e um sensor de umidade. A ESP32 lê os três a cada segundo, com FreeRTOS, e manda pelo Wi-Fi via MQTT. Um modelo Random Forest olha a curva do sopro nos três sensores e decide. A tela mostra ao vivo e avisa. O segredo é simples: o hálito de quem bebeu traz álcool e vapor d'água juntos. Perfume e gel trazem só o álcool. Por isso não usamos um limiar de PPM. Por trás, tudo roda com Airflow, MLflow, PostgreSQL, Mosquitto e React, e sobe com um único Docker Compose.

## 5. A tela
Essa é a nossa aplicação. Quando alguém sopra, o card de resultado mostra a decisão do modelo e o alerta. Ao lado, os três sensores aparecem lado a lado: PPM do MQ-3, MQ-135 e umidade. A tela é transparente: mostra exatamente o que mede, que é justamente o que a Bianca pediu.

## 6. Demonstração
Vamos ver funcionando. Reparem em três momentos. Primeiro, com o ar parado, a tela fica estável. Segundo, no sopro, o MQ-3 e a umidade sobem juntos. Terceiro, o modelo decide e a tela alerta. [Rodar o vídeo.]

## 7. Nossos dados
Um ponto de que temos orgulho: cada dado foi coletado por nós. Nos reunimos mais de cinco vezes fora da faculdade para coletar, montar o dataset e treinar o modelo. São 22 sessões gravadas pela nossa própria placa e 12,7 mil janelas de leitura: 9.457 no treino e 3.261 no teste. Gravamos ar limpo, perfume, álcool em gel, álcool no ar, conversa, bebida e sopros sem álcool de três pessoas diferentes. Montamos a placa, marcamos cada sopro, limpamos os dados e treinamos. Nenhum dado sintético no treino nem no teste.

## 8. Resultados
Nossa prioridade foi não deixar passar quem bebeu. O modelo reconhece 87,8% das janelas de quem bebeu e acerta 99,6% em quem não bebeu, com acurácia balanceada de 93,7%. Na placa atual, as 4 sessões de bebida geraram alerta, e os 6 sopros sem álcool de pessoas novas foram classificados corretamente. E se der um alarme falso? Como orientou o professor Diego: até no bafômetro profissional a pessoa sopra de novo, e aqui também. Vale lembrar: usamos sensores MQ de baixo custo, muito mais simples que os de um bafômetro profissional. Para esse hardware, num projeto acadêmico, é um resultado forte.

## 9. Benefícios
O que o motorista e os passageiros ganham? Menos alarme falso, porque perfume e gel não viram "bebeu". Retorno na hora, antes de sair. Transparência, porque a tela mostra o que mede. E baixo custo, com ESP32 e sensores MQ.

## 10. Diferenciais
Comparando: o bafômetro comum usa um sensor e um limiar, e pode acusar com perfume. O interlock de ignição também usa limiar, com custo alto. O Sopro Seguro junta três sensores, decide com machine learning sobre a curva do sopro e mostra tudo ao vivo, com baixo custo. É uma comparação de princípio: somos um protótipo, não medimos mg/L.

## 11. Visão do produto
Para onde vamos? A ideia é um dispositivo dentro de cada carro. O motorista sopra antes de sair, o modelo decide, e a tela e o Telegram avisam na hora. Se der alerta, ele espera alguns minutos e sopra de novo, como no bafômetro. Hoje o protótipo já detecta e alerta, de ponta a ponta. O passo futuro é o carro não ligar, só se o alerta se repetir. Isso ainda não está implementado: depende de mais dados e de testes dentro do carro.

## 12. Para quem
Quem ganha com isso? Pais de novos motoristas, que querem que o filho recém-habilitado não saia depois de beber, com o alerta chegando no celular deles. Locadoras e frotas, que evitam que um cliente que bebeu leve o carro, e o prejuízo com acidentes, multas e seguro. E motoristas e passageiros como a Bianca, que querem saber antes de entrar no carro. São públicos que ainda vamos validar.

## 13. Antes e depois
Voltando à Bianca. Antes, ela não sabia se o motorista tinha bebido e só podia confiar. Desconfiava de um número solto e não sabia o que um sistema mediria. Com o Sopro Seguro, o carro confere o sopro, o alerta chega antes de sair, a decisão junta três sensores e a tela mostra o que mede. Álcool no ar não é álcool no hálito.

## 14. Equipe
Este é o nosso time: Luis Felipe, Henrique, Felipe, Artur e Samuel. Agradecemos a orientação do professor Erick Simões em Projetos 6, do professor Diego Bezerra em Machine Learning e dos professores Bella Nunes e Jymmy Barreto em Sistemas Embarcados.

## 15. Obrigado
Obrigado. O Sopro Seguro: álcool no ar não é álcool no hálito. Estamos abertos a perguntas.
