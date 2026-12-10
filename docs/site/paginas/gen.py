import os
D=os.path.dirname(os.path.abspath(__file__))
# Endereço da aplicação (frontend). Troque aqui quando o deploy existir e rode gen.py de novo.
APP_URL="https://soproseguro.com.br"
RAW="https://raw.githubusercontent.com/henrique-gueiros/mq3-learning/main/schematics/"
CSS="""<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#000;color:#ededed;font-family:Geist,Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
body{padding:0 0 64px}
.w{max-width:1080px;margin:0 auto;padding:0 32px}
.eyebrow{font-family:'Geist Mono',monospace;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#8f8f8f;display:flex;align-items:center;gap:10px}
.eyebrow:before{content:"";width:8px;height:8px;border-radius:50%;background:#3291ff}
h1{font-size:clamp(40px,6vw,72px);line-height:1.02;letter-spacing:-.045em;font-weight:700;margin:20px 0 22px}
h2{font-size:clamp(28px,3.6vw,40px);letter-spacing:-.035em;line-height:1.1;font-weight:650;margin:14px 0 16px}
h3{font-size:18px;letter-spacing:-.01em;font-weight:600;margin-bottom:8px}
p{color:#a1a1a1;font-size:16px;line-height:1.65}
.lead{font-size:19px;color:#b5b5b5;max-width:680px}
.g{color:#3291ff}
.g2{color:#f5a623}
.g3{color:#ff4d94}
section{padding:72px 0;border-top:1px solid #1a1a1a}
section:first-child{border-top:0}
.hero{padding:88px 0 72px;position:relative;overflow:hidden}

.grid{display:grid;gap:16px}
.c2{grid-template-columns:repeat(2,1fr)}.c3{grid-template-columns:repeat(3,1fr)}.c4{grid-template-columns:repeat(4,1fr)}
@media(max-width:760px){.c2,.c3,.c4{grid-template-columns:1fr}.split{grid-template-columns:1fr!important}}
.card{background:#0a0a0a;border:1px solid #242424;border-radius:16px;padding:24px;box-shadow:0 1px 1px #00000040,0 8px 16px -4px #00000080}
.card p{font-size:15px}
.num{font-size:56px;font-weight:700;letter-spacing:-.05em;line-height:1}
.mono{font-family:'Geist Mono',monospace}
.pill{display:inline-flex;align-items:center;gap:8px;border-radius:100px;padding:6px 12px;font-size:13px;font-family:'Geist Mono',monospace;border:1px solid #242424;background:#111;color:#ededed}
.pill.r{background:#3c0d0e;color:#ff5c5c;border-color:#5a1517}.pill.v{background:#06302b;color:#45dec5;border-color:#0d4a42}.pill.a{background:#3a2604;color:#f5a623;border-color:#5a3c08}
.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:10px;font-weight:600;font-size:15px;text-decoration:none}
.btn.p{background:#ededed;color:#0a0a0a}.btn.s{border:1px solid #3d3d3d;color:#ededed}
.split{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center}
.photo{border-radius:20px;overflow:hidden;border:1px solid #242424;box-shadow:0 24px 48px -12px #000,0 0 0 1px #242424;background:#0a0a0a}
.photo img{display:block;width:100%;height:100%;object-fit:cover}
.note{border:1px solid #5a3c08;background:#1a1203;border-radius:14px;padding:18px 20px;display:flex;gap:14px;align-items:flex-start}
.note p{color:#d9b56a;font-size:14px}
.ico{width:20px;height:20px;stroke:#3291ff;fill:none;stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round;flex:none}
h3.t{display:flex;align-items:center;gap:10px}
.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:0;position:relative}
.flow .step{position:relative;padding:24px;border:1px solid #242424;background:#0a0a0a}
.flow .step:first-child{border-radius:16px 0 0 16px}.flow .step:last-child{border-radius:0 16px 16px 0}
.flow .step+.step{border-left:0}
.flow .k{font-family:'Geist Mono',monospace;font-size:12px;color:#8f8f8f}
@media(max-width:760px){.flow{grid-template-columns:1fr}.flow .step{border-radius:0!important;border-left:1px solid #242424!important}.flow .step+.step{border-top:0}}
.bar{height:8px;border-radius:8px;background:#1a1a1a;overflow:hidden;margin-top:10px}.bar i{display:block;height:100%;background:linear-gradient(90deg,#007cf0,#00dfd8)}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
@media(max-width:760px){table{font-size:12px}th,td{padding:10px 8px!important}.w{padding:0 20px}h1{font-size:40px!important}}
table{width:100%;border-collapse:separate;border-spacing:0;border:1px solid #242424;border-radius:16px;overflow:hidden;font-size:14px}
th,td{text-align:left;padding:14px 16px;border-bottom:1px solid #1a1a1a;color:#a1a1a1;vertical-align:top}
th{color:#ededed;font-weight:600;background:#0a0a0a}
tr:last-child td{border-bottom:0}
td.us,th.us{background:#071a2b;color:#cfe6ff}
.tl{position:relative;padding-left:28px}.tl:before{content:"";position:absolute;left:7px;top:6px;bottom:6px;width:2px;background:linear-gradient(#007cf0,#00dfd8)}
.tl .it{position:relative;margin-bottom:20px}.tl .it:before{content:"";position:absolute;left:-26px;top:5px;width:12px;height:12px;border-radius:50%;background:#000;border:2px solid #00dfd8}
.quote{font-size:24px;line-height:1.4;letter-spacing:-.02em;color:#ededed;border-left:3px solid #ff0080;padding-left:22px}
.av{width:56px;height:56px;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:20px;color:#000}
.foot{margin-top:56px;padding-top:24px;border-top:1px solid #1a1a1a;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}
.foot p{font-size:13px;color:#8f8f8f}
</style>"""
def ico(path): return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{path}</svg>'
I={'wind':'<path d="M3 8h11a3 3 0 1 0-3-3M3 12h15a3 3 0 1 1-3 3M3 16h7"/>',
 'cpu':'<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
 'radio':'<circle cx="12" cy="12" r="2"/><path d="M7.8 16.2a6 6 0 0 1 0-8.4M16.2 7.8a6 6 0 0 1 0 8.4M4.9 19.1a10 10 0 0 1 0-14.2M19.1 4.9a10 10 0 0 1 0 14.2"/>',
 'brain':'<path d="M9 3a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 6 1V5a2 2 0 0 0-3-2zM15 3a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-6 1"/>',
 'screen':'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
 'drop':'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
 'shield':'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 'eye':'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
 'coin':'<circle cx="12" cy="12" r="9"/><path d="M12 7v10M9.5 9.5h4a1.5 1.5 0 0 1 0 3h-3a1.5 1.5 0 0 0 0 3h4"/>',
 'bell':'<path d="M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 0 0 4 0"/>',
 'users':'<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-3.5 3-6 7-6s7 2.5 7 6M16 4.5a3.5 3.5 0 0 1 0 7M18 14c2.5.6 4 2.8 4 6"/>'}
