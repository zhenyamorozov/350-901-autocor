# Script tests a local ollama installation

import ollama

interfaces_state = '''
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.268.1.1     YES NVRAM  up                    up
GigabitEthernet0/1     10.0.0.1        YES NVRAM  up                    up
'''

resp = ollama.chat(
    model='llama3.2',
    messages=[
        {
            'role':'user',
            'content': f'Flag if any of the listed interfaces have a possible misconfiguration\n\n{interfaces_state}'}
    ]
)
print(resp['message']['content'])