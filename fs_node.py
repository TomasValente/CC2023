import random
import socket
import sys
import os
import threading
from fs_transfer_protocol import *

MTU = 1024
ID_SIZE = 4
BlockSize = MTU - ID_SIZE

host = sys.argv[1]
port = int(sys.argv[2])
folder_path = sys.argv[3]


file_list = []


def calculate_block_number(file_name):
    file_path = os.path.join(folder_path, file_name)
    file_size = os.path.getsize(file_path)

    block_number = file_size // BlockSize

    if file_size % BlockSize != 0:
        block_number += 1

    return block_number


def divide_file_into_blocks(file_name):
    block_list = []
    block_tag = 0

    file_path = os.path.join(folder_path, file_name)

    with open(file_path, 'rb') as file:
        while True:
            data = file.read(BlockSize)
            if not data:
                break

            block = block_tag.to_bytes(ID_SIZE, 'big') + data
            block_list.append(block)
            block_tag += 1
    return block_list


def get_block_content(file_name, block_number):
    block_size = MTU - ID_SIZE
    file_path = os.path.join(folder_path, file_name)

    with open(file_path, 'rb') as file:
        file.seek(block_number * block_size)
        block_content = file.read(block_size)

    # Adicione o ID do bloco ao início do conteúdo do bloco
    block_id = block_number.to_bytes(ID_SIZE, 'big')
    block_with_id = block_id + block_content

    return block_with_id

def parse_string_to_nodes_blocks(input_string):
    nodes_blocks = {}

    # Separa a string em partes usando o caractere '|'
    node_parts = input_string.strip().split('|')

    for node_part in node_parts:
        # Verifica se a parte não está vazia
        if node_part:
            # Separa cada parte do nó usando o caractere ':'
            node_info = node_part.split(':')

            # Obtém o IP do nó e a string de blocos
            node_ip = node_info[0].strip()
            # Ajusta a string de blocos para evitar caracteres extras
            blocks_str = node_info[1].strip()

            # Converte a string de blocos para uma lista de inteiros
            blocks = [int(block) for block in blocks_str.split(',') if block.isdigit()]

            # Adiciona o nó e seus blocos ao dicionário
            nodes_blocks[node_ip] = blocks

    return nodes_blocks

def distribute_blocks_random_first_rarest_next(nodes_blocks):
    nodes = list(nodes_blocks.keys())
    num_nodes = len(nodes)
    node_index = 0
    blocks_to_nodes = {}

    # Identifica o número máximo de blocos detidos por qualquer nó
    max_blocks = max([max(blocks) for blocks in nodes_blocks.values()]) + 1

    # Embaralha a ordem dos nós (Random First)
    random.shuffle(nodes)

    for file_block in range(max_blocks):
        # Inicializa uma lista dos nós ordenados pela raridade do bloco
        ordered_nodes = sorted(nodes, key=lambda node: len(nodes_blocks[node]))

        # Encontra o primeiro nó que possui o bloco
        for ordered_node in ordered_nodes:
            if file_block in nodes_blocks[ordered_node]:
                # Atribui este bloco a este nó
                if ordered_node not in blocks_to_nodes:
                    blocks_to_nodes[ordered_node] = []
                blocks_to_nodes[ordered_node].append(file_block)
                break

    return blocks_to_nodes, max_blocks


if os.listdir(folder_path):
    for file_name in os.listdir(folder_path):
        if os.path.isfile(os.path.join(folder_path, file_name)):
            blocks = list(range(1, calculate_block_number(file_name)))
            file_list.append((file_name, blocks))
else:
    file_list = []




def fs_tracker_protocol():
    tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_socket.connect((host, port))

    if file_list:
        message = "SHARE " + ' '.join(
            [f"'{file_name}:{','.join(map(str, block_list))}'" for file_name, block_list in file_list])
    else:
        message = "SHARE"

    tcp_socket.send(message.encode())

    while True:

        user_input = input("Comando a executar: ")
        request = user_input.split(' ')

        if request[0] == "QUIT":
            tcp_socket.send("QUIT".encode())
            response = tcp_socket.recv(1024).decode('utf-8')
            print(response)
            break


        elif request[0] == "LOCATE":
            file_name = request[1]
            tcp_socket.send(f"LOCATE {file_name}".encode())
            response = tcp_socket.recv(1024).decode('utf-8')
            print(response)


        elif request[0] == "GET":
            file_name = request[1]
            tcp_socket.send(f"GET {file_name}".encode())
            response = tcp_socket.recv(1024).decode('utf-8')

            if not response:
                print(F"O ficheiro {file_name} não existe")
            else:
                pedido = parse_string_to_nodes_blocks(response)
                distributed_blocks = distribute_blocks_random_first_rarest_next(pedido)[0]
                output_file_path = os.path.join(folder_path, f"{file_name}")
                print(distributed_blocks)
                request_blocks_from_nodes(file_name, distributed_blocks, output_file_path)



    tcp_socket.close()


def fs_transfer_protocol():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(('0.0.0.0', 9090))

    while True:
        # Wait for a block request from the tracker
        request_message, tracker_address = udp_socket.recvfrom(1024)
        request_message = request_message.decode('utf-8')
        print(request_message)

        # Split the command and parameters
        command_parts = request_message.split(' ')

        # Check the command type
        command = command_parts[0]

        if command == "GET_BLOCK":

            # Extract the block number from the request
            block_number_str = command_parts[1]
            block_number = int(block_number_str)
            file_name = command_parts[2]

            # Get the content of the requested block
            block_content = get_block_content(file_name, block_number)

            # Send the block content back to the tracker
            udp_socket.sendto(block_content, tracker_address)



    udp_socket.close()




tracker_thread = threading.Thread(target=fs_tracker_protocol)
tracker_thread.start()
udp_thread = threading.Thread(target=fs_transfer_protocol)
udp_thread.start()
