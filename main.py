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
async def random_anime(ctx):
    try:
        await ctx.send("🎲 Buscando un anime aleatorio para ti...")

        timeout = 10  # segundos
        search_url = "https://api.jikan.moe/v4/random/anime?type=tv"

        response = requests.get(search_url, timeout=timeout)
        data = response.json()

        if "data" not in data:
            await ctx.send("No se pudo obtener un anime. Intenta nuevamente.")
            return

        anime = data["data"]

        # Extraer datos de forma segura
        mal_id = anime.get("mal_id", "N/A")
        url = anime.get("url", "https://myanimelist.net")

        image_url = "https://cdn.myanimelist.net/images/anime/13/17405.jpg"  # Imagen por defecto
        if "images" in anime and "jpg" in anime["images"] and "large_image_url" in anime["images"]["jpg"]:
            image_url = anime["images"]["jpg"]["large_image_url"]

        title = anime.get("title", "Título no disponible")
        title_english = anime.get("title_english", "N/A")
        title_japanese = anime.get("title_japanese", "N/A")
        score = anime.get("score", "N/A")
        scored_by = anime.get("scored_by", "N/A")
        rank = anime.get("rank", "N/A")
        popularity = anime.get("popularity", "N/A")
        members = anime.get("members", "N/A")
        favorites = anime.get("favorites", "N/A")
        synopsis = anime.get("synopsis", "No disponible.")
        if synopsis and len(synopsis) > 2000:
            synopsis = synopsis[:1997] + "..."

        year = anime.get("year", "N/A")
        genres = "N/A"
        if "genres" in anime and anime["genres"]:
            genres = ", ".join([genre.get("name", "") for genre in anime["genres"]])

        status = anime.get("status", "N/A")

        # Crear y enviar embed
        embed = discord.Embed(
            title=f"✨ Recomendación aleatoria: {title}",
            url=url,
            description=synopsis[:2048] if synopsis else "No disponible",
            color=discord.Color.gold()
        )

        if image_url and image_url != "N/A":
            embed.set_thumbnail(url=image_url)

        if title_english and title_english != "N/A":
            embed.add_field(name="Título en inglés", value=title_english, inline=False)
        if title_japanese and title_japanese != "N/A":
            embed.add_field(name="Título en japonés", value=title_japanese, inline=False)

        embed.add_field(name="Puntuación", value=str(score), inline=True)
        embed.add_field(name="Número de votos", value=f"{scored_by:,}" if isinstance(scored_by, (int, float)) else scored_by, inline=True)
        embed.add_field(name="Rango", value=f"#{rank}" if isinstance(rank, (int, float)) else rank, inline=True)
        embed.add_field(name="Popularidad", value=f"#{popularity}" if isinstance(popularity, (int, float)) else popularity, inline=True)

        if isinstance(members, (int, float)):
            members = f"{members:,}"
        if isinstance(favorites, (int, float)):
            favorites = f"{favorites:,}"

        embed.add_field(name="Miembros", value=members, inline=True)
        embed.add_field(name="Favoritos", value=favorites, inline=True)
        embed.add_field(name="Año", value=year, inline=True)
        embed.add_field(name="Géneros", value=genres, inline=False)
        embed.add_field(name="Estado", value=status, inline=False)

        await ctx.send(embed=embed)

    except requests.exceptions.Timeout:
        await ctx.send("⏱️ La API de Jikan está tardando demasiado en responder. Intenta más tarde.")
    except requests.exceptions.RequestException as e:
        await ctx.send("🌐 Error al conectar con la API de Jikan.")
        print(f"Error de conexión: {e}")
    except Exception as e:
        await ctx.send("❌ Ocurrió un error inesperado.")
        print(f"Error detallado: {type(e).__name__}: {e}")

@bot.event
async def on_ready():
    print(f"Estamos dentro! {bot.user}")

webserver.keep_alive()
bot.run(DISCORD_TOKEN)