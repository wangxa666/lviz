import sys, os, logging
import asyncio, json
import threading

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from xviz_avs.server import XVIZServer, XVIZBaseSession
from lviz_converter import LvizConverter
skips = []


class ScenarioSession(XVIZBaseSession):
    def __init__(self, socket, request):
        super().__init__(socket, request)
        self._scenario = LvizConverter([0, 0, 0], [0, 0, 0], [0, 0, 0, 0], live=True, skips=skips)
        self._socket = socket
        t = threading.Thread(target=self.spin_nodes, daemon=True)
        t.start()
        print('finished init')

    def spin_nodes(self):
        print("callbacks")
        self._scenario.listener()

    def on_connect(self):
        print("Connected!")

    def on_disconnect(self):
        print("Disconnect!")

    async def main(self):
        print("enter main!")
        metadata = self._scenario.get_metadata_online()
        await self._socket.send(json.dumps(metadata))

        t = 0
        interval = 0.02
        while True:
            # get_message_start_time = time.time()
            message = self._scenario.get_real_time_message(t)
            # get_message_end_time = time.time()
            # print('get message time: '+str(get_message_end_time - get_message_start_time))
            if message is not None:
                result = json.dumps(message)
                # dump_end_time = time.time()
                await self._socket.send(result)
                # print('send time： '+str(time.time() - dump_end_time))
            # cost_time = time.time() - get_message_start_time
            # print('total cost time: ' + str(cost_time))
            t += interval
            await asyncio.sleep(interval)
            # left_time = interval - cost_time
            # t += interval
            # if left_time > 0:
            #     await asyncio.sleep(left_time)


class ScenarioHandler:
    def __init__(self):
        pass

    def __call__(self, socket, request):
        return ScenarioSession(socket, request)


def main(live_port=9999):
# def main(live_port=8088):
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    logging.getLogger("xviz-server").addHandler(handler)
    print("==============================================start online==========================================================")

    server = XVIZServer(ScenarioHandler(), live_port)
    loop = asyncio.get_event_loop()
    loop.run_until_complete(server.serve())
    loop.run_forever()
    print("==============================================over online==========================================================")


if __name__ == "__main__":
    main(8088)
