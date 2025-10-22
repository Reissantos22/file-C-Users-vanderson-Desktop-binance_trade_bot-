import os
import threading
import time
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import pandas as pd
import ta

# Importar a lógica do bot
from trade_bot import get_historical_data, calculate_indicators, generate_signal, get_current_price, get_balance, get_profit_loss, SYMBOL, QUANTITY, INTERVAL, SMA_FAST_PERIOD, SMA_SLOW_PERIOD, RSI_PERIOD, RSI_OVERBOUGHT, RSI_OVERSOLD, TRADE_ENABLED

app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecret"
socketio = SocketIO(app, cors_allowed_origins="*")

# Variáveis globais para o estado do bot
last_buy_price = 0.0
position_open = False

@app.route("/")
def index():
    return render_template("index.html")

def bot_thread():
    global last_buy_price, position_open
    print("Iniciando thread do bot...")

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

            # Emitir dados em tempo real para o frontend
            data = {
                "timestamp": str(pd.Timestamp.now()),
                "symbol": SYMBOL,
                "current_price": f"{current_price:.2f}",
                "sma_fast": f"{df["SMA_FAST"].iloc[-1]:.2f}",
                "sma_slow": f"{df["SMA_SLOW"].iloc[-1]:.2f}",
                "rsi": f"{df["RSI"].iloc[-1]:.2f}",
                "buy_signal": buy_signal,
                "sell_signal": sell_signal,
                "position_open": position_open,
                "last_buy_price": f"{last_buy_price:.2f}" if last_buy_price > 0 else "N/A"
            }
            socketio.emit("market_data", data)

            # Lógica de Compra (simplificada para o frontend, a execução real está em trade_bot.py)
            if buy_signal and not position_open:
                print(f"Sinal de COMPRA detectado para {SYMBOL}!")
                # Aqui, em um bot real, você chamaria execute_order e atualizaria last_buy_price e position_open
                # Para fins de visualização, apenas simulamos a mudança de estado
                position_open = True # Simula a abertura de posição
                last_buy_price = current_price # Simula o preço de compra
                socketio.emit("bot_message", {"type": "info", "message": f"Sinal de COMPRA detectado para {SYMBOL}!"})

            # Lógica de Venda (simplificada para o frontend)
            elif sell_signal and position_open:
                print(f"Sinal de VENDA detectado para {SYMBOL}!")
                # Para fins de visualização, apenas simulamos a mudança de estado
                profit_loss = get_profit_loss(SYMBOL, last_buy_price, current_price, QUANTITY)
                socketio.emit("bot_message", {"type": "info", "message": f"Sinal de VENDA detectado para {SYMBOL}! P&L: {profit_loss:.4f}"})
                last_buy_price = 0.0
                position_open = False
            
            if position_open and last_buy_price > 0:
                profit_loss_current = get_profit_loss(SYMBOL, last_buy_price, current_price, QUANTITY)
                socketio.emit("profit_loss", {"value": f"{profit_loss_current:.4f}"})

            time.sleep(60) # Espera 60 segundos antes da próxima iteração

        except Exception as e:
            print(f"Ocorreu um erro na thread do bot: {e}")
            socketio.emit("bot_message", {"type": "error", "message": f"Erro na thread do bot: {e}"})
            time.sleep(60) # Espera antes de tentar novamente

@socketio.on("connect")
def test_connect():
    print("Cliente conectado!")
    emit("bot_message", {"type": "info", "message": "Conectado ao servidor do bot."}) 

@socketio.on("disconnect")
def test_disconnect():
    print("Cliente desconectado!")

if __name__ == "__main__":
    # Iniciar a thread do bot em segundo plano
    bot_thread_instance = threading.Thread(target=bot_thread)
    bot_thread_instance.daemon = True # Permite que a thread seja encerrada quando o programa principal termina
    bot_thread_instance.start()

    # Iniciar o servidor Flask-SocketIO
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)

