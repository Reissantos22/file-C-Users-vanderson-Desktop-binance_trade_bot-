# Binance Trade Bot

Este projeto visa desenvolver um trade bot autônomo para negociar criptomoedas na Binance, utilizando a API do cliente. O bot permitirá ao usuário definir o ativo e a quantidade a ser negociada, visualizar transações e lucros em tempo real, e tomar decisões autônomas de entrada no mercado com base em estratégias predefinidas.

## Configuração do Ambiente de Desenvolvimento

### 1. Instalação de Dependências

Certifique-se de ter Python 3.x instalado. Em seguida, instale a biblioteca `python-binance`:

```bash
pip3 install python-binance
```

### 2. Obtenção das Chaves de API da Binance

Para que o bot possa interagir com a sua conta Binance, você precisará gerar um par de chaves API (API Key e Secret Key). Siga os passos abaixo na plataforma Binance:

1.  **Acesse sua conta Binance:** Faça login na sua conta Binance.
2.  **Vá para Gerenciamento de API:** No menu do usuário, procure por "Gerenciamento de API" ou "API Management".
3.  **Crie uma nova chave API:** Siga as instruções para criar uma nova chave API. Certifique-se de que as permissões para "Habilitar Leitura" e "Habilitar Negociação Spot & Margin" estejam ativadas. **Não habilite a opção de saque para sua chave API por segurança.**
4.  **Salve suas chaves:** A API Key e a Secret Key serão exibidas apenas uma vez. **Copie-as imediatamente e armazene-as em um local seguro.** A Secret Key não poderá ser recuperada posteriormente.

### 3. Configuração das Variáveis de Ambiente

Para garantir a segurança das suas chaves API, é altamente recomendável não as incluir diretamente no código. Em vez disso, configure-as como variáveis de ambiente.

Você pode fazer isso adicionando as seguintes linhas ao seu arquivo `.bashrc`, `.zshrc` ou similar (dependendo do seu shell) e depois recarregando o terminal (`source ~/.bashrc`):

```bash
export BINANCE_API_KEY="Sua_API_Key_Aqui"
export BINANCE_SECRET_KEY="Sua_Secret_Key_Aqui"
```

Substitua `"Sua_API_Key_Aqui"` e `"Sua_Secret_Key_Aqui"` pelas chaves que você obteve da Binance.

Alternativamente, para fins de desenvolvimento local, você pode criar um arquivo `.env` na raiz do projeto e usar uma biblioteca como `python-dotenv` para carregá-las. No entanto, para o ambiente de sandbox, as variáveis de ambiente são a forma mais segura e prática.

## Próximos Passos

Com o ambiente configurado e as chaves API prontas, o próximo passo será implementar a lógica do trade bot, incluindo a estratégia de negociação, o gerenciamento de ativos e a execução de ordens.


## Estratégia de Negociação Implementada

O bot utiliza uma estratégia combinada de **Cruzamento de Médias Móveis Simples (SMA)** e **Índice de Força Relativa (RSI)** para determinar os pontos de entrada e saída.

### Indicadores:

*   **SMA Rápida (SMA_FAST):** Média móvel de curto prazo (padrão: 10 períodos).
*   **SMA Lenta (SMA_SLOW):** Média móvel de longo prazo (padrão: 30 períodos).
*   **RSI (Relative Strength Index):** Indicador de momentum que mede a velocidade e a mudança dos movimentos de preço (padrão: 14 períodos).

### Lógica da Estratégia:

*   **Sinal de Compra:** Gerado quando a SMA Rápida cruza acima da SMA Lenta (indicando uma tendência de alta) **E** o RSI está abaixo do nível de sobrevenda (padrão: 30), sugerindo que o ativo está subvalorizado e pode haver uma reversão para cima.
*   **Sinal de Venda:** Gerado quando a SMA Rápida cruza abaixo da SMA Lenta (indicando uma tendência de baixa) **E** o RSI está acima do nível de sobrecompra (padrão: 70), sugerindo que o ativo está supervalorizado e pode haver uma reversão para baixo.

### Gerenciamento de Ativos e Visualização:

O bot monitora continuamente o mercado e exibe em tempo real:

*   O preço atual do ativo.
*   Os valores das SMAs e do RSI.
*   O Lucro/Prejuízo (P&L) atual da posição, caso haja uma posição aberta.
*   Verifica o saldo disponível antes de executar ordens de compra/venda.

## Como Rodar o Bot

1.  **Certifique-se de que suas chaves de API da Binance estão configuradas** como variáveis de ambiente (conforme a seção "Configuração das Variáveis de Ambiente" acima).
2.  **Navegue até o diretório do projeto** no seu terminal:
    ```bash
    cd /home/ubuntu/binance_trade_bot
    ```
