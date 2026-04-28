import asyncio
import websockets
import cv2
import base64

# video_stream 函数接收 websocket 和 path 参数
async def video_stream(websocket):
    # 打开视频文件
    cap = cv2.VideoCapture('record.h264')  # 或者你可以换成其他视频源

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # 将帧转成JPEG编码的图像
        _, buffer = cv2.imencode('.jpg', frame)
        jpg_as_base64 = base64.b64encode(buffer).decode('utf-8')

        # 将编码后的图像通过 WebSocket 发送给客户端
        await websocket.send(jpg_as_base64)

        await asyncio.sleep(1 / 100)  # 模拟 60fps 的播放速度

    cap.release()

async def main():
    # 启动 WebSocket 服务器
    server = await websockets.serve(video_stream, "0.0.0.0", 3000)
    print("WebSocket Server Started on ws://localhost:3000")
    await server.wait_closed()

# 启动事件循环
asyncio.run(main())
