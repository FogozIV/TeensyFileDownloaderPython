import socket
import sys
from threading import Thread, Semaphore

from packet_handler import *
from packet_handler.packet_handler import *

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("mainrobotTeensy.local", 80))

dispatcher = PacketDispatcher()
handler = PacketHandler()
done = False
def handle_receiving():
    while not done:
        try:
            data = s.recv(1024)
            if not data:
                break  # Socket closed remotely
        except OSError:
            break  # Socket was closed locally
        handler.receive_data(list(data))
        status, packet = handler.check_packet()
        while status == CheckStatus.EXECUTED_PACKET:
            dispatcher.dispatch_packet(packet)
            status, packet = handler.check_packet()
            print("Status:", status)
            print("Packet:", packet)

if __name__ == "__main__":
    try:
        filename = input("Enter file to send : ")
        if filename == "" or filename == "exit":
            sys.exit(0)
        semaphore = Semaphore(0)
        dispatcher.register_ReceivedDataPacket_callback(lambda _: semaphore.release())
        thread = Thread(target=handle_receiving, args=())
        thread.start()
        with open(filename, "rb") as file:
            while True:
                data = file.read(1024)
                if not data:
                    break
                print(data)
                s.send(bytes(handler.create_packet(FileResponsePacket(filename, list(data)))))
                semaphore.acquire()

        s.send(bytes(handler.create_packet(DoneSendingFilesPacket())))
    finally:
        # Cleanly shutdown everything
        done = True
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass  # Socket already closed or not connected
        s.close()
        thread.join()



