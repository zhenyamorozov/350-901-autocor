import os
import json
import requests
import requests.auth

def list_endpoints(session):
    page_size = 10
    page = 1

    while True:
        resp = session.get(
            f'{ise_base_url}/endpoint',
            params = {'page':page, 'size': page_size},
            timeout=session.timeout if hasattr(session, 'timeout') else None
        )
        # print(f'Listing endpoints: {resp.status_code}')
        # print(resp.text)
        if resp.status_code == 200:
            page += 1
            yield from resp.json()
        else:
            break

def create_endpoint(session, endpoint):
    resp = session.post(
        f'{ise_base_url}/endpoint',
        timeout=session.timeout if hasattr(session, 'timeout') else None,
        json=endpoint  # no need to copy attributes one by one
    )
    resp.raise_for_status()  # much cleaner than lab instructions
    print(f'Creating endpoint {endpoint.get("name")}: {resp.status_code}')
    print(resp.text)

def fake_inventory(filename='inventory.json', amount=10):
    with open(filename, 'w') as fp:
        json.dump(
            [
                {
                    'mac': f'00:11:22:33:AA:{i:02X}',
                    'device_type': 'laptop',
                    'name': f'hr-laptop-{i:02}'
                }
                for i in range(amount)
            ],
            fp,
            indent=4
        )

def load_inventory(filename='inventory.json'):
    try:
        with open(filename, 'r') as fp:
            return json.load(fp)
    except FileNotFoundError:
        print(f'Inventory file not found: {filename}')
        raise
    except json.JSONDecodeError:
        print(f'Inventory file is not a valid JSON: {filename}')
        raise

if __name__ == '__main__':

    ise_hostname = os.getenv('ISE_HOSTNAME', '10.1.1.30')
    ise_base_url = f'https://{ise_hostname}/api/v1'
    ise_username = os.getenv('ISE_USERNAME', 'admin')
    ise_password = os.getenv('ISE_PASSWORD', '1234QWer')

    # Create and configure REST session for ISE
    ise_session = requests.Session()
    ise_session.headers.update({
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    })
    ise_session.auth = requests.auth.HTTPBasicAuth(ise_username, ise_password)
    ise_session.verify = False

    # Monkeypatch timeouts (connect, read) in seconds
    ise_session.timeout = (5, 15)
    
    # Get urrent endpoints
    current_endpoints = list_endpoints(ise_session)
    # for i in current_endpoints:
    #     print(i.get('name'), i.get('mac'))

    # Create mock inventory
    fake_inventory(amount=200)

    # Load endpoints from inventory
    ise_inventory = load_inventory()

    # Check missing endpoints by MAC address and create them
    endpoint_macs = [i.get('mac') for i in current_endpoints]
    for endpoint in ise_inventory:
        if endpoint.get('mac') not in endpoint_macs:
            create_endpoint(ise_session, endpoint)
