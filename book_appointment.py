import datetime

class TimeSlotSystem:
    def __init__(self, start_time, end_time, duration_minutes=30):
        self.start_time = datetime.datetime.strptime(start_time, '%H:%M')
        self.end_time = datetime.datetime.strptime(end_time, '%H:%M')
        self.duration = datetime.timedelta(minutes=int(duration_minutes))
        self.time_slot_data = self._generate_time_slots()

    def _generate_time_slots(self):
        time_slot_data = {}
        current_time = self.start_time
        slot_id = 1

        while current_time + self.duration <= self.end_time:
            time_slot_data[slot_id] = {
                'is_free': True,
                'taken_by': None
            }
            current_time += self.duration
            slot_id += 1

        return time_slot_data

    def check_availability(self, slot_id):
        if slot_id in self.time_slot_data:
            return self.time_slot_data[slot_id]['is_free']
        else:
            return False
        
    def is_user_already_signed(self, user_id):
        for slot in self.time_slot_data.values():
            if slot['taken_by'] == user_id:
                return True
        return False
    
    def get_slot_by_userid(self, user_id):
        for slot_id, slot in self.time_slot_data.items():
            if slot['taken_by'] == user_id:
                return slot_id
        return None

    def book_time_slot(self, slot_id, taken_by):
        if slot_id in self.time_slot_data and self.time_slot_data[slot_id]['is_free']:
            self.time_slot_data[slot_id]['is_free'] = False
            self.time_slot_data[slot_id]['taken_by'] = taken_by
            return True
        else:
            return False

    def get_free_time_slots(self):
        free_slots = [slot_id for slot_id, data in self.time_slot_data.items() if data['is_free']]
        return free_slots
    
    def get_time_range_by_slot_id(self, slot_id):
        if slot_id in self.time_slot_data:
            start_time = self.start_time + (slot_id - 1) * self.duration
            end_time = start_time + self.duration
            return f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}"
        else:
            return None
        
    def find_slot_id_by_time_range(self, time_range):
        for slot_id, data in self.time_slot_data.items():
            start_time = self.start_time + (slot_id - 1) * self.duration
            end_time = start_time + self.duration
            if time_range == f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}":
                return slot_id
        return None