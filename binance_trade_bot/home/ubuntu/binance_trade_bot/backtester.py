import pandas as pd
import ta
from binance.client import Client
import os

# --- Configurações (devem ser as mesmas do trade_bot.py para consistência) ---
SYMBOL = 'BTCUSDT'
INTERVAL = Client.KLINE_INTERVAL_1HOUR

SMA_FAST_PERIOD = 10
SMA_SLOW_PERIOD = 30
RSI_PERIOD = 14
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30

# --- Funções auxiliares (copiadas de trade_bot.py para auto-suficiência) ---
def get_historical_data_backtest(symbol, interval, start_str, end_str=None):
    """Obtém dados históricos de candlesticks para backtesting."""
    API_KEY = os.environ.get('BINANCE_API_KEY')
    API_SECRET = os.environ.get('BINANCE_SECRET_KEY')
    client = Client(API_KEY, API_SECRET) # Cliente é necessário para buscar dados históricos

    print(f"Obtendo dados históricos para {symbol} no intervalo de {interval} de {start_str} até {end_str if end_str else 'agora'}...")
    klines = client.get_historical_klines(symbol, interval, start_str, end_str)
    df = pd.DataFrame(klines, columns=[
        'open_time', 'open', 'high', 'low', 'close', 'volume', 'close_time',
        'quote_asset_volume', 'number_of_trades', 'taker_buy_base_asset_volume',
        'taker_buy_quote_asset_volume', 'ignore'
    ])
    df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
    df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
    df['close'] = pd.to_numeric(df['close'])
    df['open'] = pd.to_numeric(df['open'])
    df['high'] = pd.to_numeric(df['high'])
    df['low'] = pd.to_numeric(df['low'])
    df.set_index('close_time', inplace=True)
    return df

def calculate_indicators(df):
    """Calcula as médias móveis e o RSI."""
    df['SMA_FAST'] = ta.trend.sma_indicator(df['close'], window=SMA_FAST_PERIOD)
    df['SMA_SLOW'] = ta.trend.sma_indicator(df['close'], window=SMA_SLOW_PERIOD)
    df['RSI'] = ta.momentum.rsi(df['close'], window=RSI_PERIOD)
    return df

def generate_signal(df, i):
    """Gera sinais de compra/venda para um ponto específico no tempo."""
    if i < max(SMA_FAST_PERIOD, SMA_SLOW_PERIOD, RSI_PERIOD):
        return False, False # Não há dados suficientes para calcular os indicadores

    current_row = df.iloc[i]
    previous_row = df.iloc[i-1]

    buy_signal = False
    sell_signal = False

    # Condição de Compra: Crossover SMA_FAST acima de SMA_SLOW E RSI abaixo de OVERSOLD
    if previous_row['SMA_FAST'] < previous_row['SMA_SLOW'] and \
       current_row['SMA_FAST'] > current_row['SMA_SLOW'] and \
       current_row['RSI'] < RSI_OVERSOLD:
        buy_signal = True

    # Condição de Venda: Crossover SMA_FAST abaixo de SMA_SLOW E RSI acima de OVERBOUGHT
    if previous_row['SMA_FAST'] > previous_row['SMA_SLOW'] and \
       current_row['SMA_FAST'] < current_row['SMA_SLOW'] and \
       current_row['RSI'] > RSI_OVERBOUGHT:
        sell_signal = True

    return buy_signal, sell_signal

# --- Lógica de Backtesting --- #

def run_backtest(symbol, interval, start_date, end_date, initial_capital, trade_quantity):
    print(f"Iniciando backtest para {symbol} de {start_date} a {end_date}...")
    df = get_historical_data_backtest(symbol, interval, start_date, end_date)
    df = calculate_indicators(df)
    df.dropna(inplace=True)

    capital = initial_capital
    shares = 0
    trades = []

    for i in range(1, len(df)):
        buy_signal, sell_signal = generate_signal(df, i)
        current_price = df['close'].iloc[i]

        if buy_signal and capital >= current_price * trade_quantity:
            shares_to_buy = trade_quantity
            cost = shares_to_buy * current_price
            capital -= cost
            shares += shares_to_buy
            trades.append({
                'time': df.index[i],
                'type': 'BUY',
                'price': current_price,
                'quantity': shares_to_buy,
                'capital': capital,
                'shares': shares
            })
            print(f"BUY: {df.index[i]} - Preço: {current_price:.2f}, Capital: {capital:.2f}, Ações: {shares:.4f}")

        elif sell_signal and shares >= trade_quantity:
            shares_to_sell = trade_quantity
            revenue = shares_to_sell * current_price
            capital += revenue
            shares -= shares_to_sell
            trades.append({
                'time': df.index[i],
                'type': 'SELL',
                'price': current_price,
                'quantity': shares_to_sell,
                'capital': capital,
                'shares': shares
            })
            print(f"SELL: {df.index[i]} - Preço: {current_price:.2f}, Capital: {capital:.2f}, Ações: {shares:.4f}")

    final_value = capital + shares * df['close'].iloc[-1]
    profit = final_value - initial_capital
    profit_percentage = (profit / initial_capital) * 100

    print("\n--- Resultados do Backtest ---")
    print(f"Capital Inicial: {initial_capital:.2f}")
    print(f"Valor Final: {final_value:.2f}")
    print(f"Lucro Total: {profit:.2f}")
    print(f"Porcentagem de Lucro: {profit_percentage:.2f}%")
    print(f"Número de Trades: {len(trades)}")
    return pd.DataFrame(trades)

if __name__ == "__main__":
    # Exemplo de uso do backtester
    # ATENÇÃO: Ajuste as datas e a quantidade de trade conforme necessário
    # Certifique-se de que suas variáveis de ambiente BINANCE_API_KEY e BINANCE_SECRET_KEY estão configuradas.
    
    # Para testar, você pode usar um período de tempo menor para evitar longas esperas na busca de dados.
    # Ex: '1 Jan, 2024' para '1 Feb, 2024'
    trades_df = run_backtest(
        symbol=SYMBOL,
        interval=INTERVAL,
        start_date='1 Oct, 2024',
        end_date='22 Oct, 2025', # Data atual
        initial_capital=1000, # Capital inicial em USDT
        trade_quantity=0.0001 # Quantidade de BTC a ser negociada por trade
    )

    if not trades_df.empty:
        trades_df.to_csv('backtest_results.csv', index=False)
        print("Resultados do backtest salvos em 'backtest_results.csv'")
    else:
        print("Nenhum trade realizado durante o backtest.")

