# Discord Dithering Bot Setup Guide

This guide will help you set up and run the Discord dithering bot.

## Prerequisites

- Python 3.8 or higher
- A Discord account
- Administrator access to a Discord server (to invite the bot)

## Step 1: Create a Discord Bot

1. **Go to Discord Developer Portal**
   - Visit: https://discord.com/developers/applications
   - Log in with your Discord account

2. **Create New Application**
   - Click "New Application"
   - Give it a name (e.g., "Dithering Bot")
   - Click "Create"

3. **Create Bot User**
   - Go to the "Bot" tab in the left sidebar
   - Click "Add Bot"
   - Confirm by clicking "Yes, do it!"

4. **Configure Bot Settings**
   - Under "Privileged Gateway Intents", enable:
     - ✅ MESSAGE CONTENT INTENT (required for the bot to work)
   - Save changes

5. **Get Bot Token**
   - In the "Bot" tab, find the "TOKEN" section
   - Click "Reset Token" (if first time) or "Copy"
   - **⚠️ Keep this token secret! Never share it publicly.**

## Step 2: Invite Bot to Your Server

1. **Generate Invite Link**
   - Go to the "OAuth2" → "URL Generator" tab
   - Under "SCOPES", select:
     - ✅ `bot`
     - ✅ `applications.commands`
   - Under "BOT PERMISSIONS", select:
     - ✅ Send Messages
     - ✅ Attach Files
     - ✅ Embed Links
     - ✅ Use Slash Commands

2. **Copy and Use Link**
   - Copy the generated URL at the bottom
   - Paste it in your browser
   - Select your server
   - Click "Authorize"

## Step 3: Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

## Step 4: Configure Bot Token

1. **Create Environment File**
   ```bash
   cp .env.example .env
   ```

2. **Add Your Bot Token**
   - Open `.env` file in a text editor
   - Replace `your_bot_token_here` with your actual bot token
   ```
   DISCORD_BOT_TOKEN=your_actual_bot_token_here
   ```
   - Save the file

## Step 5: Run the Bot

```bash
# Make bot executable (optional)
chmod +x bot.py

# Run the bot
python bot.py
```

You should see:
```
Starting Discord Dithering Bot...
------------------------------------------------------------
✓ Logged in as YourBot#1234 (ID: 123456789012345678)
✓ Connected to 1 server(s)
✓ Synced 3 command(s)
Bot is ready!
------------------------------------------------------------
```

## Using the Bot

### Available Slash Commands

#### `/dither`
Dither an image using various algorithms.

**Parameters:**
- `image` (required): The image file to dither
- `method` (required): Choose from:
  - Floyd-Steinberg (High Quality)
  - Atkinson (Retro Mac)
  - Ordered (Halftone)
  - Random (Grainy)
  - Threshold (Simple)
- `matrix_size` (optional): For ordered dithering - 2x2, 4x4, or 8x8
- `threshold` (optional): For threshold method - value between 0-255

**Example Usage:**
1. Type `/dither` in any channel
2. Upload your image
3. Select dithering method
4. Click "Send"
5. Wait for the bot to process and return your dithered image!

#### `/dither_info`
Get information about all available dithering algorithms.

#### `/ping`
Check if the bot is online and responsive.

## Example Workflows

### High-Quality Photo Dithering
```
/dither
  image: [your photo]
  method: Floyd-Steinberg (High Quality)
```

### Retro Mac Look
```
/dither
  image: [your image]
  method: Atkinson (Retro Mac)
```

### Newspaper Halftone Effect
```
/dither
  image: [your image]
  method: Ordered (Halftone)
  matrix_size: 4x4 (Medium)
```

### Custom Threshold
```
/dither
  image: [your image]
  method: Threshold (Simple)
  threshold: 128
```

## Troubleshooting

### Bot doesn't respond to commands
- Make sure the bot has been invited with the correct permissions
- Check that MESSAGE CONTENT INTENT is enabled in the Developer Portal
- Verify the bot is online (green status)
- Wait a few minutes for slash commands to sync

### "Invalid bot token" error
- Double-check your token in the `.env` file
- Make sure there are no extra spaces or quotes
- Generate a new token if needed (Reset Token in Developer Portal)

### Commands not showing up
- Slash commands can take up to 1 hour to sync globally
- Try kicking and re-inviting the bot
- Use the invite link with `applications.commands` scope

### Image processing errors
- Ensure the uploaded file is a valid image (JPG, PNG, etc.)
- Check file size is under 10MB
- Image must be attached, not linked

## Running in Production

### Using a Process Manager (PM2)

```bash
# Install PM2
npm install -g pm2

# Start bot
pm2 start bot.py --name dithering-bot --interpreter python3

# View logs
pm2 logs dithering-bot

# Stop bot
pm2 stop dithering-bot

# Restart bot
pm2 restart dithering-bot
```

### Using systemd (Linux)

Create `/etc/systemd/system/dithering-bot.service`:

```ini
[Unit]
Description=Discord Dithering Bot
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/dethering
Environment=PATH=/usr/bin:/usr/local/bin
ExecStart=/usr/bin/python3 bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable dithering-bot
sudo systemctl start dithering-bot
sudo systemctl status dithering-bot
```

## Security Best Practices

- ✅ Never commit `.env` file to git
- ✅ Keep your bot token secret
- ✅ Use environment variables for sensitive data
- ✅ Regenerate token if accidentally exposed
- ✅ Only grant necessary permissions to the bot

## Bot Permissions Summary

Minimum required permissions:
- Send Messages
- Attach Files
- Embed Links
- Use Slash Commands

## Support

If you encounter issues:
1. Check the console output for error messages
2. Verify all dependencies are installed
3. Ensure bot token is correct
4. Check Discord API status: https://discordstatus.com
5. Review Discord.py documentation: https://discordpy.readthedocs.io/

## Additional Resources

- [Discord Developer Portal](https://discord.com/developers/docs)
- [Discord.py Documentation](https://discordpy.readthedocs.io/)
- [Discord.py Examples](https://github.com/Rapptz/discord.py/tree/master/examples)

Happy dithering! 🎨
