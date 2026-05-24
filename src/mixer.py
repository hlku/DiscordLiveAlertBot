# -*- coding: UTF-8 -*-
import aiohttp, json, requests
import stream

class Mixer:
    def __init__(self, mixerOAuthID):
        self.OID = mixerOAuthID
        self.h = {'Client-ID': self.OID}

    async def getChannel(self, cid): #get the channel description
        async with aiohttp.ClientSession(headers=self.h) as session:
            async with session.get('https://mixer.com/api/v1/channels/' + str(cid)) as r:
                if r.status != 200: return None
                rj = await r.json()
                if rj is None: return None
                return rj

    async def getPreview(self, cid): #get preview image
        url = 'https://thumbs.mixer.com/channel/' + str(cid) + '.big.jpg'
        default_url = 'https://i.imgur.com/Wt5Izts.jpg'
        try:
            r = requests.get(url)
            if r.status_code != 200:
                channel = await self.getChannel(cid)
                if channel is None: return default_url
                return channel.get('bannerUrl', default_url)
            else: return url
        except:
            return default_url

    async def getStream(self, cid):
        async with aiohttp.ClientSession(headers=self.h) as session:
            async with session.get('https://mixer.com/api/v1/channels/' + str(cid) + '/broadcast') as r:
                if r.status != 200: return None
                rj = await r.json()
                if rj is None: return None

                channel = await self.getChannel(cid)
                if channel is None: return None

                preview = await self.getPreview(cid)

                try:
                    st = stream.Stream( {'user': channel, 'stream': rj, 'preview': preview}, 1)
                except:
                    return None

                return st

