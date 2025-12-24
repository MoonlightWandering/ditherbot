# Image Dithering Tool

A Python script to apply various dithering algorithms to images, creating retro, halftone, or artistic effects.

**Now includes a Discord bot with slash commands!** 🤖

## Features

- **5 Dithering Algorithms**:
  - **Floyd-Steinberg**: High-quality error diffusion dithering
  - **Atkinson**: Error diffusion with reduced error spread (popular in early Mac computers)
  - **Ordered (Bayer)**: Pattern-based dithering with configurable matrix sizes
  - **Random**: Random threshold dithering for a noisy effect
  - **Threshold**: Simple binary thresholding

- **Flexible Options**: Configure matrix sizes, thresholds, and output formats
- **Command-line Interface**: Easy to use with helpful examples
- **Batch Processing**: Process entire directories of images
- **Discord Bot**: Use dithering directly in Discord with slash commands! 🎮
- **Multiple Format Support**: Works with any image format supported by PIL/Pillow

## Discord Bot

Run dithering commands directly in Discord! Upload an image and apply any dithering algorithm with a simple slash command.

### Quick Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure bot token
cp .env.example .env
# Edit .env and add your Discord bot token

# Run the bot
python bot.py
```

**For detailed setup instructions**, see [BOT_SETUP.md](BOT_SETUP.md)

### Bot Commands

- `/dither` - Dither an image with your choice of algorithm
- `/dither_info` - Learn about different dithering methods
- `/ping` - Check bot status

## Command-Line Usage

## Installation (Command-Line Tools)

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
# Floyd-Steinberg dithering (default, highest quality)
python dither.py input.jpg output.png

# Or make it executable
chmod +x dither.py
./dither.py input.jpg output.png
```

### Different Dithering Methods

```bash
# Atkinson dithering (reduced error spread)
python dither.py input.jpg output.png -m atkinson

# Ordered (Bayer) dithering with 4x4 matrix
python dither.py input.jpg output.png -m ordered --matrix-size 4

# Random dithering
python dither.py input.jpg output.png -m random

# Simple threshold at value 128
python dither.py input.jpg output.png -m threshold --threshold 128
```

### Options

```
positional arguments:
  input                 Input image path
  output                Output image path

optional arguments:
  -h, --help            Show help message
  -m, --method          Dithering method: floyd-steinberg, atkinson, ordered, random, threshold
  --matrix-size         Bayer matrix size for ordered dithering: 2, 4, or 8 (default: 8)
  --threshold           Threshold value for simple thresholding, 0-255 (default: 127)
```

## Algorithm Descriptions

### Floyd-Steinberg Dithering
The most popular error diffusion algorithm. It distributes quantization error to neighboring pixels in a specific pattern, producing high-quality results with minimal visual artifacts.

### Atkinson Dithering
Developed by Bill Atkinson for the original Macintosh. It diffuses less error than Floyd-Steinberg, creating a lighter, more artistic look.

### Ordered (Bayer) Dithering
Uses a threshold matrix (Bayer matrix) to determine pixel values. Creates a distinctive crosshatch pattern. Matrix sizes:
- 2x2: Very coarse, visible pattern
- 4x4: Medium pattern
- 8x8: Fine pattern (default)

### Random Dithering
Each pixel is compared against a random threshold. Creates a noisy, grainy effect.

### Simple Threshold
Binary thresholding without dithering. All pixels above the threshold become white, below become black.

## Examples

### Convert a photo to retro Mac-style dithering
```bash
python dither.py photo.jpg retro_mac.png -m atkinson
```

### Create a newspaper halftone effect
```bash
python dither.py image.jpg halftone.png -m ordered --matrix-size 4
```

### High-quality black and white conversion
```bash
python dither.py color_photo.jpg bw_photo.png -m floyd-steinberg
```

## Output Format

The script automatically converts images to grayscale before dithering. You can save the output in any format supported by Pillow (PNG, JPEG, BMP, TIFF, etc.).

## Tips

- **PNG format** is recommended for output to avoid compression artifacts
- **Floyd-Steinberg** usually produces the best results for photographs
- **Ordered dithering** works well for geometric or high-contrast images
- **Atkinson** creates a lighter, more artistic effect
- Experiment with different methods to find the look you want!

## License

Free to use and modify.
