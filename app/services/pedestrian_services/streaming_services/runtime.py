import asyncio


class RuntimeManager:

    def __init__(self):

        self.main_loop = None

        self.dispatcher_tasks = {}

    def set_loop(
        self,
        loop,
    ):

        self.main_loop = loop

        print("[RUNTIME LOOP REGISTERED]")

    def get_loop(self):

        return self.main_loop


runtime_manager = RuntimeManager()
