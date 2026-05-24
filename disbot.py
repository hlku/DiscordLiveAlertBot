#!/usr/bin/env python3.7
# -*- coding: UTF-8 -*-
import discord, asyncio, random, time
from discord.ext.commands import Bot
import src.announce, src.statistic, src.watcher
import conf.settings

class Disbot:
    def __init__(self):
        self.watcher = src.watcher.Watcher()
        try:
            self.settings = conf.settings.Settings()
        except:
            return #crashed

        self.client = Bot(self.settings.config['prefix'])
        self.stat = src.statistic.Statistician(self.settings, self.client)
        self.announce = src.announce.Announcer(self.settings, self.client)
        self.setup()
        self.run()

    def setup(self):
        @self.client.event
        async def on_ready():
            print("----------------------")
            print("Logged In As")
            print("Username: %s" % self.client.user.name)
            print("ID: %s" % self.client.user.id)
            print("----------------------")

        @self.client.command()
        async def ping(ctx):
            '''See if The Bot is Working'''
            pingtime = time.time()
            pingms = await ctx.send("咀嚼中...")
            ping = time.time() - pingtime
            await pingms.edit(content="https://i.imgur.com/De8nsbj.jpg 吃口鳩鴿，花了 `%.01f 秒`" % ping)

        @self.client.command()
        async def owner(ctx):
            '''See who is the bot owner'''
            await ctx.send('hlku')

        @self.client.command()
        async def shizuka(ctx):
            '''Random image of Shizuka Mogami'''
            await ctx.send(random.choice(self.settings.cards['shizuka']))

        @self.client.event
        async def on_message(message):
            '''If someone ping the bot'''
            if len(message.mentions) > 0:
                for member in message.mentions:
                    if member.id == self.settings.config['discordid']:
                        await message.add_reaction('↖')
                        await message.add_reaction('9⃣')
                        await message.add_reaction('8⃣')
                        break
            await self.client.process_commands(message) #不然bot就吃不了指令了

    def run(self):
        self.client.loop.create_task(self.announce.streaming_annouce())
        self.client.run(self.settings.config['token'])

if __name__ == '__main__':
    dd = Disbot()
