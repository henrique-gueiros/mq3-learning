# Guia de teste — Sopro Seguro

Este guia é para quem vai testar o sistema **sem a placa**. A ideia é simples: uma pessoa sobe tudo no computador dela e os outros abrem a tela pelo navegador. Quem só testa não precisa clonar o repositório nem ter os CSVs.

## 1. Quem sobe o sistema (uma máquina)

1. Instale o Docker Desktop.
2. Clone o repositório e crie o arquivo de ambiente:

   ```bash
   git clone <url-do-repositório> && cd mq3-learning
   cp .env.example .env
   ```

3. Suba tudo:

   ```bash
   docker compose up -d --build
   ```

4. Importe as sessões da coleta, para a aba Análise ter dados (é seguro repetir):

   ```bash
   sh deploy/importar-lote.sh
   ```

5. Confirme que o modelo carregou. O `ml/models/sob_efeito.joblib` já vem no repositório:

   ```bash
   curl -s localhost:8010/saude
   ```

6. Descubra o IP da máquina na rede local:
   - macOS: `ipconfig getifaddr en0`
   - Linux: `hostname -I`

   Mande para o grupo o endereço `http://<ip>:8080`.

> A demo pública já está em https://soproseguro.com.br. Este passo a passo é para subir uma cópia local: ali a tela e o broker não têm senha, então use só numa rede local de confiança e não exponha a porta 8080 na internet.

## 2. Quem testa (só o navegador)

Abra `http://<ip>:8080`.

### Streaming de teste (aba Ao vivo)

- Clique em **Iniciar streaming**.
- A tela repete três trechos **reais** da coleta, que o modelo não viu no treino:
  - sopro sem álcool;
  - perfume no ar;
  - sopro com álcool.
- Em cada sopro aparece "Sopro detectado → modelo classificando". Cerca de 30 s depois do fim do sopro, o modelo confirma a classe.

Resultado esperado: sem álcool → `sem efeito`; perfume → `sem efeito`; com álcool → `sob efeito`, com o alerta. O ciclo dura cerca de 2,5 min.

![Streaming de teste no fim do sopro com álcool](evidencias/tela-ao-vivo.png)

### Aba Modelo

São quatro sopros de exemplo: sem álcool, perfume, bebida e ar limpo. Cada um mostra a classe e a probabilidade que o modelo dá.

### Aba Análise

Compara os casos da coleta. Os dados vêm do banco da máquina que subiu o sistema. Se o banco estiver vazio, a aba fica vazia: rode `sh deploy/importar-lote.sh` (passo 4).

> **Se os gráficos da Análise não aparecerem no site** (https://soproseguro.com.br), suba o sistema localmente com os passos da seção 1. Com o lote importado, todos os gráficos aparecem. As abas Ao vivo e Modelo funcionam no site sem depender do banco.

## 3. Alerta no Telegram (opcional)

Para os testadores receberem o alerta do streaming:

1. Quem sobe o sistema cria um bot no @BotFather e um grupo com o bot.
2. Coloque `TELEGRAM_TOKEN` e `TELEGRAM_CHAT_ID` no `.env`. O passo a passo está em [embarcados.md](embarcados.md#alerta-por-telegram-bônus).
3. Rode `docker compose up -d --force-recreate alerta`.
4. Convide os testadores para o grupo.

Os alertas do streaming chegam marcados como **streaming de teste**. Nunca mande o token para o grupo nem faça commit do `.env`.

## 4. O que reportar

Anote para a equipe:

- a aba e o passo;
- o que aconteceu e o que era esperado;
- um print;
- o navegador usado.

Um erro de "modelo não respondeu" quase sempre quer dizer que o serviço `modelo` caiu ou que falta o `.joblib`. Para ver o log:

```bash
docker compose logs modelo
```
