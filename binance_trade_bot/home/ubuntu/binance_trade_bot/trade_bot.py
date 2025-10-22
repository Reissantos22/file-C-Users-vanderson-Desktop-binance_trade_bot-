import os
import time
from binance.client import Client
from binance.enums import *
import pandas as pd
import ta

# --- Configurações --- #
API_KEY = os.environ.get('BINANCE_API_KEY')
API_SECRET = os.environ.get('BINANCE_SECRET_KEY')

if not API_KEY or not API_SECRET:
    print("Erro: As variáveis de ambiente BINANCE_API_KEY e BINANCE_SECRET_KEY não estão configuradas.")
    print("Por favor, configure-as conforme as instruções no README.md.")
    exit()

client = Client(API_KEY, API_SECRET)

# --- Parâmetros da Estratégia (Configuráveis pelo Usuário) ---
SYMBOL = 'BTCUSDT'  # Ativo a ser negociado
QUANTITY = 0.0001   # Quantidade a ser negociada (em BTC, por exemplo)
INTERVAL = Client.KLINE_INTERVAL_1HOUR # Intervalo do candlestick (1h, 4h, 1d, etc.)

SMA_FAST_PERIOD = 10 # Período da Média Móvel Simples Rápida
SMA_SLOW_PERIOD = 30 # Período da Média Móvel Simples Lenta
RSI_PERIOD = 14      # Período do RSI
RSI_OVERBOUGHT = 70  # Nível de RSI para sobrevenda
RSI_OVERSOLD = 30    # Nível de RSI para sobrecompra

TRADE_ENABLED = False # Habilitar negociações reais (CUIDADO!)

# --- Funções do Bot --- #

def get_historical_data(symbol, interval, lookback='20 hours'):
    """Obtém dados históricos de candlesticks."""
    print(f"Obtendo dados históricos para {symbol} no intervalo de {interval}...")
    klines = client.get_historical_klines(symbol, interval, lookback)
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
    return df

def calculate_indicators(df):
    """Calcula as médias móveis e o RSI."""
    df['SMA_FAST'] = ta.trend.sma_indicator(df['close'], window=SMA_FAST_PERIOD)
    df['SMA_SLOW'] = ta.trend.sma_indicator(df['close'], window=SMA_SLOW_PERIOD)
    df['RSI'] = ta.momentum.rsi(df['close'], window=RSI_PERIOD)
    return df

def generate_signal(df):
    """Gera sinais de compra/venda com base na estratégia."""
    last_row = df.iloc[-1]
    previous_row = df.iloc[-2]

    buy_signal = False
    sell_signal = False

    # Condição de Compra: Crossover SMA_FAST acima de SMA_SLOW E RSI abaixo de OVERSOLD
    if previous_row['SMA_FAST'] < previous_row['SMA_SLOW'] and \
       last_row['SMA_FAST'] > last_row['SMA_SLOW'] and \
       last_row['RSI'] < RSI_OVERSOLD:
        buy_signal = True

    # Condição de Venda: Crossover SMA_FAST abaixo de SMA_SLOW E RSI acima de OVERBOUGHT
    if previous_row['SMA_FAST'] > previous_row['SMA_SLOW'] and \
       last_row['SMA_FAST'] < last_row['SMA_SLOW'] and \
       last_row['RSI'] > RSI_OVERBOUGHT:
        sell_signal = True

    return buy_signal, sell_signal

def execute_order(symbol, quantity, side):
    """Executa uma ordem no mercado (compra ou venda)."""
    if not TRADE_ENABLED:
        print("Modo de negociação real desabilitado. Nenhuma ordem será executada.")
        return None

    try:
        order = client.create_order(
            symbol=symbol,
            side=side,
            type=ORDER_TYPE_MARKET,
            quantity=quantity
        )
        print(f"Ordem {side} executada com sucesso: {order}")
        return order
    except Exception as e:
        print(f"Erro ao executar ordem {side}: {e}")
        return None

def get_balance(asset):
    """Obtém o saldo de um ativo na conta."""
    try:
        balance = client.get_asset_balance(asset=asset)
        return float(balance['free'])
    except Exception as e:
        print(f"Erro ao obter saldo de {asset}: {e}")
        return 0.0

