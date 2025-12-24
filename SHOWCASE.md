# Image Dithering - Results Showcase

This document demonstrates the different dithering algorithms available in the dithering script.

## Algorithm Comparison

All images below were processed from the same source image using different dithering methods.

### Original Image
![Original test image](/Users/lonely/personalprojects/dethering/test_image.png)

---

### Floyd-Steinberg Dithering
**Error diffusion algorithm - highest quality**

Floyd-Steinberg is the most popular dithering algorithm. It distributes quantization errors to neighboring pixels, creating smooth gradients and detailed output.

![Floyd-Steinberg dithered result](/Users/lonely/personalprojects/dethering/output_floyd_steinberg.png)

**Command:**
```bash
python dither.py test_image.png output_floyd_steinberg.png -m floyd-steinberg
```

---

### Atkinson Dithering
**Reduced error diffusion - artistic retro look**

Developed for the original Macintosh by Bill Atkinson. Diffuses less error than Floyd-Steinberg, creating a lighter, more artistic appearance reminiscent of classic Mac graphics.

![Atkinson dithered result](/Users/lonely/personalprojects/dethering/output_atkinson.png)

**Command:**
```bash
python dither.py test_image.png output_atkinson.png -m atkinson
```

---

### Ordered (Bayer) Dithering
**Pattern-based dithering - halftone effect**

Uses an 8×8 Bayer matrix to create a regular crosshatch pattern. Great for creating newspaper-style halftone effects.

![Ordered dithering result](/Users/lonely/personalprojects/dethering/output_ordered.png)

**Command:**
```bash
python dither.py test_image.png output_ordered.png -m ordered --matrix-size 8
```

---

### Random Dithering
**Noisy threshold - grainy texture**

Each pixel is compared against a random threshold, creating a noisy, film-grain-like effect.

![Random dithering result](/Users/lonely/personalprojects/dethering/output_random.png)

**Command:**
```bash
python dither.py test_image.png output_random.png -m random
```

---

## File Size Comparison

Different algorithms produce different file sizes due to varying levels of noise and patterns:

- **Original**: 719 KB
- **Floyd-Steinberg**: 108 KB (High detail, smooth gradients)
- **Atkinson**: 106 KB (Lighter, similar to Floyd-Steinberg)
- **Ordered**: 31 KB (Regular pattern, highly compressible)
- **Random**: 142 KB (High noise, least compressible)

## Which Algorithm to Use?

| Use Case | Recommended Algorithm | Why |
|----------|----------------------|-----|
| Photographs | Floyd-Steinberg | Best quality, smooth gradients |
| Retro/Vintage look | Atkinson | Classic Macintosh aesthetic |
| Halftone/Print effect | Ordered (Bayer) | Regular pattern like newspaper print |
| Artistic/Textured | Random | Unique grainy appearance |
| Simple conversion | Threshold | Fast, no dithering artifacts |

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the script:**
   ```bash
   python dither.py your_image.jpg output.png
   ```

3. **Try different methods:**
   ```bash
   python dither.py your_image.jpg output.png -m atkinson
   ```

## Advanced Usage

### Different Bayer Matrix Sizes
```bash
# Coarse crosshatch (2×2 matrix)
python dither.py input.jpg output.png -m ordered --matrix-size 2

# Medium crosshatch (4×4 matrix)
python dither.py input.jpg output.png -m ordered --matrix-size 4

# Fine crosshatch (8×8 matrix, default)
python dither.py input.jpg output.png -m ordered --matrix-size 8
```

### Custom Threshold
```bash
# Darker result (lower threshold)
python dither.py input.jpg output.png -m threshold --threshold 100

# Lighter result (higher threshold)
python dither.py input.jpg output.png -m threshold --threshold 150
```

Happy dithering! 🎨
