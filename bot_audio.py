import discord
import socket
import threading
import asyncio
from discord.ext import commands
import sys
import os

try:
    import nacl  # noqa: F401
    print(f"PyNaCl OK. Python: {sys.executable}")
except Exception as e:
    print(f"PyNaCl NAO carregou ({e}). Python: {sys.executable}")

def carregar_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            if key and key not in os.environ:
                os.environ[key] = value


carregar_env()

# --- COLOQUE SEU TOKEN NO ARQUIVO .env ---
TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
if not TOKEN:
    print("ERRO: DISCORD_TOKEN nao definido no arquivo .env.")
    sys.exit(1)
HOST = '127.0.0.1'
PORT = 5000
VOICE_CHANNEL_ID_STR = os.getenv("VOICE_CHANNEL_ID", "").strip()  # Ex: 123456789012345678
VOICE_CHANNEL_ID = int(VOICE_CHANNEL_ID_STR) if VOICE_CHANNEL_ID_STR else None

# Configuracoes do Bot
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents)

voice_client = None


# --- Servidor que ouve o Java ---
def servidor_socket(loop):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.bind((HOST, PORT))
    except OSError:
        print(f"Porta {PORT} ocupada. Tente fechar terminais antigos ou mude a porta.")
        return

    server.listen()
    print(f"Python pronto para receber comandos do Java na porta {PORT}...")

    while True:
        try:
            conn, addr = server.accept()
            print(f"Conexao recebida de {addr}")
            msg = conn.recv(1024).decode('utf-8')
            if msg:
                print(f"Comando recebido: {msg}")
                asyncio.run_coroutine_threadsafe(executar_comando(msg), loop)
            else:
                print("Conexao recebida sem comando.")
            conn.close()
        except Exception as e:
            print(f"Erro na conexao: {e}")


async def obter_canal_voz():
    if VOICE_CHANNEL_ID:
        try:
            channel = await bot.fetch_channel(VOICE_CHANNEL_ID)
            if isinstance(channel, discord.VoiceChannel):
                return channel
            print(f"ID {VOICE_CHANNEL_ID} nao e um canal de voz.")
        except Exception as e:
            print(f"Falha ao buscar canal {VOICE_CHANNEL_ID}: {e}")

    for guild in bot.guilds:
        if guild.voice_channels:
            return guild.voice_channels[0]
    return None


async def executar_comando(comando):
    global voice_client
    comando = comando.strip()
    print(f"Executando comando: '{comando}'")

    # --- COMANDO: CONECTAR ---
    if comando == "conectar":
        target_channel = await obter_canal_voz()
        if not target_channel:
            print("Nao encontrei nenhum canal de voz disponivel.")
            return

        try:
            if voice_client and voice_client.is_connected():
                await voice_client.move_to(target_channel)
            else:
                voice_client = await target_channel.connect()
            print(f"Conectado em: {target_channel.name}")
            return
        except Exception as e:
            print(f"Erro ao conectar no canal de voz: {e}")

    # --- COMANDO: DESCONECTAR ---
    elif comando == "desconectar":
        if voice_client and voice_client.is_connected():
            await voice_client.disconnect()
            print("Desconectado.")

    # --- COMANDO: TOCAR ---
    elif comando.startswith("play:"):
        arquivo = comando.split(":", 1)[1]

        # Verifica se esta conectado
        if voice_client and voice_client.is_connected():
            if voice_client.is_playing():
                voice_client.stop()

            try:
                # Tenta tocar
                source = discord.FFmpegPCMAudio(source=arquivo, executable='ffmpeg.exe')
                voice_client.play(source)
                print(f"Tocando: {arquivo}")
            except Exception as e:
                print(f"Erro no FFmpeg: {e}")
                print("DICA: Verifique se o arquivo 'ffmpeg.exe' esta na pasta junto com o script.")
        else:
            print("O bot precisa estar conectado primeiro! Clique em 'Conectar na Voz'.")

    # --- COMANDO: PARAR ---
    elif comando == "stop":
        if voice_client and voice_client.is_connected():
            if voice_client.is_playing():
                voice_client.stop()
                print("Audio parado.")
            else:
                print("Nenhum audio tocando no momento.")
        else:
            print("Bot nao esta conectado em voz.")


@bot.event
async def on_ready():
    print(f"Bot de audio online: {bot.user}")
    print(f"Socket escutando em {HOST}:{PORT}")
    t = threading.Thread(target=servidor_socket, args=(bot.loop,))
    t.start()


bot.run(TOKEN)