def get_current_price(symbol):
    """Obtém o preço atual de um símbolo."""
    try:
        ticker = client.get_symbol_ticker(symbol=symbol)
        return float(ticker['price'])
    except Exception as e:
        print(f"Erro ao obter preço atual de {symbol}: {e}")
        return 0.0

def get_profit_loss(symbol, last_buy_price, current_price, quantity):
    """Calcula o lucro/prejuízo de uma posição."""
    if last_buy_price == 0:
        return 0.0
    return (current_price - last_buy_price) * quantity

# --- Loop Principal do Bot --- #

def run_bot():
    print("Iniciando Binance Trade Bot...")
    last_buy_price = 0.0 # Armazena o preço da última compra para cálculo de P&L
    position_open = False # Indica se há uma posição aberta

    while True:
        try:
            df = get_historical_data(SYMBOL, INTERVAL)
            if df.empty:
                print("Não foi possível obter dados. Tentando novamente em 60 segundos...")
                time.sleep(60)
                continue

            df = calculate_indicators(df)
            buy_signal, sell_signal = generate_signal(df)

            current_price = get_current_price(SYMBOL)
            print(f"[{pd.Timestamp.now()}] {SYMBOL} - Preço: {current_price:.2f} | SMA_FAST({SMA_FAST_PERIOD}): {df['SMA_FAST'].iloc[-1]:.2f} | SMA_SLOW({SMA_SLOW_PERIOD}): {df['SMA_SLOW'].iloc[-1]:.2f} | RSI({RSI_PERIOD}): {df['RSI'].iloc[-1]:.2f}")

            # Lógica de Compra
            if buy_signal and not position_open:
                print(f"Sinal de COMPRA detectado para {SYMBOL}!")
                # Verifica saldo disponível para compra (ex: USDT)
                quote_asset = SYMBOL.replace('BTC', '').replace('ETH', '').replace('BNB', '') # Ex: USDT
                if not quote_asset:
                    quote_asset = 'USDT' # Default para pares com BTC, ETH, BNB

                available_balance = get_balance(quote_asset)
                cost_of_trade = QUANTITY * current_price

                if available_balance >= cost_of_trade:
                    order = execute_order(SYMBOL, QUANTITY, SIDE_BUY)
                    if order:
                        last_buy_price = current_price
                        position_open = True
                else:
                    print(f"Saldo insuficiente de {quote_asset} para comprar {SYMBOL}. Saldo: {available_balance:.2f} {quote_asset}, Necessário: {cost_of_trade:.2f} {quote_asset}")

            # Lógica de Venda
            elif sell_signal and position_open:
                print(f"Sinal de VENDA detectado para {SYMBOL}!")
                # Verifica saldo disponível para venda (ex: BTC)
                base_asset = SYMBOL.replace(quote_asset, '') # Ex: BTC
                available_balance = get_balance(base_asset)

                if available_balance >= QUANTITY:
                    order = execute_order(SYMBOL, QUANTITY, SIDE_SELL)
                    if order:
                        profit_loss = get_profit_loss(SYMBOL, last_buy_price, current_price, QUANTITY)
                        print(f"Lucro/Prejuízo na última transação: {profit_loss:.4f} {quote_asset}")
                        last_buy_price = 0.0 # Resetar preço de compra
                        position_open = False
                else:
                    print(f"Saldo insuficiente de {base_asset} para vender {SYMBOL}. Saldo: {available_balance:.4f} {base_asset}, Necessário: {QUANTITY:.4f} {base_asset}")

            # Exibir P&L em tempo real se houver posição aberta
            if position_open and last_buy_price > 0:
                profit_loss_current = get_profit_loss(SYMBOL, last_buy_price, current_price, QUANTITY)
                print(f"P&L atual da posição: {profit_loss_current:.4f} {quote_asset}")

            time.sleep(60) # Espera 60 segundos antes da próxima iteração

        except Exception as e:
            print(f"Ocorreu um erro no loop principal: {e}")
            time.sleep(60) # Espera antes de tentar novamente

if __name__ == "__main__":
    run_bot()

