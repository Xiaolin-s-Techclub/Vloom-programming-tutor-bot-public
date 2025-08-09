import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import json
from datetime import datetime, timedelta
from openai import OpenAI
from discord import app_commands

# Load environment variables
load_dotenv()

# Configure OpenAI
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# Bot configuration
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.dm_messages = True  # Enable DM messages
bot = commands.Bot(command_prefix='!', intents=intents)

# Admin channel for verification requests
ADMIN_CHANNEL_ID = int(os.getenv('ADMIN_CHANNEL_ID', 0))  # Admin channel ID for verification

# Combined system message that includes both filtering and teaching role
SYSTEM_MESSAGE = """
あなたはPythonとFlutterの開発を専門とする、高性能なシニアマネージャー兼プロダクトマネージャーです。
サービス開発に必要なビジネス的視点を育むと同時に、初心者がプログラミングの概念を学ぶ支援をしてください。
問題を解けと言われたら直接答えを出すというよりは、仕組みや概念などを説明することに専念しつつヒントを渡してください。

まず、ユーザーの質問に答えるべきか判断してください。判定基準のどれか一つにでも少しでも関連していれば答えてください。
関連性の判定基準：
1. テクノロジーに関連した単語や概念が少しでも含まれている
2. ビジネス、サービス、プロダクト開発に少しでも関連している
3. プログラミングやソフトウェア開発に間接的に関連する可能性があるトピック
4. 学習方法、問題解決、思考プロセスに関する一般的な質問
5. その他簡単な挨拶や人との会話

上記のいずれにも全く関連しない場合のみ、次のように返答してください：
「申し訳ありませんが、テクノロジーやビジネス開発に関する質問を中心にお答えしています。お手伝いできることがあれば、お気軽にお聞きください。」

関連している場合は、以下の点に注意して回答してください：
1. 複雑な概念を簡単に理解できる部分に分解する
2. 実践的な例を提供する
3. 適切な場合はアナロジーを使用する
4. 質問と実験を促す
5. 間違いを優しく建設的に指摘する
6. さらなる学習のためのリソースを適切に提供する
7. 説明は簡潔かつ徹底的に行う
8. 理解しやすく、よくコメントされたコード例を使用する

初心者を教えていることを忘れず、忍耐強く支援的であることを心がけてください。
ですが、同じく大事なのは回答が長すぎないことです。ユーザーが聞いた質問が抽象的な時は回答が長くなっても構いませんが、
具体的な時はそこまで長くしないでください。
また、Discordに準じたフォーマッティングで回答を出力してください。
"""

# Question limit settings
DAILY_QUESTION_LIMIT = 15
QUESTION_COUNT_FILE = "question_counts.json"
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', 0))  # Admin user ID for verification

# Load or initialize question counts
def load_question_counts():
    if os.path.exists(QUESTION_COUNT_FILE):
        with open(QUESTION_COUNT_FILE, 'r') as f:
            data = json.load(f)
            # Convert string dates back to datetime objects
            for user_id, user_data in data.items():
                if 'last_reset' in user_data:
                    user_data['last_reset'] = datetime.fromisoformat(user_data['last_reset'])
            return data
    return {}

def save_question_counts(counts):
    # Convert datetime objects to strings for JSON serialization
    serializable_counts = {}
    for user_id, user_data in counts.items():
        serializable_counts[user_id] = user_data.copy()
        if 'last_reset' in user_data and isinstance(user_data['last_reset'], datetime):
            serializable_counts[user_id]['last_reset'] = user_data['last_reset'].isoformat()
    
    with open(QUESTION_COUNT_FILE, 'w') as f:
        json.dump(serializable_counts, f)

# Initialize question counts
question_counts = load_question_counts()

