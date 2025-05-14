import discord
from discord.ext import commands, tasks
import requests
import os
import random
import datetime
import webserver

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
# Canal para enviar la recomendación diaria (puedes cambiarlo por el ID de tu canal)
DAILY_RECOMMENDATION_CHANNEL_ID = int(os.getenv("DAILY_CHANNEL_ID", "0"))

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='/', intents=intents)

async def get_random_anime():
    """Obtiene un anime aleatorio de la API de Jikan"""
    # Obtener una página aleatoria de 1 a 20 (para tener variedad)
    page = random.randint(1, 20)
    
    # Obtener una lista de animes populares
    url = f"https://api.jikan.moe/v4/top/anime?page={page}"
    response = requests.get(url)
    data = response.json()
    
    if not data.get("data"):
        return None
    
    # Seleccionar un anime aleatorio de la lista
    anime = random.choice(data["data"])
    return anime

async def create_anime_embed(anime):
    """Crea un embed con la información del anime"""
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
    
    return embed

@bot.command()
async def anime(ctx, *, nombre: str):
    """Busca un anime por nombre y muestra su información"""
    try:
        # Realizar la búsqueda del anime por nombre
        search_url = f"https://api.jikan.moe/v4/anime?q={nombre}&limit=1"
        search_response = requests.get(search_url)
        search_data = search_response.json()

        if not search_data["data"]:
            await ctx.send("No se ha encontrado el anime.")
            return

        anime = search_data["data"][0]
        embed = await create_anime_embed(anime)

        # Enviar el embed al canal
        await ctx.send(embed=embed)
        
        # Borrar el mensaje del usuario
        await ctx.message.delete()

    except Exception as e:
        await ctx.send("Ocurrió un error al obtener la información del anime.")
        print("Error:", e)

@bot.command()
async def random_anime(ctx):
    """Recomienda un anime aleatorio"""
    try:
        await ctx.send("Buscando un anime aleatorio para ti...")
        
        # Obtener un anime aleatorio
        anime = await get_random_anime()
        
        if not anime:
            await ctx.send("No se pudo obtener un anime aleatorio.")
            return
        
        embed = await create_anime_embed(anime)
        embed.set_author(name="Recomendación Aleatoria")
        
        # Enviar el embed al canal
        await ctx.send(embed=embed)
        
        # Borrar el mensaje del usuario
        await ctx.message.delete()
        
    except Exception as e:
        await ctx.send("Ocurrió un error al obtener la recomendación aleatoria.")
        print("Error:", e)

@tasks.loop(hours=24)
async def daily_recommendation():
    """Envía una recomendación diaria de anime"""
    # Verificar si el canal está configurado
    if DAILY_RECOMMENDATION_CHANNEL_ID == 0:
        print("Canal de recomendación diaria no configurado.")
        return
    
    channel = bot.get_channel(DAILY_RECOMMENDATION_CHANNEL_ID)
    if not channel:
        print(f"No se encontró el canal con ID {DAILY_RECOMMENDATION_CHANNEL_ID}")
        return
    
    try:
        # Obtener un anime aleatorio
        anime = await get_random_anime()
        
        if not anime:
            await channel.send("No se pudo obtener la recomendación diaria.")
            return
        
        embed = await create_anime_embed(anime)
        
        # Añadir información de que es una recomendación diaria
        current_date = datetime.datetime.now().strftime("%d/%m/%Y")
        embed.set_author(name=f"Recomendación del día - {current_date}")
        
        # Enviar el embed al canal
        await channel.send("¡Aquí está la recomendación diaria de anime!", embed=embed)
        
    except Exception as e:
        await channel.send("Ocurrió un error al obtener la recomendación diaria.")
        print("Error en la recomendación diaria:", e)

@daily_recommendation.before_loop
async def before_daily_recommendation():
    """Espera a que el bot esté listo antes de iniciar la tarea diaria"""
    await bot.wait_until_ready()
    
    # Configurar la tarea para que se ejecute a una hora específica del día (por ejemplo, a las 12:00)
    now = datetime.datetime.now()
    next_run = now.replace(hour=12, minute=0, second=0)
    
    # Si ya pasó la hora de hoy, programar para mañana
    if now > next_run:
        next_run = next_run + datetime.timedelta(days=1)
    
    # Esperar hasta la hora programada
    await discord.utils.sleep_until(next_run)

@anime.error
async def anime_error(ctx, error):
    if isinstance(error, commands.errors.MissingRequiredArgument):
        await ctx.send("Tienes que pasarme un anime.")

@bot.event
async def on_ready():
    print(f"Estamos dentro! {bot.user}")
    # Iniciar la tarea de recomendación diaria
    daily_recommendation.start()

webserver.keep_alive()
bot.run(DISCORD_TOKEN)