import discord
from discord.ext import commands, tasks
import requests
import os
import random
import webserver

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
RECOMMEND_CHANNEL_ID = int(os.getenv("RECOMMEND_CHANNEL_ID", 0))  # ID del canal de recomendaciones

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='/', intents=intents)

@bot.command()
async def anime(ctx, *, nombre: str):
    try:
        search_url = f"https://api.jikan.moe/v4/anime?q={nombre}&limit=1"
        search_response = requests.get(search_url)
        search_data = search_response.json()

        if not search_data["data"]:
            await ctx.send("No se ha encontrado el anime.")
            return

        anime = search_data["data"][0]
        await send_anime_embed(ctx, anime)

    except Exception as e:
        await ctx.send("Ocurrió un error al obtener la información del anime.")
        print("Error:", e)

@anime.error
async def error_typer(ctx, error):
    if isinstance(error, commands.errors.MissingRequiredArgument):
        await ctx.send("Tienes que pasarme un anime.")

async def send_anime_embed(destination, anime):
    url = anime["url"]
    image_url = anime["images"]["jpg"]["large_image_url"]
    title = anime["title"]
    title_english = anime.get("title_english", "N/A")
    title_japanese = anime.get("title_japanese", "N/A")
    score = anime.get("score", "N/A")
    scored_by = anime.get("scored_by", "N/A")
    rank = anime.get("rank", "N/A")
    popularity = anime.get("popularity", "N/A")
    members = anime.get("members", "N/A")
    favorites = anime.get("favorites", "N/A")
    synopsis = anime.get("synopsis", "No disponible.")
    year = anime.get("year", "N/A")
    genres = ", ".join([genre["name"] for genre in anime["genres"]]) if anime["genres"] else "N/A"
    status = anime.get("status", "N/A")

    embed = discord.Embed(
        title=title,
        url=url,
        description=synopsis,
        color=discord.Color.purple()
    )
    embed.set_thumbnail(url=image_url)
    embed.add_field(name="Título en inglés", value=title_english, inline=False)
    embed.add_field(name="Título en japonés", value=title_japanese, inline=False)
    embed.add_field(name="Puntuación", value=score, inline=True)
    embed.add_field(name="Número de votos", value=scored_by, inline=True)
    embed.add_field(name="Rango", value=rank, inline=True)
    embed.add_field(name="Popularidad", value=popularity, inline=True)
    embed.add_field(name="Miembros", value=members, inline=True)
    embed.add_field(name="Favoritos", value=favorites, inline=True)
    embed.add_field(name="Año", value=year, inline=True)
    embed.add_field(name="Géneros", value=genres, inline=False)
    embed.add_field(name="Estado", value=status, inline=False)

    await destination.send(embed=embed)

# Tarea de recomendación diaria
@tasks.loop(hours=24)
async def daily_recommendation():
    if RECOMMEND_CHANNEL_ID == 0:
        print("No se ha configurado el ID del canal para recomendaciones.")
        return

    channel = bot.get_channel(RECOMMEND_CHANNEL_ID)
    if channel is None:
        print("No se pudo encontrar el canal de recomendaciones.")
        return

    try:
        random_page = random.randint(1, 100)  # Ajusta el rango si es necesario
        response = requests.get(f"https://api.jikan.moe/v4/anime?page={random_page}&limit=25")
        anime_list = response.json().get("data", [])

        if not anime_list:
            print("No se encontraron animes en la página aleatoria.")
            return

        anime = random.choice(anime_list)
        await send_anime_embed(channel, anime)

    except Exception as e:
        print("Error en la recomendación diaria:", e)

@bot.event
async def on_ready():
    print(f"Estamos dentro! {bot.user}")
    daily_recommendation.start()

webserver.keep_alive()
bot.run(DISCORD_TOKEN)
