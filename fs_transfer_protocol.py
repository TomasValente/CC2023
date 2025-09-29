import socket
import threading

def process_received_blocks(blocks_content, block_number, output_file_path):
    with open(output_file_path, 'ab') as output_file:
        output_file.write(blocks_content)
        print(f"Block {block_number} content saved to {output_file_path}")

#def request_blocks_from_nodes(file_name, distributed_blocks, output_file_path):
   # udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    #received_blocks = {}
    #next_expected_block = 0

    #for node_ip, blocks in distributed_blocks.items():
        #for block_number in blocks:
            # Send a block request to the node
            #request_message = f"GET_BLOCK {block_number} {file_name}"
            #udp_socket.sendto(request_message.encode(), (node_ip, 9090))

            # Receive the block content from the node
            #block_content, _ = udp_socket.recvfrom(1024)

            # Store the received block in the dictionary
            #received_blocks[block_number] = block_content

            # Process any blocks that are in sequence
            #while next_expected_block in received_blocks:
                #process_received_blocks(received_blocks.pop(next_expected_block), next_expected_block, output_file_path)
                #next_expected_block += 1

    #udp_socket.close()

def request_blocks_from_nodes(file_name, distributed_blocks, output_file_path):
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    for node_ip, blocks in distributed_blocks.items():
        for block_number in blocks:
            # Send a block request to the node
            request_message = f"GET_BLOCK {block_number} {file_name}"
            udp_socket.sendto(request_message.encode(), (node_ip, 9090))

            # Receive the block content from the node
            block_content, _ = udp_socket.recvfrom(1024)

            # Process the received block content (you can modify this part based on your needs)
            process_received_blocks(block_content, block_number, output_file_path)

    udp_socket.close()