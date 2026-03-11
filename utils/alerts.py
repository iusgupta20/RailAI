# alerts.py - Alert state manager

class AlertManager:
    def get_alert(self, abandoned, crowd):
        if abandoned:
            return {'type': 'danger', 'message': abandoned['message']}
        elif crowd:
            return {'type': 'danger', 'message': crowd['message']}
        else:
            return {'type': 'success', 'message': 'System Normal'}
