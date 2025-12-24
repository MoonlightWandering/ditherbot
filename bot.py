#!/usr/bin/env python3
"""
Discord Dithering Bot
A Discord bot that provides slash commands to dither images using various algorithms.
"""

import os
import io
import asyncio
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands
import numpy as np
from PIL import Image
from dotenv import load_dotenv

# Import dithering functions from our dither module
from dither import (
    floyd_steinberg_dither,
    atkinson_dither,
    ordered_dither,
    random_dither,
    simple_threshold
)

# Load environment variables
load_dotenv()

# Bot configuration
TOKEN = os.getenv('DISCORD_BOT_TOKEN')
if not TOKEN:
    raise ValueError("DISCORD_BOT_TOKEN not found in environment variables. Please set it in .env file")

# Create bot instance with intents
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)


class DitherMethod:
    """Enum-like class for dithering methods"""
    FLOYD_STEINBERG = "floyd-steinberg"
    ATKINSON = "atkinson"
    ORDERED = "ordered"
    RANDOM = "random"
    THRESHOLD = "threshold"


async def process_image_dithering(image_data: bytes, method: str, matrix_size: int = 8, threshold: int = 127) -> bytes:
    """
    Process image dithering in an async-safe way.
    
    Args:
        image_data: Raw image bytes
        method: Dithering method to use
        matrix_size: Bayer matrix size for ordered dithering
        threshold: Threshold value for simple thresholding
    
    Returns:
        Processed image bytes
    """
    # Run CPU-intensive operations in executor to avoid blocking
    loop = asyncio.get_event_loop()
    
    def process():
        # Open image from bytes
        img = Image.open(io.BytesIO(image_data))
        
        # Convert to grayscale if not already
        if img.mode != 'L':
            img = img.convert('L')
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Apply dithering algorithm
        if method == DitherMethod.FLOYD_STEINBERG:
            dithered = floyd_steinberg_dither(img_array)
        elif method == DitherMethod.ATKINSON:
            dithered = atkinson_dither(img_array)
        elif method == DitherMethod.ORDERED:
            dithered = ordered_dither(img_array, matrix_size)
        elif method == DitherMethod.RANDOM:
            dithered = random_dither(img_array)
        elif method == DitherMethod.THRESHOLD:
            dithered = simple_threshold(img_array, threshold)
        else:
            raise ValueError(f"Unknown dithering method: {method}")
        
        # Convert back to PIL Image
        result_img = Image.fromarray(dithered)
        
        # Save to bytes
        output_bytes = io.BytesIO()
        result_img.save(output_bytes, format='PNG')
        output_bytes.seek(0)
        
        return output_bytes.getvalue()
    
    return await loop.run_in_executor(None, process)


@bot.event
async def on_ready():
    """Called when the bot is ready"""
    print(f'✓ Logged in as {bot.user} (ID: {bot.user.id})')
    print(f'✓ Connected to {len(bot.guilds)} server(s)')
    
    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f'✓ Synced {len(synced)} command(s)')
    except Exception as e:
        print(f'✗ Failed to sync commands: {e}')
    
    print('Bot is ready!')
    print('-' * 60)


