import socket
import sys
from threading import Thread

from packet_handler import *
from packet_handler.packet_handler import *

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("mainrobotTeensy.local", 80))

dispatcher = PacketDispatcher()
handler = PacketHandler()
done = False
def handle_receiving():
    while not done:
        data = s.recv(1024)
        if done:
            return
        handler.receive_data(list(data))
        status, packet = handler.check_packet()
        while status == CheckStatus.EXECUTED_PACKET:
            dispatcher.dispatch_packet(packet)
            status, packet = handler.check_packet()
            print("Status:", status)
            print("Packet:", packet)



opened_file = None
opened_file_name = ""

def handle_file_receiving(packet: FileResponsePacket):
    global opened_file, opened_file_name
    if opened_file_name != packet.get_filename():
        if opened_file is not None:
            opened_file.close()
        opened_file_name = packet.get_filename()
        opened_file = open("results/"+opened_file_name, "wb")
    data = packet.get_data()
    opened_file.write(bytes(data))
    s.send(bytes(handler.create_packet(ReceivedDataPacket(0))))

def kill_app(packet: DoneSendingFilesPacket):
    global done, opened_file
    if opened_file is not None:
        opened_file.close()
    done = True
    s.close()


dispatcher.register_FileResponsePacket_callback(handle_file_receiving)
dispatcher.register_DoneSendingFilesPacket_callback(kill_app)

if __name__ == "__main__":
    data = input("Enter regex to request : ")
    if data == "" or data == "exit":
        sys.exit(0)
    thread = Thread(target=handle_receiving, args=())
    thread.start()
    data = bytes(handler.create_packet(RequestFilePacket(data)))
    s.send(data)



