# -*- coding: UTF-8 -*-
import aiohttp, json
import stream

class Twitcher:
    def __init__(self, twitchOAuthID):
        self.OID = twitchOAuthID
        self.h = {'Accept': 'application/vnd.twitchtv.v5+json', 'Client-ID': self.OID}

    async def getStream(self, cid): #check whether the channel is streaming and get the stream if on
        async with aiohttp.ClientSession(headers=self.h) as session:
            async with session.get('https://api.twitch.tv/kraken/streams/' + str(cid)) as r:
                if r.status != 200: return None
                rj = await r.json()
                if rj is None: return None
                try:
                    st = stream.Stream(rj.get('stream', None), 0)
                except ValueError: #if not streaming, not actual Error
                    return None
                except: #other true Error
                    raise
                return st

    async def getuser(self, user): #get the user
        async with aiohttp.ClientSession(headers=self.h) as session:
            async with session.get('https://api.twitch.tv/kraken/users?api_version=5&login=' + user) as r:
                if r.status != 200: return None
                rj = await r.json()
                if not rj: return None
                us = rj.get('users', None)
                if us is None or len(us) == 0: return None

        return us[0]

    async def getnick(self, user): #get user nick name
        u = await self.getuser(user)
        if u is None: return None
        return u.get('display_name', user)

    async def getcid(self, user): #get user client id
        u = await self.getuser(user)
        if u is None: return None
        return u.get('_id', None)

