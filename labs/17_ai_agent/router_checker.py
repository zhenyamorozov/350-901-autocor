"""
Network Assistant - Let LLM decide what to check
Simple conversational network automation
"""
import json
import ollama
import paramiko

def ask_llm_what_to_check(user_question, context=''):
    '''Ask LLM what command to run'''
    prompt = f'''{context}
    
User asked: "{user_question}"
What Cisco IOS command and on which device should we run to answer this?
Common commands:
- `show ip interface brief` - check interface status
- `show ip route` - check routing table
- `show version` - check device info
- `show running-config` - check configuration
Return structured JSON. Return `no_command_reason` only if all information is collected and there is no need to run any command.
'''
    resp = ollama.chat(
        model='llama3.2:3b',
        messages=[{'role': 'user', 'content': prompt}],
        format={
            'anyOf': [
                {
                    'type': 'object',
                    'properties': {
                        'device_ip': {'type': 'string'},
                        'command': {'type': 'string'},
                        'reason': {'type': 'string'},
                    },
                    'required': ['device_ip', 'command', 'reason'],
                    'additionalProperties': False
                },
                {
                    'type': 'object',
                    'properties': {
                        'no_command_reason': {'type': 'string'},
                    },
                    'required': ['no_command_reason'],
                    'additionalProperties': False
                }
            ]
        }
    )

    return json.loads(resp['message']['content'])

def run_command_on_router(host, username, password, command):
    """Execute command on router via SSH"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(host, username=username, password=password, timeout=10)
    stdin, stdout, stderr = ssh.exec_command(command)
    output = stdout.read().decode()
    ssh.close()
    return output

def ask_llm_to_summarize(command, output):
    pass

def main():
    context = '''
The network consists of three network devices.
The management ip addresses are:
- 10.0.0.103
- 10.0.0.104
- 10.0.0.105
'''

    while True:
        # Load inventory
        with open('devices.json', 'r') as f:
            devices = json.load(f)

        # Get user input
        user_prompt = "what are the hostnames of the devices?" # input('>>> ')
        
        # Let LLM decide what to do
        action = ask_llm_what_to_check(user_prompt, context)

        if action.get('no_command_reason'):
            break

        # Run command on the device
        device_output = run_command_on_router(
            action['device_ip'],
            devices[action['device_ip']]['username'],
            devices[action['device_ip']]['password'],
            action['command']
        )

        # Update context
        context +=f'''
Executed command `{action['command']}` on device {action['device_ip']} Command result:
{device_output}
'''






if __name__ == "__main__":
    main()
