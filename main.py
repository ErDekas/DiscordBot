import discord
from discord.ext import commands
import asyncio
import requests
import os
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
        
        
recomendacion_tarea_iniciada = False
@bot.event
async def on_ready():
    global recomendacion_tarea_iniciada
    print(f"Estamos dentro! {bot.user}")
    if not recomendacion_tarea_iniciada:
        bot.loop.create_task(recomendar_anime_periodicamente())
        recomendacion_tarea_iniciada = True

async def recomendar_anime_periodicamente():
    await bot.wait_until_ready()
    # Buscar el primer canal de texto válido donde el bot pueda enviar mensajes
    canal = None
    for guild in bot.guilds:
        for channel in guild.text_channels:
            if channel.permissions_for(guild.me).send_messages:
                canal = channel
                break
            if canal:
                break
    while not bot.is_closed():
        try:
            # Obtener un anime aleatorio
            random_url = "https://api.jikan.moe/v4/random/anime"
            response = requests.get(random_url)
            data = response.json()

            anime = data["data"]
            title = anime["title"]
            url = anime["url"]
            image_url = anime["images"]["jpg"]["large_image_url"]
            synopsis = anime.get("synopsis", "No disponible.")
            title_english = anime.get("title_english", "N/A")
            title_japanese = anime.get("title_japanese", "N/A")
            score = anime.get("score", "N/A")
            year = anime.get("year", "N/A")
            genres = ", ".join([genre["name"] for genre in anime["genres"]]) if anime["genres"] else "N/A"

            embed = discord.Embed(
                title=f"🎲 Recomendación del día: {title}",
                url=url,
                description=synopsis,
                color=discord.Color.orange()
            )
            embed.set_thumbnail(url=image_url)
            embed.add_field(name="Título en inglés", value=title_english, inline=False)
            embed.add_field(name="Título en japonés", value=title_japanese, inline=False)
            embed.add_field(name="Puntuación", value=score, inline=True)
            embed.add_field(name="Año", value=year, inline=True)
            embed.add_field(name="Géneros", value=genres, inline=False)

            if canal:
                await canal.send(embed=embed)
            else:
                print("❌ No se encontró el canal para enviar la recomendación.")

        except Exception as e:
            print("Error en la tarea de recomendación:", e)

        await asyncio.sleep(86400)  # 24 horas en segundos
webserver.keep_alive()
bot.run(DISCORD_TOKEN)