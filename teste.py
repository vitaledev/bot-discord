import discord
from discord.ext import commands
import os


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
    raise SystemExit(1)

# Configuracao de Permissoes
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print("------------------------------------------------")
    print(f"SUCESSO! O Bot conectou como: {bot.user}")
    print("------------------------------------------------")


try:
    bot.run(TOKEN)
except Exception as e:
    print(f"ERRO FATAL: {e}")
