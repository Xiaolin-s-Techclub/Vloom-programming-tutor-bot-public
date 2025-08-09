# AI Coding Teacher Discord Bot 🤖

*Translated from the original Japanese README*

A Discord bot that teaches Python and Flutter development using OpenAI API, providing an interactive learning experience for beginners.

## Features

- Interactive learning sessions about Python and Flutter concepts
- Practical code examples with detailed explanations
- Quiz questions to test your understanding
- Beginner-friendly explanations and analogies
- Daily question limit system (15 questions per day)
- Works in both server channels and DMs (Direct Messages)

## Technologies Used
- Python 3.10
- discord.py
- OpenAI API

## How to Use

### In Server Channels
To ask the bot a question, simply mention the bot (@) and ask your question:

- `@bot Tell me about Python variables`
- `@bot What are Flutter widgets?`
- `@bot Explain how to use Python for loops`

### In Direct Messages
You can also ask questions in private conversation with the bot. In DMs, mentioning is not required:

- `Tell me about Python variables`
- `What are Flutter widgets?`
- `Explain how to use Python for loops`

## Question Limit System

- Each user can ask up to 15 questions per day
- Question count resets daily
- After asking 15+ questions, you can send "質問枠を増やして" to request additional question slots
- Additional requests require admin approval
- Once approved, you get 15 more questions

## Setup

1. Clone this repository
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file based on `.env.example` and fill in your credentials:
   - `DISCORD_TOKEN`: Your Discord bot token
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `ADMIN_CHANNEL_ID`: Admin channel ID for question limit approvals
   - `ADMIN_USER_ID`: Admin user ID for question limit approvals

4. Run the bot:
   ```bash
   python bot.py
   ```

## Getting Required Tokens

### Discord Bot Token
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to "Bot" section
4. Click "Add Bot"
5. Copy the token and paste it in your `.env` file

### OpenAI API Key
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key and paste it in your `.env` file

### Discord User ID (for admin)
1. Enable "Developer Mode" in Discord settings
2. Right-click on your username
3. Select "Copy ID"
4. Paste the copied ID in your `.env` file as `ADMIN_USER_ID`

## Inviting the Bot to Your Server

1. Open your application in Discord Developer Portal
2. Go to OAuth2 > URL Generator
3. Select the following scopes:
   - `bot`
   - `applications.commands`
4. Select the following bot permissions:
   - Send Messages
   - Read Message History
   - Embed Links
   - Attach Files
   - Send Messages in DMs (for Direct Message functionality)
5. Copy the generated URL and open it in your browser
6. Select your server and authorize the bot

## Notes

- The bot only responds to programming-related questions
- Questions should be asked in Japanese
- Responses are provided in Japanese
- There's a daily limit of 15 questions
- Question count is shared between server and DM interactions

## Contributing

Issues and feature requests are welcome!

## License

This project is open source and available under the [MIT License](LICENSE).