# -*- coding: UTF-8 -*-
import discord
import asyncio, random
from datetime import datetime
import twitch, mixer 
import traceback

class Announcer:
    def __init__(self, settings, client):
        self.settings = settings
        self.client = client
        self.twitcher = twitch.Twitcher(self.settings.config['twitchOAuthID'])
        self.mixer = mixer.Mixer(self.settings.config['mixerOAuthID'])

    def msgPrepare(self, stream, notify):
        msg = notify.replace('user', stream.nick)
        msg = msg + ' <' + stream.url + '> '
        return msg

    def embedPrepare(self, stream): #prepare stream announce embed
        em = discord.Embed(title      =stream.title, \
                           url        =stream.url, \
                           description=stream.desp, \
                           color      =0x0000ff)

        em.set_author(name=stream.user, icon_url=stream.logo)
        em.set_thumbnail(url=stream.logo)

        em.add_field(name='正在玩', value=stream.game, inline=True)
        em.add_field(name='線上觀看人數', value=stream.viewers, inline=True)
        em.add_field(name='開台時間', value=stream.time.strftime("%Y年%m月%d日%H點%M分%S秒"), inline=False)
        em.add_field(name='更新時間', value=datetime.now().strftime("%Y年%m月%d日%H點%M分%S秒"), inline=False)
        image = stream.preview + '?nocache=' + str(random.randint(0, 55665566))
        em.set_image(url=image.lower())

        return em

    async def streaming_annouce(self):
        await self.client.wait_until_ready()
        print("----------------------")
        print("----------------------")

        dclist = [] #discord annouce channel list
        s_channels = []
        for server in self.client.guilds:
            s_channels = s_channels + server.text_channels
        for ann_channel in self.settings.channels['channel']:
            for channel in s_channels:
                if channel.id == ann_channel['chid']:
                    dclist.append(channel, ann_channel['msg']))
            dclist.append((self.client.get_channel(ann_channel['chid']), ann_channel['msg']))

        chlist = {} #streaming channel list
        print("---start preparing twitch channel list---")
        for channel in self.settings.channels['twitch']:
            if len(channel['channels']) < 1: continue #mute
            chlist[channel['id']] = {
                'name'     : channel['name'],     #the user name    #unused
                'disCh'    : channel['channels'], #discord annouce channel IDs
                'streaming': False,               #whether is streaming
                'mobj'     : [],                  #the annouce message Object list
                'embed'    : None,                #the embed Object   #assume that every dis channels use same embed format
                'platform' : 0                    #0 for Twitch, 1 for Mixer
            }
            print (channel['id'] + ' '*(15-len(channel['id'])) + channel['name'])

        print("---start preparing mixer channel list---")
        for channel in self.settings.channels['mixer']:
            if len(channel['channels']) < 1: continue #mute
            chlist[channel['id']] = {
                'name'     : channel['name'],
                'disCh'    : channel['channels'],
                'streaming': False,
                'mobj'     : [],
                'embed'    : None,
                'platform' : 1
            }
            print (channel['id'] + ' '*(15-len(channel['id'])) + channel['name'])
        print("----------------------")

        timer = 0 #each 4 times of duration, update the embed messages
        while not self.client.is_closed():
            for cid in chlist:
                try:
                    if chlist[cid]['platform'] == 0: stream = await self.twitcher.getStream(cid)
                    else:
                        stream = await self.mixer.getStream(cid)
                        raise 'Mixer error' 
                except:
                    print('*****Get ' + chlist[cid]['name'] + '(' + cid + ') info error! *****')
                    continue
                if chlist[cid]['streaming']: #now streaming
                    if stream is None: #not ever streaming
                        chlist[cid]['streaming'] = False
                        for mobj in chlist[cid]['mobj']:
                            try:
                                if chlist[cid]['platform'] == 0: image = 'https://i.imgur.com/kJgOlB6.jpg'
                                else: image = 'https://i.imgur.com/CvSwzL1.png'
                                chlist[cid]['embed'].set_image(url=image)
                                #update the `更新時間` field, but the discord.py not supported now
                                await mobj.edit(
                                        content=mobj.content + ' (已收台)',
                                        embed=chlist[cid]['embed'])
                            except:
                                print('*****Update ' + chlist[cid]['name'] + '(' + cid + ') closing info error! *****')
                        chlist[cid]['mobj'] = []
                    else: #still streaming
                        if timer % 4 != 3: continue
                        em = self.embedPrepare(stream)
                        chlist[cid]['embed'] = em

                        for mobj in chlist[cid]['mobj']:
                            try:
                                await mobj.edit(embed=em)
                            except:
                                chlist[cid]['streaming'], chlist[cid]['mobj'], chlist[cid]['embed'] = False, [], None
                                print('*****Update ' + chlist[cid]['name'] + '(' + cid + ') info error! *****')
                                break
                else: #not streaming
                    if stream is not None:
                        chlist[cid]['streaming'] = True

                        em = self.embedPrepare(stream)
                        chlist[cid]['embed'] = em

                        for dc in chlist[cid]['disCh']:
                            msg = self.msgPrepare(stream, dclist[dc][1])
                            try:
                                mobj = await dclist[dc][0].send(content=msg, embed=em)
                                chlist[cid]['mobj'].append(mobj)
                            except:
                                chlist[cid]['streaming'], chlist[cid]['mobj'], chlist[cid]['embed'] = False, [], None
                                print('*****Sending ' + chlist[cid]['name'] + '(' + cid + ') starting info error! *****')
                                break
            timer = (timer + 1) % 4
            await asyncio.sleep(self.settings.config['duration']) # task runs every ``duration`` seconds

