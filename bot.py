import os
from dotenv import load_dotenv
import discord
from discord.ext import commands, tasks
from clash_news2 import get_latest_articles, get_article_summary

# Charger les variables du fichier .env
load_dotenv()
TOKEN = os.getenv("TOKEN_DISCORD")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

# Définir les intents
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

last_posted = None

@bot.event
async def on_ready():
    print(f"{bot.user} est connecté !")
    check_new_articles.start()

# ✅ Boucle automatique : envoie uniquement le nouvel article
@tasks.loop(minutes=30)
async def check_new_articles():
    global last_posted
    channel = await bot.fetch_channel(CHANNEL_ID)

    articles = get_latest_articles(limit=1)  # récupère seulement le dernier
    if not articles:
        return

    art = articles[0]
    if art["link"] == last_posted:
        return  # déjà posté, on ne renvoie rien

    resume = get_article_summary(art["link"])

    embed = discord.Embed(
        title=art["title"],
        url=art["link"],
        description=resume,
        color=discord.Color.blue()
    )
    embed.set_author(name="Clash of Clans Blog")
    embed.set_thumbnail(url=art["image"])
    embed.add_field(name="Date", value=art["date"], inline=True)
    embed.add_field(name="Catégorie", value=art["category"], inline=True)

    await channel.send(embed=embed)
    last_posted = art["link"]  # mémorise le dernier envoyé

bot.run(TOKEN)