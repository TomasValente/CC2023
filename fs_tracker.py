import socket
import threading
import traceback

thread_list = {}

# node_info = {([(file1, num_blocks1), (file2, num_blocks2)], node_number1), ...}
node_info = {}

host = '10.4.4.1'
port = 9090

fs_tracker_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
fs_tracker_socket.bind((host, port))
fs_tracker_socket.listen()

print(f"O Servidor está a ouvir na porta {port}. Host: {host}\n")

starting_ip = 0


def imprimir_lista(strings, node_ip):
    print(f"Ficheiros disponíveis no Node {node_ip}:\n")
    for string in strings:
        print(string)


def remove_node_info(ip):
    keys_to_remove = []

    for key, value in node_info.items():
        if value[1] == ip:
            keys_to_remove.append(key)

    for key in keys_to_remove:
        del node_info[key]

    if keys_to_remove:
        print(f"Informações do Node {ip} removidas\n")


def handle_client(client_socket, client_address):
    node_ip = starting_ip
    node_address = client_socket.getpeername()[0]
    print(node_address)
    try:

        while True:
            request = client_socket.recv(1024).decode('utf-8')
            if not request:
                break

            request_parts = request.split(' ')

            if request_parts[0] == "QUIT":

                print(f"Node {client_address} desconectado\n")
                client_socket.send("A conexão com o servidor foi interrompida com sucesso\n".encode())
                remove_node_info(node_address)
                print(node_info)
                break


            elif request_parts[0] == "SHARE":
                files = request_parts[1:]
                if not files:
                    print("Nenhum arquivo para compartilhar")
                else:
                    file_list = []
                    for part in files:
                        # Modificado para extrair corretamente o nome do arquivo e a lista de blocos
                        file_name, block_list_str = part.split(':')
                        block_list = [int(x) for x in block_list_str.strip(" '").split(',') if
                                      x]  # Removendo espaços, aspas e tratando lista vazia
                        num_blocks = len(block_list)
                        file_name = file_name.strip(" '")
                        file_list.append((file_name, block_list))
                        print(f"Node {node_ip} compartilhou {file_name} com {num_blocks} blocos: {block_list}")
                    node_info[node_ip] = (file_list, node_address)
                print("\n")
                print(node_info)


            elif request_parts[0] == "LOCATE":
                file_name = request_parts[1]

                found_nodes = []

                for node_number, (files, node_ip) in node_info.items():
                    for file_info in files:
                        if file_info[0] == file_name:
                            found_nodes.append(node_number)  # rever

                if found_nodes:
                    # response_message = f"O arquivo {file_name} foi encontrado nos seguintes nodes: {', '.join(found_nodes)}\n"
                    response_message = f"O arquivo '{file_name}' foi encontrado nos seguintes nodes: {found_nodes}\n"
                    client_socket.send(response_message.encode())
                else:
                    response_message = f"O arquivo '{file_name}' não foi encontrado em nenhum Node\n"
                    client_socket.send(response_message.encode())

            elif request_parts[0] == "GET":
                file_name = request_parts[1]
                response_message = ""
                found_nodes = []

                for key, (files, node_address) in node_info.items():

                    for file_info in files:
                        if file_info[0] == file_name:
                            found_nodes.append((node_address, file_info[1]))

                if found_nodes:
                    for node_address, block_list in found_nodes:
                        response_message += f"{node_address}:{','.join(map(str, block_list))}|"
                else:
                    response_message = ""

                client_socket.send(response_message.encode())




    except Exception as e:
        print(f"Erro na conexão com o cliente: {e}")
        traceback.print_exc()
    finally:
        client_socket.close()


while True:
    # Aceita a conexão com o cliente
    client_socket, client_address = fs_tracker_socket.accept()
    print(f"Conexão estabelecida com {client_address}\n")

    # Incrementa o ip inicial
    starting_ip += 1

    # Inicia a thread do handle_client
    new_thread = threading.Thread(target=handle_client, args=(client_socket, client_address))
    new_thread.start()

    thread_list[starting_ip] = new_thread

# lsof -i :9090
# kill -9 <PID>
