Change files ➡️ Tools Apply ➡️ Devices Converge

Components of IaC:
1. Source of Truth:
	* Human-readable files
	* Any format: HCL, YAML, JSON, CSV,..
	* Version-controllable
	* Reviewable
2. Deployment Engines:
	* Terraform - infra provisioning, API-based; declarative, state-tracking
	* Ansible - configuration management, device automation; declarative modules, imperative tasks
	* Nornir - python-based automation; programmatic, flexible
	* Python scripts - full control, custom workflows
	* Vendor controllers - API-driven, integrated
3. Workflow:
	* **Edit** the versioned source files
	* **Plan** (dry-run) to see the exact difference
	* **Review** with peers and get approval
	* **Apply** in a controlled scope (dev/stage - > prod)
	* **Monitor** to detect drift

![Network Automation Change Cycle](images/Network_Automation_Change_Cycle.png)

Benefits:
* Consistency at scale
* Safety
* Auditability
* Drift control
* Tool flexibility

IaC practice relies on:
* Version control - truth, history
* Deployment and orchestration - apply desired state
* CI/CD - automation spine
* Network simulation/sandboxes - safe rehearsal
* Testing and verification - prove behavior

# Version control
* Traceability - who changed what, when and why
* Safe experimentation - try ideas in separate branches
* Code and design review - before anything executes
* Reproducibility and rollback - tags, releases
* Automation hooks - linters, Terraform validate, ansible-lint, PyATS smoke tests

# Deployment and Orchestration
* Ansible configuration management
* Terraform - infrastructure provisioning, API-bases
* Python - custom logic, complex workflows

# CI/CD Pipelines
Automate testing, validation, and deployment.

* GitLab CI: `.gitlab-ci.yml` + runners (containers)
* GitHub Actions: `.github/workflows/*.yml`, GitHub-hosted or self-hosted runners

# Network Simulation
* CML
* EVE-NG / GNS3

# Testing Tools
Validate production
* PyATS
* Robot Framework - often used as a frontend for PyATS:
```
*** Test Cases ***
Verify VLAN Configuration
    Connect To Device    router1
    ${output}=    Execute Command    show vlan brief
    Should Contain    ${output}    100
    Should Contain    ${output}    Engineering
```
* pytest with custom assertions

Pre-deployment:
* Syntax validation
* Dry-run - will it apply?
* Simulation testing
Post-deployment:
* Configuration verification
* Connectivity testing
* Performance validation

# Drift watch

Ansible - run playbooks in dry-run (`--check`) mode with displayed diff (`--diff`) and fail the job is anything would change:
``` bash
ansible-playbook -i inventory enforce_acl.yml --check --diff | tee /tmp/ans.out
grep -Eq "changed=([1-9][0-9]*)" /tmp/ans.out && { echo "Drift detected"; exit 2;} || exit 0
```

Terraform - use **plan** with detailed exit codes:
``` bash
terraform plan -detailed-exitcode -no-color -out=tfplan
# save the exit code into variable
rc=$?
# turn on "exit on error" behavior - this is not needed here
# set -e
case $rc in
  0) echo "No drift" ;;
  2)_echo "Drift detected"; exit 2 ;;
  *) echo "Plan error"; exit $rc ;;
esac
```

Must handle:
* *add* - initial deployment
* *no change* - subsequent runs
* *change* - configuration modifications
* *delete* - resource removal

Use `state: overridden` in cisco.ios module to replace config on multiple interfaces