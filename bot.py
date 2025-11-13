#!/usr/bin/env python3

import aiosqlite
import nextcord
import asyncio
import random
import json
import os

# from replit import db
from nextcord.ext import commands
from aiohttp import ClientSession

class Bot(commands.Bot):

    def __init__(self, **kwargs):
        super().__init__(
            owner_ids=set([908234266301829132,829619198544183327]),
            command_prefix=self.get_msg_prefix,
            case_insensitive=True,
            help_command=None,
            intents=nextcord.Intents.all(),
            **kwargs
        )
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py') and not filename.startswith("_"):
                try:
                    self.load_extension(f"cogs.{filename[:-3]}")
                except Exception as exc:
                    print(
                        f'Could not load extension {filename[:-3]} due to {exc.__class__.__name__}: {exc}'
                    )

        self.profiles = self.load_json('assets/profiles.heroes')
        
    def load_json(self, filename):
        with open(filename, 'r') as f:
            data = json.load(f)
        return data
    
    def data(self, user=None):
        users = self.load_json('save.json')
        if user is None:
            return users
        user = str(user)
        if user in users:
            return users[user]  # Return the user's data
        else:
            return None  # Return None if the user is not found

    def _get_msg_prefix(self, bot, message):
        try:
            config = self.load_json('config.json')
            return config['prefixes'][str(message.guild.id)]
            

        except KeyError:  # if the guild's prefix cannot be found in 'prefixes.json'
            with open('config.json', 'r') as k:
                config = json.load(k)
            config['prefixes'][str(
                message.guild.id)] = config['prefixes']['default']

            with open('config.json', 'w') as j:
                json.dump(config, j, indent=4)

            with open('config.json', 'r') as t:
                config = json.load(t)
                return config['prefixes'][str(message.guild.id)]

        except:
            return config['prefixes']['default']

    async def ensure_user_in_db(self, user_id):
        async with aiosqlite.connect('data.db') as db:
            # Check if the user exists in the database
            async with db.execute('SELECT 1 FROM users WHERE user_id = ?', (str(user_id),)) as cursor:
                result = await cursor.fetchone()
                return result is not None  # Return True if the user exists, False otherwise

    async def get_msg_prefix(self, bot, message):
        if message.guild == None:
            return '+'
        guild_id = str(message.guild.id)  # Convert guild ID to string
        async with aiosqlite.connect('data.db') as db:
            # Try to fetch the prefix for the guild from the database
            async with db.execute('SELECT prefix FROM prefixes WHERE guild_id = ?', (guild_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return row[0]  # Return the prefix if found

            # If no prefix is found, use the default prefix
            default_prefix = '+'
            await db.execute('INSERT OR IGNORE INTO prefixes (guild_id, prefix) VALUES (?, ?)', (guild_id, default_prefix))
            await db.commit()
            return default_prefix
        

    async def on_ready(self):
        print(f'Logged on as {self.user} (ID: {self.user.id})')
        await bot.change_presence(activity=nextcord.Streaming(
            name="The Great Battle",
            platform=str,
            url='https://www.youtube.com/watch?v=zi_vZLjg_3o'))

    async def on_guild_join(self, guild):
        async with aiosqlite.connect('data.db') as db:
            # Insert the default prefix for the new guild
            default_prefix = '+'
            await db.execute('INSERT OR IGNORE INTO prefixes (guild_id, prefix) VALUES (?, ?)', (str(guild.id), default_prefix))
            await db.commit()

        channel = bot.get_channel(991657740525129768)

        total_text_channels = len(guild.text_channels)
        total_voice_channels = len(guild.voice_channels)

        embed = nextcord.Embed(title="Alert!",
                              description="Another Server Added Me! Wooo!")
        embed.add_field(name="Guild ID:", value=f"{guild.id}")
        embed.add_field(name="Guild Name:", value=f"{guild.name}")
        embed.add_field(name="Description:", value=f"{guild.description}")
        embed.add_field(
            name="Created at:",
            value=f"{guild.created_at.strftime('%A %B %d %Y% %M:%S %p')}")
        embed.add_field(name="Guild Owner:", value=f"{guild.owner}")
        embed.add_field(name="Roles:", value=f"{len(guild.roles)}")
        embed.add_field(name="Emojis:", value=f"{len(guild.emojis)}")
        embed.add_field(name="Member Count:", value=f"{guild.member_count}")
        embed.add_field(name="Text Channels:", value=f"{total_text_channels}")
        embed.add_field(name="Voice Channels:", value=f"{total_voice_channels}")
        embed.set_thumbnail(url=guild.icon.url)
        await channel.send(embed=embed)

    async def on_guild_remove(guild):
        async with aiosqlite.connect('data.db') as db:
            # Remove the guild's prefix from the database
            await db.execute('DELETE FROM prefixes WHERE guild_id = ?', (str(guild.id),))
            await db.commit()
            
        channel = bot.get_channel(991657740525129768)

        total_text_channels = len(guild.text_channels)
        total_voice_channels = len(guild.voice_channels)

        embed = nextcord.Embed(title="Alert!",
                              description="Another Server Kicked Me! Noooo!")
        embed.add_field(name="Guild ID:", value=f"{guild.id}")
        embed.add_field(name="Guild Name:", value=f"{guild.name}")
        embed.add_field(name="Description:", value=f"{guild.description}")
        embed.add_field(
            name="Created at:",
            value=f"{guild.created_at.strftime('%A %B %d %Y% %M:%S %p')}")
        embed.add_field(name="Guild Owner:", value=f"{guild.owner}")
        embed.add_field(name="Roles:", value=f"{len(guild.roles)}")
        embed.add_field(name="Emojis:", value=f"{len(guild.emojis)}")
        embed.add_field(name="Member Count:", value=f"{guild.member_count}")
        embed.add_field(name="Text Channels:", value=f"{total_text_channels}")
        embed.add_field(name="Voice Channels:", value=f"{total_voice_channels}")
        if guild.icon != None:
            embed.set_thumbnail(url=guild.icon.url)
        await channel.send(embed=embed)
        # with open("global_chat.json", "r") as f:
        #     global_chat_data = json.load(f)
        # guild_ids = list(global_chat_data.keys())
        # if str(guild.id) in guild_ids:
        #     async with ClientSession() as session:
        #         hook = nextcord.Webhook.from_url(db['webhooks'][str(
        #             guild.id)]['webhook']['url'],
        #                                         session=session,
        #                                         bot_token=os.environ['token'])
        #         del db['webhooks'][str(guild.id)]
        #         guild_id = str(guild.id)
        #         with open("global_chat.json", "r") as f:
        #             global_chat = json.load(f)

        #         global_chat.pop(guild_id)

        #         with open("global_chat.json", "w") as f:
        #             json.dump(global_chat, f, indent=4)
        #         await hook.delete()

    async def new_user(self, user):
        # with open("save.json", "r") as f:
        #     users = json.load(f)
        #     users[str(user.id)] = {}
        #     users[str(user.id)]['bades'] = []
        #     users[str(user.id)]['bag'] = {}
        #     users[str(user.id)]['cmds_ran'] = 1
        #     users[str(user.id)]['correct_answers'] = 0
        #     users[str(user.id)]['effects'] = {}
        #     users[str(user.id)]['level'] = 0
        #     users[str(user.id)]['manna'] = 0
        #     users[str(user.id)]['name'] = str(user)
        #     users[str(user.id)]['points'] = 0
        #     users[str(user.id)]['streak'] = 0
        #     users[str(user.id)]['wrong_answers'] = 0
        #     with open("save.json", "w") as f:
        #         users = json.dump(users, f, indent=4, sort_keys=True)
                
        async with aiosqlite.connect('data.db') as db:
            # Insert the user into the `users` table
            await db.execute('''
                INSERT OR IGNORE INTO users (
                    user_id, badges, cmds_ran, correct_answers, level, manna, name, points, streak, wrong_answers
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                str(user.id),  # user_id
                json.dumps([]),  # badges (empty list as JSON string)
                1,  # cmds_ran
                0,  # correct_answers
                0,  # level
                0,  # manna
                str(user),  # name
                0,  # points
                0,  # streak
                0   # wrong_answers
            ))

            # Commit the changes to the database
            await db.commit()

    async def zero_item_fix(self, user_id):
        async with aiosqlite.connect('data.db') as db:
            # Delete items from the bag table where the count is zero
            await db.execute('''
                DELETE FROM bag
                WHERE user_id = ? AND count = 0
            ''', (user_id,))
            await db.commit()
            
    async def zero_effect_fix(self):
        async with aiosqlite.connect('data.db') as db:
            await db.execute('''
                DELETE FROM effects
                WHERE count = 0
            ''')
            await db.commit()

    async def update_user_manna(self, user, mode, value):
        async with aiosqlite.connect('data.db') as db:
            if mode.lower() == 'add':
                # Add the value to the user's manna
                await db.execute('''
                    UPDATE users
                    SET manna = manna + ?
                    WHERE user_id = ?
                ''', (value, str(user.id)))
            elif mode.lower() == 'subtract':
                # Subtract the value from the user's manna
                await db.execute('''
                    UPDATE users
                    SET manna = manna - ?
                    WHERE user_id = ?
                ''', (value, str(user.id)))
            await db.commit()  # Commit the changes to the database
        return mode, value
    
    async def update_user_item(self, user, mode, item, value):
        async with aiosqlite.connect('data.db') as db:
            if mode.lower() == 'add':
                # Add the value to the user's item
                await db.execute('''
                    UPDATE bag
                    SET count = count + ?
                    WHERE user_id = ? AND item = ?
                ''', (value, str(user.id), item))
            elif mode.lower() == 'subtract':
                # Subtract the value from the user's manna
                await db.execute('''
                    UPDATE bag
                    SET count = count - ?
                    WHERE user_id = ? AND item = ?
                ''', (value, str(user.id), item))
            elif mode.lower() == 'set':
                # Set the value of the user's item
                # Check if the item exists in the bag
                async with db.execute('''
                    SELECT count FROM bag
                    WHERE user_id = ? AND item = ?
                ''', (str(user.id), item)) as cursor:
                    row = await cursor.fetchone()
                    if row:
                        # If the item exists, update its count
                        await db.execute('''
                            UPDATE bag
                            SET count = ?
                            WHERE user_id = ? AND item = ?
                        ''', (value, str(user.id), item))
                    else:
                        # If the item does not exist, insert it with the specified count
                        await db.execute('''
                            INSERT INTO bag (user_id, item, count)
                            VALUES (?, ?, ?)
                        ''', (str(user.id), item, value))
            await db.commit()  # Commit the changes to the database
            await self.zero_item_fix(user.id)  # Call the zero_item_fix function
        return mode, value

    # async def update_user_item(self, user, mode, item, value):
    #     with open("save.json", "r") as f: users = json.load(f)
    #     user_bag = users[str(user.id)]['bag']
    #     if mode == 'add':
    #         user_bag[item]['count'] += value
    #     elif mode == 'subtract':
    #         user_bag[item]['count'] -= value
    #     with open("save.json", "w") as f:
    #         users = json.dump(users, f, indent=4, sort_keys=True)
    #     await self.zero_item_fix()
    #     return mode, item, value

    async def add_command_count(self, user):
        async with aiosqlite.connect('data.db') as db:
            # Check if the user exists in the database
            async with db.execute('SELECT cmds_ran FROM users WHERE user_id = ?', (str(user.id),)) as cursor:
                row = await cursor.fetchone()
                if row:
                    # If the user exists, increment the command count
                    await db.execute('''
                    UPDATE users
                    SET cmds_ran = cmds_ran + 1, name = ?
                    WHERE user_id = ?
                    ''', (str(user), str(user.id)))
                else:
                    # If the user does not exist, create a new user
                    await self.new_user(user)
                    # Increment the command count for the newly created user
                    await db.execute('''
                    UPDATE users
                    SET cmds_ran = cmds_ran + 1
                    WHERE user_id = ?
                    ''', (str(user.id),))
                await db.commit()
                
    async def _zero_fix(self):
        
        return
    
    async def _update_name(self, user):
        return

    async def zero_fix(self):
        with open("save.json", "r") as f:
            users = json.load(f)
            for user in list(users):
                #Level 1
                if users[str(user)]['manna'] < 0:
                    users[str(user)]['manna'] = 0
            with open("save.json", "w") as f:
                users = json.dump(users, f, indent=4, sort_keys=True)

    async def update_name(self, user):
        try:
            with open("save.json", "r") as f:
                users = json.load(f)
                users[str(user.id)]['name'] = str(user)
                with open("save.json", "w") as f:
                    json.dump(users, f, indent=4, sort_keys=True)
        except KeyError:
            return

    async def on_cooldown(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            cooldown_embed = nextcord.Embed(
                title="PEACE BE STILL, BRO...",
                description=
                f"Jesus Slept In The Boat, Why Not Allow Me In My Own Bed? \nWait For `{error.retry_after:.2f}` Seconds.",
                color=0xF70036)
            await ctx.reply(embed=cooldown_embed)

    async def get_commands_ran(self, user):
        with open("save.json", "r") as f:
            users = json.load(f)
            if str(user.id) not in users:
                return 'None'
            else:
                with open("save.json", "r") as f:
                    users = json.load(f)
                return users[str(user.id)]['cmds_ran']

    async def level_fix(self):
        with open("save.json", "r") as f:
            users = json.load(f)
        for user in users.keys():
            result = users[user]['points'] / 250
            if result < 1:
                result = 0
            result = int(f"{result:.0f}")
            users[user]['level'] = result
        with open("save.json", "w") as f:
            users = json.dump(users, f, indent=4, sort_keys=True)

    async def random_fact(self, ctx):
        with open("facts.json", "r") as f:
            fax = json.load(f)
        randomnum = random.randint(1, len(fax))

        fact = fax[randomnum - 1]

        embed = nextcord.Embed(title="Fact!", description=f"{fact}")

        if (random.randint(0, 500) == 42) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 69) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 99) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 76) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 25) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 56) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 420) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 70) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 71) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 72) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 73) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 74) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 7) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        elif (random.randint(0, 500) == 6) and (ctx.author != bot.user):
            await ctx.reply(embed=embed)

        else:
            return

    



bot = Bot()

from flask import Flask, render_template
from threading import Thread

with open("save.json", "r") as f:
  users = json.load(f)



app = Flask('')



@app.route('/', methods=['GET'])
def home():
  return "Rise You Monstrosity!!"

# @app.route("/interactions")
# @app.route("/interactions/")
# def interactions_():
#   data = request.form.get()
#   print(data)
#   return data

# Website Endpoints

@app.route('/shop')
@app.route('/shop/')
def shop():
  return "Hello This website is still work in progress"

# API Endpoints
@app.route('/api/')
@app.route('/api')
def api():
  return render_template("index.html")

# @app.route('/api/interactions')
# def interactions():
#     print(flask.request.data)
#     return ""

@app.route('/api/test')
def test():
  return render_template("_index.html")

@app.route('/api/user/', methods=['GET'])
@app.route('/api/user', methods=['GET'])
def api_users():
  with open("save.json", "r") as f:
    users = json.load(f)
  return users

@app.route('/api/user/<user>/', methods=['GET'])
@app.route('/api/user/<user>', methods=['GET'])
def api_user(user):
  with open("save.json", "r") as f:
    users = json.load(f)
  if user not in users:
    return "Unkown User"
  else:
    return {user:users[user]}

@app.route('/api/shop/', methods=['GET'])
@app.route('/api/shop', methods=['GET'])
def api_shop():
  with open("shop.json", "r") as f:
    shop = json.load(f)
  return shop

@app.route('/api/shop/<item>/', methods=['GET'])
@app.route('/api/shop/<item>', methods=['GET'])
def api_shop2(item):
  with open("shop.json", "r") as f:
    shop = json.load(f)
  if item.upper() not in shop:
    return shop
  else:
    return {item.upper():shop[item.upper()]}

def run():
  app.run(host='0.0.0.0',port=8082)



def keep_alive():
    t = Thread(target=run)
    t.start()

from os import environ

from dotenv import load_dotenv

load_dotenv()

token = environ["TOKEN"]
bot.run(token)