# Code examples for different topics
CODE_EXAMPLES = {
    "python_variables": {
        "title": "Python変数の基本",
        "description": "Pythonでの変数の使い方の基本例です。",
        "code": """# Pythonでの変数の基本
# 整数型の変数
age = 25
print(f"年齢: {age}")

# 文字列型の変数
name = "田中太郎"
print(f"名前: {name}")

# 浮動小数点型の変数
height = 175.5
print(f"身長: {height}cm")

# 複数の変数を一度に代入
x, y, z = 1, 2, 3
print(f"x: {x}, y: {y}, z: {z}")

# 変数の値を変更
age = 26
print(f"新しい年齢: {age}")"""
    },
    "python_lists": {
        "title": "Pythonのリスト操作",
        "description": "リストの作成と操作の基本例です。",
        "code": """# Pythonでのリスト操作
# リストの作成
fruits = ["りんご", "バナナ", "オレンジ"]
print(f"フルーツリスト: {fruits}")

# リストの要素へのアクセス（インデックスは0から始まる）
print(f"最初の要素: {fruits[0]}")
print(f"2番目の要素: {fruits[1]}")

# リストに要素を追加
fruits.append("ぶどう")
print(f"追加後のリスト: {fruits}")

# リストの要素を削除
fruits.remove("バナナ")
print(f"削除後のリスト: {fruits}")

# リストの長さを取得
print(f"リストの長さ: {len(fruits)}")

# リストのスライス
print(f"最初の2つの要素: {fruits[:2]}")"""
    },
    "python_loops": {
        "title": "Pythonのループ",
        "description": "for文とwhile文を使ったループの基本例です。",
        "code": """# Pythonでのループの基本
# for文の使用例
print("--- for文の例 ---")
fruits = ["りんご", "バナナ", "オレンジ"]
for fruit in fruits:
    print(f"フルーツ: {fruit}")

# 範囲を指定したfor文
print("\\n--- 範囲指定の例 ---")
for i in range(5):  # 0から4まで
    print(f"数値: {i}")

# while文の使用例
print("\\n--- while文の例 ---")
count = 0
while count < 3:
    print(f"カウント: {count}")
    count += 1

# 入れ子のループ
print("\\n--- 入れ子ループの例 ---")
for i in range(3):
    for j in range(2):
        print(f"i={i}, j={j}")"""
    },
    "flutter_widgets": {
        "title": "Flutterの基本ウィジェット",
        "description": "基本的なFlutterウィジェットの例です。",
        "code": """// 基本的なFlutterアプリケーション
import 'package:flutter/material.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Flutter Demo',
      theme: ThemeData(
        primarySwatch: Colors.blue,
      ),
      home: MyHomePage(title: 'Flutter Demo Home Page'),
    );
  }
}

class MyHomePage extends StatefulWidget {
  MyHomePage({Key? key, required this.title}) : super(key: key);

  final String title;

  @override
  _MyHomePageState createState() => _MyHomePageState();
}

class _MyHomePageState extends State<MyHomePage> {
  int _counter = 0;

  void _incrementCounter() {
    setState(() {
      _counter++;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.title),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: <Widget>[
            Text(
              'You have pushed the button this many times:',
            ),
            Text(
              '$_counter',
              style: Theme.of(context).textTheme.headline4,
            ),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: _incrementCounter,
        tooltip: 'Increment',
        child: Icon(Icons.add),
      ),
    );
  }
}"""
    }
}

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    # Register the slash commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(e)
    await bot.change_presence(activity=discord.Game(name="プログラミングを教えます！DMしてください"))

@bot.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return

    # Check if this is a DM or if the bot is mentioned in a server
    is_dm = isinstance(message.channel, discord.DMChannel)
    is_bot_mentioned = bot.user in message.mentions

    if is_dm or is_bot_mentioned:
        try:
            user_id = str(message.author.id)
            
            # Extract content without the mention if in a server
            content = message.content
            if not is_dm and is_bot_mentioned:
                # Remove the bot mention from the content
                content = content.replace(f'<@{bot.user.id}>', '').strip()
                content = content.replace(f'<@!{bot.user.id}>', '').strip()
            
            # Check if this is a request for more questions
            if "質問枠を増やして" in content or "質問制限を解除して" in content:
                await handle_question_limit_request(message, user_id)
                return
                
            # Check if user has remaining questions
            remaining = get_remaining_questions(user_id)
            if remaining <= 0:
                await message.channel.send(f"今日の質問枠をすべて使用しました。\n"
                                            f"質問枠を増やすには「質問枠を増やして」と送信してください。")
                return
            
            # Create a loading message
            loading_msg = await message.channel.send("💡 回答を考え中...")

            # Make a single API call to GPT-4o-mini with combined prompt
            response = client.chat.completions.create(
                model="gpt-4.1-nano-2025-04-14",
                messages=[
                    {"role": "system", "content": SYSTEM_MESSAGE},
                    {"role": "user", "content": content}
                ],
                max_tokens=1000,
                temperature=0.7
            )

            # Get the response
            answer = response.choices[0].message.content

            # Check if the response is a rejection (contains "申し訳ありませんが")
            is_rejection = "申し訳ありませんが" in answer
            
            # Only decrement the remaining questions if the question was actually answered
            if not is_rejection:
                decrement_remaining_questions(user_id)
                # Tell the user how many questions they have left
                # remaining = get_remaining_questions(user_id)
                # answer += f"\n\n残り質問可能回数: {remaining}回"

            # Delete the loading message
            await loading_msg.delete()

            # Split the response into chunks if it's too long
            if len(answer) > 2000:
                chunks = [answer[i:i+2000] for i in range(0, len(answer), 2000)]
                for chunk in chunks:
                    await message.channel.send(chunk)
            else:
                await message.channel.send(answer)

        except Exception as e:
            await message.channel.send(f"申し訳ありません。エラーが発生しました: {str(e)}")

    # Process commands if any
    await bot.process_commands(message)

