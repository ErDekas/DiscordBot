import discord
from discord.ext import commands

import requests
import os
import random
import webserver
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='/', intents=intents)

@bot.command()
async def anime(ctx, *, nombre: str):
    try:
        # Realizar la búsqueda del anime por nombre
        search_url = f"https://api.jikan.moe/v4/anime?q={nombre}&limit=1"
        search_response = requests.get(search_url)
        search_data = search_response.json()

        if not search_data["data"]:
            await ctx.send("No se ha encontrado el anime.")
            return

        anime = search_data["data"][0]
        mal_id = anime["mal_id"]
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

        # Crear un embed para mostrar la información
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

        # Enviar el embed al canal
        await ctx.send(embed=embed)

    except Exception as e:
        await ctx.send("Ocurrió un error al obtener la información del anime.")
        print("Error:", e)


@anime.error
async def error_typer(ctx, error):
    if isinstance(error, commands.errors.MissingRequiredArgument):
        await ctx.send("Tienes que pasarme un anime.")

@bot.command()
async def random(ctx):
    try:
        # Mensaje de espera mientras se procesa la solicitud
        await ctx.send("Buscando un anime aleatorio para ti...")
        
        # Primero obtenemos un página aleatoria de resultados (hay miles)
        random_page = random.randint(1, 100)
        
        # Obtenemos una lista de animes de esa página
        search_url = f"https://api.jikan.moe/v4/anime?page={random_page}&limit=25"
        search_response = requests.get(search_url)
        search_data = search_response.json()
        
        if not search_data["data"]:
            await ctx.send("No se pudieron encontrar animes. Inténtalo de nuevo.")
            return
        
        # Seleccionamos un anime aleatorio de los resultados
        anime = random.choice(search_data["data"])
        
        mal_id = anime["mal_id"]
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
        
        # Crear un embed para mostrar la información
        embed = discord.Embed(
            title=f"✨ Recomendación aleatoria: {title}",
            url=url,
            description=synopsis,
            color=discord.Color.gold()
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
        
        # Enviar el embed al canal
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send("Ocurrió un error al obtener la recomendación de anime.")
        print("Error:", e)
        
@bot.event
async def on_ready():
    print(f"Estamos dentro! {bot.user}")

webserver.keep_alive()
bot.run(DISCORD_TOKEN)