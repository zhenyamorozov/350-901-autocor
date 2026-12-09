from pyats.easypy import run
def main(runtime):
    test_scripts = [
        'pyats-aetest-interface-presence.py',
        # 'pyats-aetest-connectivity.py'
    ]
    for test_script in test_scripts:
        run(testscript=test_script, testbed=runtime.testbed)