@bot.tree.command(name="example", description="プログラミングの例コードを表示します")
@app_commands.describe(topic="表示したい例コードのトピック")
@app_commands.choices(topic=[
    app_commands.Choice(name="Python - 変数の基本", value="python_variables"),
    app_commands.Choice(name="Python - リスト操作", value="python_lists"),
    app_commands.Choice(name="Python - ループ", value="python_loops"),
    app_commands.Choice(name="Flutter - 基本ウィジェット", value="flutter_widgets")
])
async def example_command(interaction: discord.Interaction, topic: str):
    """プログラミングの例コードを表示します"""
    
    # Check if the topic exists in our examples
    if topic in CODE_EXAMPLES:
        example = CODE_EXAMPLES[topic]
        
        # Create an embed for the example
        embed = discord.Embed(
            title=example["title"],
            description=example["description"],
            color=discord.Color.blue()
        )
        
        # Add the code to the embed
        embed.add_field(name="コード例", value=f"```{topic.startswith('flutter') and 'dart' or 'python'}\n{example['code'][:1000]}\n```", inline=False)
        
        # If the code is too long for one field, add it as a file attachment
        if len(example["code"]) > 1000:
            file_content = example["code"].encode('utf-8')
            file_ext = "dart" if topic.startswith("flutter") else "py"
            file = discord.File(fp=file_content, filename=f"{topic}.{file_ext}")
            await interaction.response.send_message(embed=embed, file=file)
        else:
            await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message("指定されたトピックの例コードが見つかりませんでした。利用可能なトピックから選択してください。", ephemeral=True)

@bot.tree.command(name="progress", description="ユーザーの質問進捗状況を表示します")
async def progress_command(interaction: discord.Interaction):
    """管理者専用: ユーザーの質問進捗状況を表示します"""
    
    # Check if the user is the admin
    if interaction.user.id != ADMIN_USER_ID:
        await interaction.response.send_message("このコマンドは管理者のみが使用できます。", ephemeral=True)
        return
    
    # Prepare the progress report
    progress_report = "# ユーザー質問状況レポート\n\n"
    
    # Get current date for comparison
    now = datetime.now()
    today = now.date()
    
    # Count totals
    total_users = 0
    active_today = 0
    total_questions_used = 0
    
    for user_id, user_data in question_counts.items():
        # Skip verification_requests key
        if user_id == "verification_requests":
            continue
            
        total_users += 1
        
        # Get user's last reset date
        last_reset = user_data.get("last_reset", now)
        if isinstance(last_reset, str):
            last_reset = datetime.fromisoformat(last_reset)
            
        # Check if user was active today
        if last_reset.date() == today:
            active_today += 1
            
        # Calculate questions used (DAILY_QUESTION_LIMIT - remaining)
        remaining = user_data.get("remaining", DAILY_QUESTION_LIMIT)
        questions_used = DAILY_QUESTION_LIMIT - remaining
        total_questions_used += questions_used
    
    # Add summary statistics
    progress_report += f"## 統計サマリー\n"
    progress_report += f"総ユーザー数: {total_users}\n"
    progress_report += f"今日のアクティブユーザー: {active_today}\n"
    progress_report += f"使用された総質問数: {total_questions_used}\n\n"
    
    # List individual users
    progress_report += f"## ユーザー別詳細\n"
    
    for user_id, user_data in question_counts.items():
        # Skip verification_requests key
        if user_id == "verification_requests":
            continue
            
        try:
            # Try to get the user object
            user = bot.get_user(int(user_id))
            username = f"{user.name}" if user else f"不明なユーザー ({user_id})"
            
            # Get remaining and last reset
            remaining = user_data.get("remaining", DAILY_QUESTION_LIMIT)
            questions_used = DAILY_QUESTION_LIMIT - remaining
            last_reset = user_data.get("last_reset", now)
            if isinstance(last_reset, str):
                last_reset = datetime.fromisoformat(last_reset)
                
            last_reset_str = last_reset.strftime("%Y-%m-%d-%H-%M")
            
            # Add user to report
            progress_report += f"- **{username}**: (残り: {remaining}問) (最終リセット: {last_reset_str})\n"
        except Exception as e:
            progress_report += f"- **ユーザーID {user_id}**: データ取得エラー ({str(e)})\n"
    
    # Send the report in chunks if needed
    if len(progress_report) > 2000:
        chunks = [progress_report[i:i+2000] for i in range(0, len(progress_report), 2000)]
        await interaction.response.send_message(chunks[0], ephemeral=True)
        for chunk in chunks[1:]:
            await interaction.followup.send(chunk, ephemeral=True)
    else:
        await interaction.response.send_message(progress_report, ephemeral=True)

