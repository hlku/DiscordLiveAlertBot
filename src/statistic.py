# -*- coding: UTF-8 -*-
import discord, operator
from datetime import datetime, timedelta

class Statistician:
    def __init__(self, settings, client):
        self.settings = settings
        self.client = client
        self.setup()

    def setup(self):
        @self.client.command(pass_context=True)
        async def stat(ctx):
            ''' stat command'''
            if ctx.author.id != self.settings.config['ownerid']:
                await ctx.send("此指令消耗較大，只給owner使用")
                return

            server = ctx.guild
            me = server.get_member(self.settings.config['discordid'])
            emojis = server.emojis
            count = {}
            for emoji in emojis:
                if emoji.managed: continue #if it is Twitch sub emoji
                count[emoji] = 0

            d = datetime.now() - timedelta(days=7)
            for channel in server.text_channels:
                if str(channel.id) in self.settings.ignore['channels']:
                    continue
                if not channel.permissions_for(me).read_messages:
                    continue
                print('logging channel: ' + channel.name)
                async for msg in channel.history(after=d, limit=9999999):
                    for r in msg.reactions:
                        if type(r.emoji) is str:
                            continue #unicode emoji
                        for emoji in count:
                            if emoji.id == r.emoji.id: count[emoji] = count[emoji] + 1
                    for emoji in count:
                        if str(emoji.id) in msg.content:
                            count[emoji] = count[emoji] + 1

            print('----logged done----')
            sorted_count = sorted(count.items(), key=operator.itemgetter(1))
            await ctx.send("七日內各頻道表情貼圖於句中或buf使用次數：")

            i = 0 #message too big will crashed, so print 20 lines each time
            response = ""
            for e in sorted_count:
                if i >= 20:
                    await ctx.send(response)
                    i, response = 0, ""
                response = response + str(e[0]) + ' : ' + str(e[1]) + '\n'
                i = i + 1
            del count, sorted_count
            await ctx.send(response)

