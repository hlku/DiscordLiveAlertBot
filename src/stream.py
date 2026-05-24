# -*- coding: UTF-8 -*-

from datetime import datetime, timezone, timedelta

class Stream:
    #handle different platform response JSON foramt to same format
    def __init__(self, raw, platform=0):
        if raw is None: raise ValueError

        self.platform = platform
        if self.platform == 0: #Twitch
            ch = raw.get('channel', {})

            self.user   = ch.get('name', " ") #it should not be empty
            self.nick   = ch.get('display_name', self.user)
            self.url    = ch.get('url', ' ')
            self.title  = ch.get('status', ' ')
            self.logo   = ch.get('logo', 'https://i.imgur.com/blkXejf.png')
            self.desp   = ch.get('description', ' ')
            self.game   = raw.get('game', 'N/A')
            self.viewers= raw.get('viewers', '0')
        else: #1= Mixer
            ch     = raw.get('user', {})

            self.cid    = ch.get('id', " ") #it should not be empty
            self.user   = ch.get('token', " ") #it should not be empty
            self.nick   = ch.get('username', self.user)
            self.url    = 'https://mixer.com/' + self.user
            self.title  = ch.get('name', ' ')

            mixerUser   = ch.get('user', {})
            if mixerUser is None:
                self.logo = 'https://i.imgur.com/Tp37GNU.png'
                self.desp = ' '
            else:
                self.logo = mixerUser.get('avatarUrl', 'https://i.imgur.com/Tp37GNU.png')
                self.desp = mixerUser.get('bio', ' ')

            gtype       = ch.get('type', {})
            if gtype is None: self.game = '無分類'
            else: self.game = gtype.get('name', '無分類')
            self.viewers= ch.get('viewersCurrent', '0')

        if self.nick  is None or len(self.nick) < 1 : self.nick = self.user
        if self.title is None or len(self.title)< 1 : self.title= ' '
        if self.desp  is None or len(self.desp) < 1 : self.desp = ' '
        if self.game  is None or len(self.game) < 1 : self.game = '無分類'

        if self.platform == 0: create = raw.get('created_at', None)
        else:
            mixerStream = raw.get('stream', {})
            startedAt   = mixerStream.get('startedAt', None)
            if startedAt is None: create = None
            else: create = startedAt.split('.')[0] + 'Z'  #so dirty
        if create is None: self.time = datetime.now()
        else:
            hr = 8 if self.platform == 0 else 15  # twitch: UTC+0 , mixer: UTC-7
            t = datetime.strptime(create, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo = timezone.utc)
            self.time = t.astimezone(timezone(timedelta(hours = hr)))

        if self.platform == 0:
            pre     = raw.get('preview', {})
            self.preview = pre.get('large', 'https://www.twitch.tv/p/assets/uploads/glitch_solo_750x422.png') 
        else:
            self.preview = raw.get('preview', 'https://i.imgur.com/Wt5Izts.jpg')

