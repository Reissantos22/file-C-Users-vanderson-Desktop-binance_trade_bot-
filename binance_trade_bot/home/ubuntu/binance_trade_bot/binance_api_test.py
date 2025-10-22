import os
from binance.client import Client

# Carregar as chaves de API das variáveis de ambiente
api_key = os.environ.get('BINANCE_API_KEY')
api_secret = os.environ.get('BINANCE_SECRET_KEY')

if not api_key or not api_secret:
    print("Erro: As variáveis de ambiente BINANCE_API_KEY e BINANCE_SECRET_KEY não estão configuradas.")
    print("Por favor, configure-as conforme as instruções no README.md.")
else:
    try:
        # Inicializar o cliente da Binance
        client = Client(api_key, api_secret)

        # Testar a conexão obtendo o status do servidor
        status = client.get_system_status()
        if status['status'] == 0:
            print("Conexão com a API da Binance estabelecida com sucesso!")
            print(f"Status do sistema: {status['msg']}")

            # Obter informações da conta (exemplo)
            account_info = client.get_account()
            print("Informações da conta obtidas com sucesso.")
            # print(account_info) # Descomente para ver todas as informações da conta

            # Obter o preço de um ativo (exemplo: BTCUSDT)
            btc_price = client.get_symbol_ticker(symbol='BTCUSDT')
            print(f"Preço atual do BTCUSDT: {btc_price['price']}")

        else:
            print(f"Erro ao conectar à API da Binance: {status['msg']}")

    except Exception as e:
        print(f"Ocorreu um erro: {e}")
        print("Verifique suas chaves de API e sua conexão com a internet.")