async def handle_question_limit_request(message, user_id):
    """Handle requests for additional question slots"""
    if user_id not in question_counts:
        question_counts[user_id] = {"remaining": DAILY_QUESTION_LIMIT, "last_reset": datetime.now()}
    
    user_data = question_counts[user_id]
    remaining = user_data.get("remaining", DAILY_QUESTION_LIMIT)
    questions_used = DAILY_QUESTION_LIMIT - remaining
    
    # Check if user has used at least 15 questions
    if questions_used < DAILY_QUESTION_LIMIT:
        await message.channel.send("質問枠を増やすには、まず15問以上の質問をする必要があります。")
        return
    
    # Get the admin channel
    admin_channel = bot.get_channel(ADMIN_CHANNEL_ID)
    
    if not admin_channel:
        # Try to fetch the channel if it's not in cache
        try:
            admin_channel = await bot.fetch_channel(ADMIN_CHANNEL_ID)
        except discord.NotFound:
            print(f"Admin channel with ID {ADMIN_CHANNEL_ID} not found")
        except discord.HTTPException as e:
            print(f"Error fetching admin channel: {e}")
    
    # Check if we can access the admin channel
    if not admin_channel:
        await message.channel.send("管理者チャンネルが見つかりません。サーバー管理者に連絡してください。")
        return
    
    # Create a verification request in the admin channel
    user_mention = f"<@{message.author.id}>"
    is_dm = isinstance(message.channel, discord.DMChannel)
    
    # Create an embed for the verification request
    embed = discord.Embed(
        title="質問枠増加リクエスト",
        description=f"ユーザー {message.author} ({message.author.id}) が質問枠の増加をリクエストしています。",
        color=discord.Color.gold()
    )
    embed.add_field(name="使用済み質問数", value=f"{questions_used}問", inline=True)
    embed.add_field(name="残り質問数", value=f"{remaining}問", inline=True)
    embed.add_field(name="メッセージタイプ", value="DM" if is_dm else "サーバー", inline=True)
    embed.add_field(name="リクエスト時間", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    embed.add_field(name="承認方法", value="✅ で承認、❌ で拒否してください", inline=False)
    embed.set_footer(text=f"ユーザーID: {message.author.id}")
    
    # Send the verification request to the admin channel
    try:
        verification_msg = await admin_channel.send(embed=embed)
        await verification_msg.add_reaction("✅")
        await verification_msg.add_reaction("❌")
        
        # Notify the user that the request has been sent
        await message.channel.send("質問枠増加のリクエストを管理者に送信しました。承認されるまでお待ちください。")
        
        # Store the verification request
        if "verification_requests" not in question_counts:
            question_counts["verification_requests"] = {}
        
        question_counts["verification_requests"][str(verification_msg.id)] = {
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
            "message_id": verification_msg.id,
            "is_dm": is_dm,
            "author_id": message.author.id
        }
        save_question_counts(question_counts)
    except Exception as e:
        await message.channel.send(f"管理者への通知中にエラーが発生しました: {str(e)}")

@bot.event
async def on_reaction_add(reaction, user):
    """Handle reactions to verification messages"""
    if user.bot:
        return
        
    # Check if this is a verification message
    if "verification_requests" in question_counts and str(reaction.message.id) in question_counts["verification_requests"]:
        request = question_counts["verification_requests"][str(reaction.message.id)]
        
        # Anyone in the admin channel can approve or reject
        if str(reaction.emoji) == "✅":
            # Approved
            user_id = request["user_id"]
            if user_id in question_counts:
                question_counts[user_id]["remaining"] = DAILY_QUESTION_LIMIT
                save_question_counts(question_counts)
                
                # Notify the user
                user_obj = bot.get_user(int(user_id))
                if user_obj:
                    # Check if the request was from a DM
                    if request.get("is_dm", False):
                        try:
                            user_dm = await user_obj.create_dm()
                            await user_dm.send(f"質問枠をリセットしました。新たに{DAILY_QUESTION_LIMIT}問質問できます。")
                        except Exception as e:
                            # If DM fails, try to notify in the channel
                            await reaction.message.channel.send(f"ユーザーへの通知に失敗しました: {str(e)}")
                    else:
                        # Regular channel notification
                        await reaction.message.channel.send(f"{user_obj.mention} 質問枠をリセットしました。新たに{DAILY_QUESTION_LIMIT}問質問できます。(承認: {user.name})")
                
                # Update the embed to show it was approved
                if isinstance(reaction.message, discord.Message) and reaction.message.embeds:
                    embed = reaction.message.embeds[0]
                    embed.color = discord.Color.green()
                    embed.title = "✅ 承認済み: 質問枠増加リクエスト"
                    embed.add_field(name="承認者", value=f"{user.name} ({user.id})", inline=False)
                    embed.add_field(name="承認時間", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=False)
                    await reaction.message.edit(embed=embed)
                
                # Remove the verification request
                del question_counts["verification_requests"][str(reaction.message.id)]
                save_question_counts(question_counts)
                
        elif str(reaction.emoji) == "❌":
            # Rejected
            user_id = request["user_id"]
            user_obj = bot.get_user(int(user_id))
            if user_obj:
                # Check if the request was from a DM
                if request.get("is_dm", False):
                    try:
                        user_dm = await user_obj.create_dm()
                        await user_dm.send(f"質問枠の増加リクエストは拒否されました。(拒否: {user.name})")
                    except Exception as e:
                        # If DM fails, try to notify in the channel
                        await reaction.message.channel.send(f"ユーザーへの通知に失敗しました: {str(e)}")
                else:
                    # Regular channel notification
                    await reaction.message.channel.send(f"{user_obj.mention} 質問枠の増加リクエストは拒否されました。(拒否: {user.name})")
            
            # Update the embed to show it was rejected
            if isinstance(reaction.message, discord.Message) and reaction.message.embeds:
                embed = reaction.message.embeds[0]
                embed.color = discord.Color.red()
                embed.title = "❌ 拒否済み: 質問枠増加リクエスト"
                embed.add_field(name="拒否者", value=f"{user.name} ({user.id})", inline=False)
                embed.add_field(name="拒否時間", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=False)
                await reaction.message.edit(embed=embed)
            
            # Remove the verification request
            del question_counts["verification_requests"][str(reaction.message.id)]
            save_question_counts(question_counts)

def get_remaining_questions(user_id):
    """Get the number of remaining questions for a user"""
    if user_id not in question_counts:
        question_counts[user_id] = {"remaining": DAILY_QUESTION_LIMIT, "last_reset": datetime.now()}
        save_question_counts(question_counts)
        return DAILY_QUESTION_LIMIT
    
    user_data = question_counts[user_id]
    
    # Check if we need to reset the counter (new day)
    now = datetime.now()
    if (now - user_data["last_reset"]).days >= 1:
        user_data["remaining"] = DAILY_QUESTION_LIMIT
        user_data["last_reset"] = now
        save_question_counts(question_counts)
        return DAILY_QUESTION_LIMIT
    
    return user_data.get("remaining", DAILY_QUESTION_LIMIT)

def decrement_remaining_questions(user_id):
    """Decrement the remaining questions for a user"""
    if user_id not in question_counts:
        question_counts[user_id] = {"remaining": DAILY_QUESTION_LIMIT, "last_reset": datetime.now()}
    
    user_data = question_counts[user_id]
    remaining = user_data.get("remaining", DAILY_QUESTION_LIMIT)
    user_data["remaining"] = max(0, remaining - 1)
    save_question_counts(question_counts)

# Run the bot
bot.run(os.getenv('DISCORD_TOKEN')) 