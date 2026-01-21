import discord
import asyncio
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

# Configurando as permissoes
intents = discord.Intents.default()
intents.message_content = True


class MeuCliente(discord.Client):
    async def on_ready(self):
        print("------------------------------------------")
        print(f"SINAL VERDE! Conectado como {self.user}")
        print(f"ID do Bot: {self.user.id}")
        print("------------------------------------------")

    async def on_message(self, message):
        # Nao deixa o bot responder a ele mesmo
        if message.author == self.user:
            return

        if message.content.startswith("$oi"):
            await message.channel.send("Ola! Estou vivo!")


client = MeuCliente(intents=intents)

try:
    print("Tentando conectar... (aguarde uns segundos)")
    client.run(TOKEN)
except discord.errors.LoginFailure:
    print("ERRO: Seu TOKEN esta invalido. Verifique se copiou certo no site.")
except discord.errors.PrivilegedIntentsRequired:
    print("ERRO: Voce esqueceu de ativar as INTENTS no site do desenvolvedor.")
except Exception as e:
    print(f"OUTRO ERRO: {e}")
