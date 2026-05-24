# -*- coding: UTF-8 -*-
import random

class Drawer:
    def __init__(self, client):
        self.client = client
        self.setup()

    def setup(self):
        def drawOne(last=False):
            a = random.randint(1, 100)
            if last:
                if a < 98: return 1
                else: return 2
            else:
                if a < 86: return 0
                elif a < 98: return 1
                else: return 2

        @self.client.command(pass_context=True)
        async def draw(ctx):
            '''draw 10 emojis'''
            if ctx.channel.id != 123456789876543210: #change the id to yours
                return
            for role in ctx.message.author.roles:
               if 'bot' in role.name: return
            emojis = ctx.author.guild.emojis
            waifu = {}
            for emoji in emojis:
                if emoji.id == 123456789876543210: #change the id to yours
                    waifu[0] = emoji
                elif emoji.id == 123456789876543210: #change the id to yours
                    waifu[1] = emoji
                elif emoji.id == 123456789876543210: #change the id to yours
                    waifu[2] = emoji

            response = ''
            allRcard = True
            for x in range(0, 9):
                got = self.drawOne(False)
                if got > 0: allRcard = False
                response = response + str(waifu[got])
            response = response + str(waifu[self.drawOne(allRcard)])
            await ctx.send(response)

