# -*- coding: UTF-8 -*-
import json

class Settings:
    def __init__(self):
        try:
            self.config = self.parse('config')
            self.cards = self.parse('cards')
            self.channels = self.parse('channels')
            self.ignore = self.parse('ignore')
        except:
            raise

    def parse(self, name):
        try:
            with open('conf/' + name + '.json', 'r') as input:
                data = input.read()
        except:
            print('***** ' + name + ".json read failed *****")
            raise

        try:
            conf = json.loads(data)
        except:
            print('***** ' + name + ".json format error *****")
            raise

        return conf

