class SystemStatus:
    def __init__(self):
        self.status = {
            'mode': 'LIVE',
            'person_count': 0,
            'bag_count': 0,
            'alert_text': 'System Normal',
            'risk_level': 'NORMAL'
        }
        self.mode = 'LIVE'

    def update(self, new_status):
        self.status.update(new_status)
        self.mode = self.status['mode']

    def set_mode(self, mode):
        self.status['mode'] = mode
        self.mode = mode

    def get_status(self):
        return self.status
