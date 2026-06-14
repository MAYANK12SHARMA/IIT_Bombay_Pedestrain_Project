import time


class CooldownManager:

    def __init__(self):

        self.cooldowns = {}

    def can_trigger(
        self,
        job_id: int,
        cooldown_seconds: int,
    ):

        now = time.time()

        last_trigger = self.cooldowns.get(
            job_id,
            0,
        )

        if now - last_trigger < cooldown_seconds:

            return False

        self.cooldowns[job_id] = now

        return True


cooldown_manager = CooldownManager()
