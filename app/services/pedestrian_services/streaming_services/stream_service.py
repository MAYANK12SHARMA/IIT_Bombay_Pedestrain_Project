# from app.realtime.encoder import (
#     encode_frame,
# )

# from app.realtime.frame_queue import (
#     frame_queue_manager,
# )

# from app.realtime.dispatcher import (
#     stream_dispatcher,
# )


# class StreamService:

#     def initialize_stream(
#         self,
#         stream_id: str,
#     ):

#         stream_dispatcher.start_dispatcher(
#             stream_id,
#         )

#     def send_frame(
#         self,
#         stream_id: str,
#         frame,
#     ):

#         encoded = encode_frame(frame)

#         if encoded is None:
#             return

#         frame_queue_manager.put_frame(
#             stream_id,
#             encoded,
#         )

#     def stop_stream(
#         self,
#         stream_id: str,
#     ):

#         stream_dispatcher.stop_dispatcher(
#             stream_id,
#         )

#         frame_queue_manager.remove_stream(
#             stream_id,
#         )


# stream_service = StreamService()


import asyncio

from app.services.pedestrian_services.streaming_services.encoder import (
    encode_frame,
)

from app.services.pedestrian_services.streaming_services.frame_queue import (
    frame_queue_manager,
)

from app.services.pedestrian_services.streaming_services.dispatcher import (
    stream_dispatcher,
)

from app.services.pedestrian_services.streaming_services.runtime import (
    runtime_manager,
)


class StreamService:

    def initialize_stream(
        self,
        stream_id: str,
    ):

        loop = runtime_manager.get_loop()

        if loop is None:

            raise Exception("Main runtime loop not initialized")

        # Prevent duplicate dispatchers
        if stream_id in runtime_manager.dispatcher_tasks:

            return

        task = loop.create_task(stream_dispatcher.dispatcher_loop(stream_id))

        runtime_manager.dispatcher_tasks[stream_id] = task

        print(f"[DISPATCHER TASK CREATED] " f"{stream_id}")

    def send_frame(
        self,
        stream_id: str,
        frame,
    ):

        loop = runtime_manager.get_loop()

        if loop is None:

            return

        encoded = encode_frame(frame)

        if encoded is None:

            return

        asyncio.run_coroutine_threadsafe(
            frame_queue_manager.put_frame(
                stream_id,
                encoded,
            ),
            loop,
        )

    def stop_stream(
        self,
        stream_id: str,
    ):

        stream_dispatcher.stop_dispatcher(
            stream_id,
        )

        frame_queue_manager.remove_stream(
            stream_id,
        )

        task = runtime_manager.dispatcher_tasks.get(stream_id)

        if task:

            task.cancel()

            del runtime_manager.dispatcher_tasks[stream_id]

        print(f"[STREAM STOPPED] {stream_id}")


stream_service = StreamService()