3.  **Execute o script do bot:**
    ```bash
    python3 trade_bot.py
    ```

### Parâmetros Configuráveis no `trade_bot.py`:

Você pode ajustar os seguintes parâmetros diretamente no arquivo `trade_bot.py` para personalizar a estratégia:

*   `SYMBOL`: O par de negociação (ex: `'BTCUSDT'`).
*   `QUANTITY`: A quantidade do ativo base a ser negociada em cada transação.
*   `INTERVAL`: O intervalo do candlestick para análise (ex: `Client.KLINE_INTERVAL_1HOUR`).
*   `SMA_FAST_PERIOD`, `SMA_SLOW_PERIOD`, `RSI_PERIOD`, `RSI_OVERBOUGHT`, `RSI_OVERSOLD`: Parâmetros para os indicadores técnicos.
*   `TRADE_ENABLED`: **MUITO IMPORTANTE!** Defina como `False` para rodar o bot em modo de simulação (paper trading) sem executar ordens reais. Defina como `True` **apenas quando estiver confiante** na estratégia e quiser operar com dinheiro real.

**Atenção:** É altamente recomendável testar o bot extensivamente em um ambiente de simulação (paper trading ou backtesting) antes de habilitar negociações reais. O mercado de criptomoedas é volátil e o trading envolve riscos de perda de capital.



## Interface de Visualização em Tempo Real

Uma interface web básica foi desenvolvida usando Flask e SocketIO para visualizar o status do bot e os dados de mercado em tempo real. Esta interface permite monitorar:

*   Preço atual do ativo
*   Valores dos indicadores (SMA Rápida, SMA Lenta, RSI)
*   Sinais de compra/venda gerados
*   Status da posição (aberta/fechada)
*   Preço da última compra (para cálculo de P&L)
*   Lucro/Prejuízo (P&L) da posição atual
*   Logs de eventos do bot

### Como Rodar a Interface Web:

1.  **Certifique-se de que suas chaves de API da Binance estão configuradas** como variáveis de ambiente.
2.  **Navegue até o diretório do projeto** no seu terminal:
    ```bash
    cd /home/ubuntu/binance_trade_bot
    ```
3.  **Execute o servidor Flask:**
    ```bash
    python3 app.py
    ```
    O servidor será iniciado e o bot começará a operar em segundo plano, enviando dados para a interface web.

4.  **Acesse a interface no seu navegador:**
    Após iniciar o servidor, você precisará expor a porta 5000 para acessar a interface web. A ferramenta que você está usando (Manus AI) pode fornecer um link temporário para isso. Uma vez que o link estiver disponível, abra-o no seu navegador.

**Observação:** A lógica de execução de ordens reais está no `trade_bot.py`. O `app.py` se encarrega de iniciar a thread do bot e de comunicar os dados para o frontend, mas as ordens só serão executadas se `TRADE_ENABLED` estiver como `True` no `trade_bot.py`.



## Teste e Otimização (Backtesting)

O script `backtester.py` permite testar a estratégia de negociação com dados históricos da Binance para avaliar seu desempenho e otimizar os parâmetros antes de operar com capital real.

### Como Usar o Backtester:

1.  **Certifique-se de que suas chaves de API da Binance estão configuradas** como variáveis de ambiente, pois o backtester também precisa delas para buscar dados históricos.
2.  **Navegue até o diretório do projeto** no seu terminal:
    ```bash
    cd /home/ubuntu/binance_trade_bot
    ```
3.  **Execute o script do backtester:**
    ```bash
    python3 backtester.py
    ```

### Parâmetros Configuráveis no `backtester.py`:

Você pode ajustar os seguintes parâmetros diretamente no arquivo `backtester.py`:

*   `SYMBOL`, `INTERVAL`, `SMA_FAST_PERIOD`, `SMA_SLOW_PERIOD`, `RSI_PERIOD`, `RSI_OVERBOUGHT`, `RSI_OVERSOLD`: Devem ser os mesmos que você planeja usar no `trade_bot.py` para testar a mesma estratégia.
*   `start_date`, `end_date`: Período para o qual o backtest será executado (ex: `'1 Jan, 2024'`, `'1 Feb, 2024'`).
*   `initial_capital`: Capital inicial para a simulação (em USDT).
*   `trade_quantity`: Quantidade do ativo base a ser negociada em cada transação.

### Saída do Backtester:

O script imprimirá no console os resultados do backtest, incluindo capital inicial, valor final, lucro total, porcentagem de lucro e número de trades. Além disso, os detalhes de cada trade serão salvos em um arquivo `backtest_results.csv` na raiz do projeto.

**Importante:** O backtesting é uma ferramenta valiosa, mas não garante resultados futuros. O mercado de criptomoedas é dinâmico e estratégias que funcionaram no passado podem não funcionar no futuro.

