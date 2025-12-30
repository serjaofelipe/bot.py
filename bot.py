import socket
import telebot
import pyautogui
import os
import time
import cv2
from datetime import datetime

# --- CONFIGURAÇÕES ---
SEU_TOKEN = '8319089179:AAHNW9vBcm0Dyjd9xBk4Xam3KZzhrf_DHYo'
SEU_CHAT_ID = '7704757217'

# Pega a pasta exata onde este script está (Corrige erro de "file not found" na inicialização)
PASTA_RAIZ = os.path.dirname(os.path.abspath(__file__))

# Variável para guardar o que o ESP32 mandou (temperatura/umidade)
ULTIMO_DADO_ESP32 = "Aguardando dados..."

# Inicializa o bot
bot = telebot.TeleBot(SEU_TOKEN)


# --- 0. FUNÇÃO: AGUARDAR INTERNET ---
def aguardar_internet_silenciosamente():
    while True:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=5)
            break
        except:
            time.sleep(5)

# --- 2. COMANDOS DO BOT TELEGRAM ---


@bot.message_handler(commands=['ip'])
def descobrir_ip(mensagem):
    if str(mensagem.chat.id) != SEU_CHAT_ID: return
    try:
        hostname = socket.gethostname()
        ip_local = socket.gethostbyname(hostname)
        bot.reply_to(mensagem, f"📡 IP Local: {ip_local}")
    except:
        bot.reply_to(mensagem, "Erro ao pegar IP.")


@bot.message_handler(commands=['print'])
def tirar_print(mensagem):
    if str(mensagem.chat.id) != SEU_CHAT_ID: return
    bot.send_message(SEU_CHAT_ID, "📸 Tirando print...")
    try:
        caminho = os.path.join(PASTA_RAIZ, "print_temp.png")
        screenshot = pyautogui.screenshot()
        screenshot.save(caminho)
        with open(caminho, 'rb') as foto:
            bot.send_photo(SEU_CHAT_ID, foto)
        try:
            os.remove(caminho)
        except:
            pass
    except Exception as e:
        bot.reply_to(mensagem, f"Erro no print: {e}")


@bot.message_handler(commands=['foto'])
def foto_webcam(mensagem):
    if str(mensagem.chat.id) != SEU_CHAT_ID: return
    bot.reply_to(mensagem, "🕵️ Capturando webcam...")
    try:
        cam = cv2.VideoCapture(0)
        ret, frame = cam.read()
        if ret:
            caminho = os.path.join(PASTA_RAIZ, "webcam_temp.jpg")
            cv2.imwrite(caminho, frame)
            cam.release()
            with open(caminho, 'rb') as foto:
                bot.send_photo(SEU_CHAT_ID, foto)
            try:
                os.remove(caminho)
            except:
                pass
        else:
            cam.release()
            bot.reply_to(mensagem, "Não foi possível acessar a câmera.")
    except Exception as e:
        bot.reply_to(mensagem, f"Erro na câmera: {e}")


@bot.message_handler(commands=['msg'])
def alerta_tela(mensagem):
    if str(mensagem.chat.id) != SEU_CHAT_ID: return
    texto = mensagem.text.replace("/msg ", "")
    bot.reply_to(mensagem, f"Exibindo: {texto}")
    pyautogui.alert(text=texto, title='MENSAGEM DO DONO', button='OK')


@bot.message_handler(commands=['bloquear'])
def bloquear(m):
    if str(m.chat.id) != SEU_CHAT_ID: return
    bot.reply_to(m, "🔒 Bloqueando PC...")
    os.system("rundll32.exe user32.dll,LockWorkStation")


@bot.message_handler(commands=['panico'])
def panico(m):
    if str(m.chat.id) != SEU_CHAT_ID: return
    pyautogui.hotkey('win', 'd')
    pyautogui.press('volumemute')
    bot.reply_to(m, "🙈 Modo Pânico ativado!")


@bot.message_handler(commands=['desligar'])
def desligar(m):
    if str(m.chat.id) != SEU_CHAT_ID: return
    bot.reply_to(m, "💀 Desligando o sistema...")
    os.system("shutdown /s /t 5")


@bot.message_handler(commands=['reiniciar'])
def reiniciar_pc(m):
    if str(m.chat.id) != SEU_CHAT_ID: return
    bot.reply_to(m, "🔄 Reiniciando o sistema...")
    os.system("shutdown /r /t 5")


@bot.message_handler(commands=['suspender'])
def suspender_pc(m):
    if str(m.chat.id) != SEU_CHAT_ID: return
    bot.reply_to(m, "💤 Suspendendo o computador...")
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")


# --- 3. LOOP PRINCIPAL ---
if __name__ == "__main__":
    aguardar_internet_silenciosamente()

    try:
        # AQUI ESTÁ A LISTA COMPLETA QUE VOCÊ PEDIU
        bot.send_message(SEU_CHAT_ID,
                         "🤖 **SISTEMA INICIADO!**\n\n"
                         "📝 **Comandos Disponíveis:**\n"
                         "/status - Ver temperatura e PC\n"
                         "/ip - Ver endereço IP\n"
                         "/print - Print da tela\n"
                         "/foto - Foto da webcam\n"
                         "/msg [texto] - Mandar aviso na tela\n"
                         "/bloquear - Bloquear tela\n"
                         "/panico - Minimizar tudo e mutar\n"
                         "/suspender - Dormir PC\n"
                         "/reiniciar - Reiniciar PC\n"
                         "/desligar - Desligar PC"
                         )
    except:
        pass

    while True:
        try:
            bot.polling(non_stop=True, timeout=60, long_polling_timeout=60)
        except Exception as e:
            time.sleep(5)