@bot.tree.command(name="dither", description="Dither an image using various algorithms")
@app_commands.describe(
    image="The image to dither",
    method="Dithering algorithm to use",
    matrix_size="Bayer matrix size for ordered dithering (2, 4, or 8)",
    threshold="Threshold value for simple thresholding (0-255)"
)
@app_commands.choices(method=[
    app_commands.Choice(name="Floyd-Steinberg (High Quality)", value=DitherMethod.FLOYD_STEINBERG),
    app_commands.Choice(name="Atkinson (Retro Mac)", value=DitherMethod.ATKINSON),
    app_commands.Choice(name="Ordered (Halftone)", value=DitherMethod.ORDERED),
    app_commands.Choice(name="Random (Grainy)", value=DitherMethod.RANDOM),
    app_commands.Choice(name="Threshold (Simple)", value=DitherMethod.THRESHOLD),
])
@app_commands.choices(matrix_size=[
    app_commands.Choice(name="2x2 (Coarse)", value=2),
    app_commands.Choice(name="4x4 (Medium)", value=4),
    app_commands.Choice(name="8x8 (Fine)", value=8),
])
async def dither_command(
    interaction: discord.Interaction,
    image: discord.Attachment,
    method: app_commands.Choice[str],
    matrix_size: app_commands.Choice[int] = None,
    threshold: int = 127
):
    """Slash command to dither an image"""
    
    # Defer the response since processing might take time
    await interaction.response.defer(thinking=True)
    
    try:
        # Validate image
        if not image.content_type or not image.content_type.startswith('image/'):
            await interaction.followup.send("❌ Please upload a valid image file!")
            return
        
        # Check file size (Discord limit is 25MB for bots, but let's be conservative)
        if image.size > 10 * 1024 * 1024:  # 10MB
            await interaction.followup.send("❌ Image is too large! Please upload an image smaller than 10MB.")
            return
        
        # Download image
        image_data = await image.read()
        
        # Get matrix size value (default to 8 if not specified)
        matrix_size_value = matrix_size.value if matrix_size else 8
        
        # Validate threshold
        if threshold < 0 or threshold > 255:
            await interaction.followup.send("❌ Threshold must be between 0 and 255!")
            return
        
        # Process the image
        dithered_data = await process_image_dithering(
            image_data,
            method.value,
            matrix_size_value,
            threshold
        )
        
        # Create file from processed image
        filename = f"dithered_{Path(image.filename).stem}.png"
        file = discord.File(io.BytesIO(dithered_data), filename=filename)
        
        # Create embed for response
        embed = discord.Embed(
            title="🎨 Image Dithered Successfully!",
            color=discord.Color.green()
        )
        embed.add_field(name="Method", value=method.name, inline=True)
        embed.add_field(name="Original Size", value=f"{image.size / 1024:.1f} KB", inline=True)
        embed.add_field(name="Output Size", value=f"{len(dithered_data) / 1024:.1f} KB", inline=True)
        
        if method.value == DitherMethod.ORDERED:
            embed.add_field(name="Matrix Size", value=f"{matrix_size_value}x{matrix_size_value}", inline=True)
        elif method.value == DitherMethod.THRESHOLD:
            embed.add_field(name="Threshold", value=str(threshold), inline=True)
        
        embed.set_footer(text=f"Requested by {interaction.user.display_name}")
        embed.set_image(url=f"attachment://{filename}")
        
        # Send response
        await interaction.followup.send(embed=embed, file=file)
        
    except Exception as e:
        error_embed = discord.Embed(
            title="❌ Error Processing Image",
            description=f"An error occurred: {str(e)}",
            color=discord.Color.red()
        )
        await interaction.followup.send(embed=error_embed)
        print(f"Error in dither command: {e}")


@bot.tree.command(name="dither_info", description="Get information about dithering algorithms")
async def dither_info_command(interaction: discord.Interaction):
    """Provide information about available dithering methods"""
    
    embed = discord.Embed(
        title="🎨 Dithering Algorithms",
        description="Learn about the different dithering methods available!",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="Floyd-Steinberg",
        value="High-quality error diffusion algorithm. Best for photographs and detailed images.",
        inline=False
    )
    
    embed.add_field(
        name="Atkinson",
        value="Classic Macintosh dithering. Creates a lighter, retro aesthetic.",
        inline=False
    )
    
    embed.add_field(
        name="Ordered (Bayer)",
        value="Pattern-based halftone effect. Great for newspaper-style prints. Choose matrix size: 2x2 (coarse), 4x4 (medium), or 8x8 (fine).",
        inline=False
    )
    
    embed.add_field(
        name="Random",
        value="Random threshold dithering. Creates a noisy, film-grain-like texture.",
        inline=False
    )
    
    embed.add_field(
        name="Threshold",
        value="Simple binary conversion. All pixels above threshold become white, below become black. Adjust threshold (0-255) for different results.",
        inline=False
    )
    
    embed.set_footer(text="Use /dither to process your images!")
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="ping", description="Check if the bot is responsive")
async def ping_command(interaction: discord.Interaction):
    """Simple ping command"""
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Bot latency: {latency}ms",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed)


@bot.event
async def on_command_error(ctx, error):
    """Handle command errors"""
    if isinstance(error, commands.CommandNotFound):
        return
    print(f"Error: {error}")


def main():
    """Run the bot"""
    print("Starting Discord Dithering Bot...")
    print("-" * 60)
    
    if not TOKEN:
        print("❌ Error: DISCORD_BOT_TOKEN not found!")
        print("Please create a .env file with your bot token:")
        print("DISCORD_BOT_TOKEN=your_token_here")
        return
    
    try:
        bot.run(TOKEN)
    except discord.LoginFailure:
        print("❌ Error: Invalid bot token!")
        print("Please check your DISCORD_BOT_TOKEN in the .env file")
    except Exception as e:
        print(f"❌ Error starting bot: {e}")


if __name__ == '__main__':
    main()
