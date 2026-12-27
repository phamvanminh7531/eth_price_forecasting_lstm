import websocket, json
from datetime import datetime
import csv

socket_url = "wss://stream.binance.com:9443/ws/ethusdt@kline_1m"
f = open('eth_price_data.csv', 'w', encoding='utf-8')
writer = csv.writer(f)

def on_message(ws, message):
    json_message = json.loads(message)
    time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    price = json_message['k']['h']
    writer.writerow([time, price])

def on_error(ws, error):
    print(error)

def on_close(ws, close_status_code, close_msg):
    f.close()
    print("### closed ###")

def on_open(ws):
    print("Opened connection")

websocket.enableTrace(True)
ws = websocket.WebSocketApp(socket_url,
                        on_message=on_message,
                        on_close=on_close)

ws.run_forever()