FOOT='<div class="foot"><p>Sopro Seguro · CESAR School · 2026.2 · Grupo 15 em Projetos de Sistemas Embarcados · Grupo 1 em Projetos 6</p><p>Protótipo acadêmico · não mede mg/L · não é etilômetro</p></div>'
def page(body): return '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+CSS+'</head><body><div class="w">'+body+FOOT+'</div></body></html>'
P={}
APP_BTN=(f'<div style="display:flex;gap:12px;margin-top:28px;flex-wrap:wrap;align-items:center"><a class="btn p" href="{APP_URL}" target="_blank" rel="noopener">Abrir a aplicação →</a><a class="btn s" href="https://github.com/henrique-gueiros/mq3-learning/blob/main/docs/relatorio/entrega-machine-learning.pdf" target="_blank" rel="noopener">Relatório de Machine Learning (PDF)</a><a class="btn s" href="https://github.com/henrique-gueiros/mq3-learning/blob/main/docs/Projeto_Embarcados_Grupo15.pdf" target="_blank" rel="noopener">Relatório de Sistemas Embarcados (PDF)</a><a class="btn s" href="https://github.com/henrique-gueiros/mq3-learning/blob/main/docs/apresentacao/sopro-seguro-apresentacao.pdf" target="_blank" rel="noopener">Apresentação (PDF)</a></div>' if APP_URL else '<div style="display:flex;gap:12px;margin-top:28px;flex-wrap:wrap;align-items:center"><span class="btn p" aria-disabled="true" style="opacity:.55;cursor:not-allowed">Abrir a aplicação</span><span class="pill a">em breve: aguardando o deploy</span><a class="btn s" href="https://github.com/henrique-gueiros/mq3-learning" target="_blank" rel="noopener">Ver o código no GitHub</a></div>')
P['inicio']=f'''
<section class="hero"><div class="split"><div><h1>Álcool no ar<br>não é álcool<br><span class="g">no hálito.</span></h1>
<p class="lead">O Sopro Seguro é um detector para carros que lê o sopro com três sensores e um modelo de machine learning para separar quem bebeu de perfume, álcool em gel ou enxaguante.</p>
{APP_BTN}
<div class="note" style="margin-top:20px;max-width:760px"><span class="pill a">atenção</span><p><b style="color:#ededed">A aplicação pode estar fora do ar.</b> O deploy roda no AWS Academy, que desliga o servidor a cada 4 horas; a equipe precisa religá-lo. Se o botão acima não abrir a aplicação, chame qualquer integrante do grupo no Slack que a gente religa.</p></div>
<div style="display:flex;gap:10px;margin-top:28px;flex-wrap:wrap"><span class="pill r">● sob_efeito</span><span class="pill v">● sem_efeito</span><span class="pill">MQ-3 · MQ-135 · DHT11</span></div>
</div><div class="photo" style="aspect-ratio:816/752"><img src="{RAW}prototipo-caixa.jpg" alt="Protótipo do Sopro Seguro na caixa de MDF, com MQ-3, DHT11 e MQ-135 à mostra"></div></div></section>
<section><div class="eyebrow">Em uma frase</div><h2>Um sensor sozinho acusa qualquer vapor.<br><span style="color:#8f8f8f">O Sopro Seguro olha gás e umidade juntos.</span></h2>
<div class="grid c3" style="margin-top:32px">
<div class="card"><h3 class=\"t\">{ico(I['wind'])}3 sensores, uma decisão</h3><p>Álcool (MQ-3), outros gases (MQ-135) e umidade (DHT11) avaliados juntos, pela forma da curva do sopro.</p></div>
<div class="card"><h3 class=\"t\">{ico(I['radio'])}Ao vivo</h3><p>A ESP32 publica por Wi-Fi e MQTT; a tela mostra PPM, MQ-135 e umidade e dá o alerta.</p></div>
<div class="card"><h3 class=\"t\">{ico(I['users'])}Dados da própria equipe</h3><p>Treinado só com coletas do grupo: ar limpo, bebida, perfume, álcool 70% e enxaguante.</p></div>
</div></section>
<section><div class="grid c4">
<div class="card"><div class="num g">90,5%</div><p style="margin-top:10px">acurácia balanceada, no teste com sessões que o treino nunca viu</p></div>
<div class="card"><div class="num g">81,4%</div><p style="margin-top:10px">das tentativas de quem bebeu reconhecidas (recall de sob_efeito)</p></div>
<div class="card"><div class="num">99,6%</div><p style="margin-top:10px">de acerto em quem não bebeu (sem_efeito)</p></div>
<div class="card"><div class="num">~1/s</div><p style="margin-top:10px">leituras por segundo enviadas pela placa</p></div>
</div>
<div class="note" style="margin-top:24px"><span class="pill a">aviso</span><p>Protótipo acadêmico. <b>sob_efeito</b> significa "bebeu nas condições do experimento". O sistema não mede mg/L, não substitui o etilômetro oficial e não bloqueia o carro.</p></div></section>'''
P['problema']=f'''
<section class="hero"><h1>Beber e dirigir.<br><span class="g2">E o sensor que acusa perfume.</span></h1>
<p class="lead">Dirigir depois de beber é um dos riscos mais graves no trânsito. Mas um detector que reage a qualquer álcool no ar acusaria quem só passou álcool em gel nas mãos.</p></section>
<section><div class="eyebrow">O que a pesquisa da equipe mostrou</div><h2>O risco é comum, e quem está no carro sente.</h2>
<div class="grid c3" style="margin-top:32px">
<div class="card"><div class="num g2">82%</div><p style="margin-top:10px">já estiveram no carro com um motorista que tinha bebido</p></div>
<div class="card"><div class="num g2">73%</div><p style="margin-top:10px">apontam o excesso de confiança do motorista como causa principal</p></div>
<div class="card"><div class="num g2">4,8<span style="font-size:24px;color:#8f8f8f">/5</span></div><p style="margin-top:10px">nota média para a gravidade do problema</p></div>
<div class="card"><div class="num">45%</div><p style="margin-top:10px">presenciam a situação com frequência ou muita frequência</p></div>
<div class="card"><div class="num">82%</div><p style="margin-top:10px">acham que até pouco álcool já prejudica a direção</p></div>
<div class="card"><div class="num">55%</div><p style="margin-top:10px">aceitariam um sistema no carro "dependendo de quais dados forem coletados"</p></div>
</div><p style="margin-top:16px;font-size:13px;color:#8f8f8f">Fonte: pesquisa da equipe com usuários (22 respostas, 68% entre 18 e 22 anos), base da protopersona.</p></section>
<section><div class="split"><div><div class="eyebrow">Por que um sensor não basta</div><h2>Álcool em gel dispara o MQ-3. <span style="color:#8f8f8f">A umidade não se mexe.</span></h2>
<p>Nos primeiros testes (20/10), um copo com papel embebido em álcool em gel perto do MQ-3 fez as partes por milhão subirem de forma acentuada, enquanto umidade e temperatura ficaram praticamente paradas. O sopro, ao contrário, faz a umidade subir de repente.</p></div>
<div class="card" style="padding:28px"><h3>Leitura de cada situação</h3>
<div style="display:grid;gap:14px;margin-top:16px">
<div><div style="display:flex;justify-content:space-between"><span class="mono" style="font-size:13px">Álcool em gel perto do sensor</span><span class="pill v">sem_efeito</span></div><p style="font-size:14px">álcool ↑ · umidade —</p></div>
<div><div style="display:flex;justify-content:space-between"><span class="mono" style="font-size:13px">Perfume borrifado</span><span class="pill v">sem_efeito</span></div><p style="font-size:14px">gases ↑ · umidade —</p></div>
<div><div style="display:flex;justify-content:space-between"><span class="mono" style="font-size:13px">Sopro de quem bebeu</span><span class="pill r">sob_efeito</span></div><p style="font-size:14px">álcool ↑ · gases ↑ · umidade ↑</p></div>
</div></div></div></section>
<section><div class="card" style="padding:40px;background:linear-gradient(135deg,#0a0a0a,#0b1622);border-color:#123"><div class="eyebrow">O problema que escolhemos</div><h2 style="margin-bottom:0">Decidir se a variação é compatível com o <span class="g">hálito de quem bebeu</span>, e não apenas detectar álcool no ar.</h2></div></section>'''
step=lambda n,ic,t,d: f'<div class="step"><h3 class=\"t\">{ico(I[ic])}{t}</h3><p style="font-size:14px">{d}</p></div>'
P['solucao']=f'''
<section class="hero"><h1>Da placa ao alerta<br><span class="g">em segundos.</span></h1>
<p class="lead">Três sensores leem o sopro, o MQTT leva as leituras, um modelo de machine learning decide e a tela avisa.</p></section>
<section><h2 class="eyebrow" style="margin:0 0 20px">Como funciona</h2><div class="flow">
{step(1,'cpu','Placa','ESP32 com FreeRTOS lê MQ-3, MQ-135 e DHT11 cerca de uma vez por segundo.')}
{step(2,'radio','MQTT','Publica por Wi-Fi no Mosquitto; um ingestor grava as rodadas no PostgreSQL.')}
{step(3,'brain','Modelo','Extrai pico, subida, tempo e recuperação de cada sensor; um Random Forest decide.')}
{step(4,'bell','Tela e alerta','A tela React mostra PPM, MQ-135 e umidade ao vivo e o resultado com alerta.')}
</div><p style="margin-top:16px;font-size:14px">Por trás: Apache Airflow prepara o dataset, o MLflow registra cada treino e tudo sobe com um único Docker Compose.</p></section>
<section><div class="split"><div><div class="eyebrow">Como resolve</div><h2>Não é um limiar de PPM. <span style="color:#8f8f8f">É o formato do sopro.</span></h2>
<p>O hálito de quem bebeu traz álcool, outros gases e vapor d'água ao mesmo tempo. Perfume e álcool em gel trazem álcool sem a subida súbita de umidade. O modelo olha a curva dos três sensores juntos, e perfume, álcool 70% e enxaguante foram coletados de propósito para ele aprender a separá-los.</p></div>
<div class="grid" style="gap:12px">
<div class="card" style="display:flex;gap:16px;align-items:center">{ico(I['wind'])}<div><h3>MQ-3</h3><p style="font-size:14px">álcool no ar, em PPM</p></div></div>
<div class="card" style="display:flex;gap:16px;align-items:center">{ico(I['eye'])}<div><h3>MQ-135</h3><p style="font-size:14px">composição mais ampla de gases</p></div></div>
<div class="card" style="display:flex;gap:16px;align-items:center">{ico(I['drop'])}<div><h3>DHT11</h3><p style="font-size:14px">umidade: o sinal mais estável de hálito</p></div></div>
</div></div></section>
<section><div class="eyebrow">Diferenciais</div><h2>Frente a outras soluções</h2>
<div class="tw" style="margin-top:28px"><table><tr><th></th><th>Bafômetro comum</th><th>Interlock de ignição</th><th class="us">Sopro Seguro</th></tr>
<tr><td>Sensores</td><td>Um sensor de álcool</td><td>Etilômetro ligado à partida</td><td class="us">MQ-3 + MQ-135 + umidade</td></tr>
<tr><td>Perfume ou álcool em gel</td><td>Pode acusar</td><td>Pode acusar</td><td class="us">Coletados no treino como sem_efeito</td></tr>
<tr><td>Como decide</td><td>Limiar de concentração</td><td>Limiar e bloqueio</td><td class="us">Modelo de ML sobre a curva do sopro</td></tr>
<tr><td>Dados ao vivo</td><td>Não</td><td>Registro no aparelho</td><td class="us">Tela ao vivo via MQTT</td></tr>
<tr><td>Custo</td><td>Variável</td><td>Alto, instalação dedicada</td><td class="us">Componentes de baixo custo</td></tr></table></div>
<p style="margin-top:12px;font-size:13px;color:#8f8f8f">Comparação pelo princípio de cada solução. O Sopro Seguro é protótipo: não mede mg/L e não bloqueia o carro.</p></section>
<section><div class="eyebrow">Benefícios</div><div class="grid c4" style="margin-top:20px">
<div class="card"><h3 class=\"t\">{ico(I['shield'])}Menos alarme falso</h3><p>Vapor de perfume, gel ou enxaguante não basta para acusar.</p></div>
<div class="card"><h3 class=\"t\">{ico(I['bell'])}Retorno imediato</h3><p>Motorista e passageiros veem o resultado na hora.</p></div>
<div class="card"><h3 class=\"t\">{ico(I['eye'])}Transparência</h3><p>A tela mostra exatamente o que é medido, como a persona pede.</p></div>
<div class="card"><h3 class=\"t\">{ico(I['coin'])}Baixo custo</h3><p>ESP32 e sensores MQ, arquitetura aberta.</p></div>
</div></section>
<section><h2 class="eyebrow">Visão: dentro do carro</h2><h2>Antes da partida, um sopro.</h2>
<p style="max-width:760px">A ideia é deixar o dispositivo instalado no carro. O motorista sopra antes de sair; se o modelo classificar o sopro como sob_efeito, a tela mostra o resultado e dá o alerta. No futuro, esse resultado poderia impedir a partida do carro.</p>
<div class="grid c2" style="margin-top:24px">
<div class="card"><span class="pill v">hoje</span><h3 class="t" style="margin-top:14px">{ico(I['bell'])}Protótipo com alerta</h3><p>Placa, modelo e tela funcionando em bancada. Depois de uma detecção, a tela mostra PPM, MQ-135, umidade e o alerta. Nada é bloqueado.</p></div>
<div class="card"><span class="pill a">passo futuro</span><h3 class="t" style="margin-top:14px">{ico(I['shield'])}Desligar o carro</h3><p>Ligar o resultado ao sistema de partida do veículo. Não está implementado e exigiria testes com mais pessoas, validação ética e integração com o carro.</p></div>
</div>
<div class="card" style="margin-top:12px"><h3 class="t">{ico(I['wind'])}Alarme falso? Sopre de novo.</h3><p>Como num bafômetro, se o alerta aparecer o motorista espera alguns minutos e sopra outra vez. Um alarme falso isolado não decide nada: quem não bebeu volta a dirigir normalmente. No passo futuro, o carro só deixaria de ligar se o alerta se repetisse.</p></div>
<p style="margin-top:16px;font-size:14px">sob_efeito quer dizer "bebeu nas condições do experimento". O sistema não mede mg/L e não substitui o etilômetro oficial.</p></section>
<section><h2 class="eyebrow">Para quem</h2><h2>Quem quer evitar que alguém dirija depois de beber.</h2>
<div class="grid c2" style="margin-top:24px">
<div class="card"><h3 class="t">{ico(I['users'])}Pais de recém-habilitados</h3><p>Um apoio para quem acabou de tirar a carteira: antes de sair com o carro da família, o sopro passa pelo dispositivo.</p></div>
<div class="card"><h3 class="t">{ico(I['coin'])}Frotas de locadoras</h3><p>Para que quem aluga não saia com o carro depois de beber, evitando acidentes e prejuízo para a empresa.</p></div>
</div></section>
<section><div class="split" style="align-items:start"><div><h2 class="eyebrow">Resultados do modelo</h2><h2>Prefere alertar a deixar passar.</h2>
<p>Random Forest com MQ-3, MQ-135 e DHT11, em produção desde 03/12/2026. Teste final com 3.261 tentativas de sessões que o treino nunca viu (ml/reports/final.json).</p>
<p>Só com a placa atual, depois do ajuste de voltagem, a tela deu alerta em <b style="color:#ededed">4 de 4 sessões de bebida</b> e nenhum alerta falso em 4,3 horas de ar parado, perfume e sopros sem álcool. Sopros sem álcool de uma pessoa que o modelo nunca viu: <b style="color:#ededed">3 de 3</b> classificados corretamente.</p>
<div class="card" style="margin-top:20px"><h3 class="t">{ico(I['cpu'])}Muito desempenho para sensores simples</h3><p>Esses resultados vêm de sensores MQ de baixo custo, bem mais simples que o sensor de um bafômetro profissional. Para esse hardware, num projeto acadêmico, o desempenho é muito bom. E, como no bafômetro profissional, uma nova tentativa cobre um alarme falso, como orientou o prof. Diego Bezerra.</p></div>
<p style="margin-top:16px;font-size:14px">Os números valem para as condições do experimento, com dados de poucas pessoas.</p></div>
<div class="card" style="padding:28px">
<div style="display:flex;justify-content:space-between"><span>Recall sob_efeito</span><b class="mono">81,4%</b></div><div class="bar"><i style="width:81.4%"></i></div>
<div style="display:flex;justify-content:space-between;margin-top:18px"><span>Acerto sem_efeito</span><b class="mono">99,6%</b></div><div class="bar"><i style="width:99.6%"></i></div>
<div style="display:flex;justify-content:space-between;margin-top:18px"><span>Acurácia balanceada</span><b class="mono">90,5%</b></div><div class="bar"><i style="width:90.5%"></i></div>
<div style="display:flex;justify-content:space-between;margin-top:18px"><span>Precisão sob_efeito</span><b class="mono">88,1%</b></div><div class="bar"><i style="width:88.1%"></i></div>
<p style="font-size:12px;margin-top:16px;color:#8f8f8f">Fonte: ml/reports/final.json (teste final do modelo em produção, 03/12/2026)</p></div></div></section>
<section><h2 class="eyebrow">Por que priorizamos o recall</h2><h2>Deixar passar é o erro mais grave.</h2>
<div class="grid c2" style="margin-top:24px">
<div class="card"><h3 class="t">{ico(I['shield'])}Recall primeiro</h3><p>Não reconhecer alguém que bebeu é o pior erro possível. Por isso o recall de sob_efeito é a métrica principal do modelo.</p></div>
<div class="card"><h3 class="t">{ico(I['radio'])}Alarme falso tem conserto</h3><p>Como num bafômetro, a pessoa espera alguns minutos e sopra de novo. Quem não bebeu volta a dirigir normalmente; um alarme falso sozinho nunca decide.</p></div>
<div class="card"><h3 class="t">{ico(I['eye'])}Dois alarmes falsos seguidos são improváveis</h3><p>O modelo acerta 99,6% de quem não bebeu, então errar duas vezes seguidas é muito improvável, desde que haja alguns minutos entre os sopros. Quem bebeu tende a dar positivo nos dois.</p></div>
<div class="card"><h3 class="t">{ico(I['users'])}Filtro de erros isolados</h3><p>A tela só alerta com 3 janelas seguidas (cerca de 9 s) classificadas como sob_efeito.</p></div>
</div></section>'''
jor=[('Antes de sair','Planeja a noite sem definir a volta; o aplicativo de transporte é o plano B.'),('Durante o consumo','Bebe em contexto social, com forte influência do grupo.'),('Decisão de dirigir ou embarcar','O motorista decide pela própria percepção (hipótese); a passageira depende de terceiros que nem sempre intervêm.'),('Trajeto','Não há retorno objetivo sobre o estado do motorista.'),('Consequência','Danos a terceiros, acidentes e mortes.'),('Falta de intervenção no momento certo','Em aberto (hipótese). Se existir, a aceitação depende de transparência nos dados.')]
tl=''.join(f'<div class="it"><h3>{t}</h3><p style="font-size:15px">{d}</p>'+('<span class="pill" style="margin-top:10px;border-color:#00dfd8;color:#00dfd8">← onde o Sopro Seguro entra</span>' if i==5 else '')+'</div>' for i,(t,d) in enumerate(jor))
P['persona']=f'''
<section class="hero"><div style="display:flex;gap:20px;align-items:center;margin-top:20px"><div class="av" style="width:88px;height:88px;font-size:34px;background:linear-gradient(135deg,#7928ca,#ff0080);color:#fff">B</div><div><h1 style="margin:0">Bianca, <span class="g3">20 anos</span></h1><p>Tem CNH, usa o carro no dia a dia e aplicativos quando não dirige.</p></div></div></section>
<section><div class="split" style="align-items:start"><div><p style="font-size:18px;color:#c9c9c9">Raramente dirigiu depois de beber. O que a marca é ter sido <b style="color:#ededed">passageira de quem bebeu</b>, algo que vê com frequência no seu círculo. Acredita que pouco álcool já compromete a direção e que a causa principal é o excesso de confiança do motorista. Não confia em medidas isoladas: a solução combina fiscalização, tecnologia, transporte alternativo e educação.</p>
<p class="quote" style="margin-top:32px">"O fator social é muito forte: em certos círculos onde isso não é normalizado, ninguém faz; em outros, todo mundo faz."</p></div>
<div class="grid" style="gap:12px"><h2 class="eyebrow" style="margin:0">Dores</h2>
<div class="card"><h3>Sem controle</h3><p>Convive com o risco sem poder decidir por quem dirige.</p></div>
<div class="card"><h3>Ceticismo</h3><p>Não confia que uma única medida resolva.</p></div>
<div class="card" style="border-color:#5a1a3a"><h3>Privacidade</h3><p>Aceitaria um sistema no carro <b style="color:#ededed">se souber quais dados são coletados e por quê</b>.</p></div></div></div></section>
<section><div class="eyebrow">Jornada</div><h2>Uma noite, seis momentos.</h2><div class="tl" style="margin-top:28px;max-width:720px">{tl}</div>
<p style="font-size:13px;color:#8f8f8f;margin-top:12px">Bianca representa quem observa ou é afetado pelo problema, não o motorista infrator frequente. Base: pesquisa da equipe com usuários.</p></section>'''
T=[('Luis Felipe Perylo Benicio','Representante · decisões do projeto, dashboard/frontend e coleta','LFPerylo','#007cf0,#00dfd8'),('Henrique Wanderley Gueiros','Dashboard e coleta de dados','henrique-gueiros','#ff4d94,#ff0080'),('Felipe Barros de Carvalho','Coleta de dados','fbclipe','#ff4d4d,#f9cb28'),('Artur Barros Dowsley','Coleta de dados e circuito','Artur-Dowsley','#00dfd8,#45dec5'),('Samuel Lucas de Abreu Gouveia','Circuito, documentação e coleta','sam-abreu','#f5a623,#ff4d4d')]
cards=''.join(f'<div class="card"><div class="av" style="background:linear-gradient(135deg,{c})">{n.split()[0][0]}{n.split()[-1][0]}</div><h3 style="margin-top:18px">{n}</h3><p>{r}</p><a class="mono" style="font-size:13px;color:#3291ff;text-decoration:none;display:inline-block;margin-top:12px" href="https://github.com/{g}" target="_blank">@{g}</a></div>' for n,r,g,c in T)
P['equipe']=f'''
<section class="hero"><h1>Quem fez o<br><span class="g">Sopro Seguro.</span></h1>
<p class="lead">Cinco estudantes do 6º período da CESAR School, entre o circuito, os dados, o modelo e a tela. Somos o <b style="color:#ededed">Grupo 15</b> em Projetos de Sistemas Embarcados e o <b style="color:#ededed">Grupo 1</b> em Projetos 6.</p></section>
<section><h2 class="eyebrow" style="margin:0 0 20px">Integrantes</h2><div class="grid c3">{cards}
<div class="card" style="background:linear-gradient(135deg,#0a0a0a,#0b1622)"><div class="eyebrow">Disciplinas</div><h3 style="margin-top:14px">Projetos de Sistemas Embarcados · Grupo 15</h3><p>Prof. Bella Nunes e Jymmy Barreto</p><h3 style="margin-top:14px">Machine Learning</h3><p>Prof. Diego Bezerra</p><h3 style="margin-top:14px">Projetos 6 · Grupo 1</h3><p>Prof. Erick Simões, orientador</p>
<a class="btn p" style="margin-top:20px" href="https://github.com/henrique-gueiros/mq3-learning" target="_blank">Código no GitHub →</a></div></div></section>'''
TL=[('15/10','Montagem inicial do circuito'),('20/10','Primeiros testes: álcool em gel x sopro'),('22/10','Janela padrão de 60 s, uma leitura por segundo'),('27/10','Entra o MQ-135'),('03/11','Início da coleta rotulada'),('10/11','Contato corrigido: 3,8 V → 4,8 V'),('17–24/11','Pipeline no Airflow e tela React')]
tl2=''.join(f'<div class="it"><span class="mono" style="color:#00dfd8;font-size:13px">{d}</span><p style="color:#ededed;font-size:16px">{t}</p></div>' for d,t in TL)
P['prototipo']=f'''
<section class="hero"><h1>Uma protoboard,<br><span class="g">três sensores.</span></h1>
<p class="lead">ESP32, um MQ-3, um MQ-135 e um DHT11. A alimentação do sensor foi corrigida de cerca de 3,8 V para cerca de 4,8 V em 10/11.</p></section>
<section><div class="grid c3" style="align-items:start">
<figure><div class="photo" style="aspect-ratio:816/752"><img src="{RAW}prototipo-caixa.jpg" alt="Protótipo na caixa de MDF"></div><figcaption class="mono" style="font-size:12px;color:#8f8f8f;margin-top:10px">Protótipo na caixa (dezembro de 2026)</figcaption></figure>
<figure><div class="photo" style="aspect-ratio:3/4"><img src="{RAW}montagem-fisica.jpg" alt="Montagem física do protótipo"></div><figcaption class="mono" style="font-size:12px;color:#8f8f8f;margin-top:10px">Montagem por dentro: protoboard</figcaption></figure>
<figure><div class="photo" style="aspect-ratio:3/4;background:#f4f4f4"><img src="{RAW}esquematico-circuito.png" style="object-fit:contain;padding:16px" alt="Esquemático do circuito"></div><figcaption class="mono" style="font-size:12px;color:#8f8f8f;margin-top:10px">Esquemático: MQ-3 no GPIO 34, MQ-135 no GPIO 35, DHT11 no GPIO 4</figcaption></figure>
</div></section>
<section><div class="split" style="align-items:start"><div><div class="eyebrow">Linha do tempo</div><h2>Dois meses de testes.</h2><p>Cada mudança veio de um ensaio: o MQ-135 entrou quando a umidade sozinha pareceu frágil, e a escala de álcool foi refeita depois da correção elétrica.</p></div>
<div class="tl">{tl2}</div></div></section>
<section><h2 class="eyebrow">Dados coletados por nós</h2><h2>Cada sopro do dataset foi gravado pela equipe.</h2>
<p style="max-width:760px">Nos reunimos mais de 5 vezes fora da faculdade para coletar os dados, montar o dataset e treinar o modelo. Todas as sessões foram gravadas pela própria placa; não há dado sintético no treino nem no teste.</p>
<div class="grid c3" style="margin-top:24px">
<div class="card"><div class="num g">22</div><p style="margin-top:10px">arquivos de sessão gravados pela placa em 05/11, 12/11, 13–14/11 e 27/11</p></div>
<div class="card"><div class="num">9.457</div><p style="margin-top:10px">janelas de treino</p></div>
<div class="card"><div class="num">3.261</div><p style="margin-top:10px">janelas de teste, separadas do treino</p></div>
</div>
<div class="card" style="margin-top:12px"><h3 class="t">{ico(I['wind'])}O que foi coletado</h3><p>Ar limpo, perfume, álcool em gel e álcool no ar, conversa perto do sensor, bebida e sopros sem álcool de 3 pessoas.</p></div></section>'''
for k,v in P.items(): open(os.path.join(D,k+'.html'),'w').write(page(v))
