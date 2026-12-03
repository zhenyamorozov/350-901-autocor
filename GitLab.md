GitLab Server:
* Groups, projects - repos
* MRs and reviews
GitLab Runners:
* CI/CD pipelines
* Test and deploy

Pipeline definition: `.gitlab-ci.yaml`

Pipeline keywords:
* `stages [build, test, deploy]` - order of execution
* `image` - the Docker image to use for runner container
* `services` - run additional containers alongside the job
* `cache` - store dependencies (`pip install`)
* `before_script` - install dependencies, etc.; `after_script` - runs in the end of the job, regardless of whether the job succeeded or failed. Both can be defined globally,  then they run for each job.
* `job_name` - e.g. `test_configs:`
* `script` - defines shell commands to be executed
* `rules` - define if a job should run. Processed in order, first match determines the behavior. 
* `only`/`except` - include or exclude jobs based on the branch (legacy)
* `needs` - allows the job to start as soon as its specific dependency is satisfied, without waiting for previous stage completion. DAG - Direct Acyclic Graph.
* `when` - controls the trigger:
  * `manual` - the job won't start automatically
  * `on_success` (default) - all prior jobs succeeded
  * `on_failure` - at least one job in the previous stage failed
  * `delayed` - wait a defined time (`start_in`)
  * `always`
  * `never`
* `variables` - define env vars
* `artifacts` - files created by the job that will be passed to the next stage
* `tags` - used to select specific runner (`tags: [windows]`)

CI variables:
* `$CI_COMMIT_BRANCH` - name of the branch being built
* `$CI_COMMIT_SHA` - full commit hash
* `$CI_COMMIT_REF_NAME` - branch or tag name for the current commit
* `$CI_MERGE_REQUEST_ID` or `$CI_PIPELINE_SOURCE` - if job runs for MR merge commit

Pipeline triggers:
* Repository events: push, merge
* Manual triggers
* Scheduled triggers
* API triggers: `curl -X POST --fail -F token=TOKEN -F ref=REF_NAME https://gitlab.flint.si/api/v4/projects/<PROJECT ID>trigger/pipeline`
* Downstream and multi-project triggers:
``` yaml
trigger_network_pipeline:
  stage: deploy
  trigger:
    project: netops/network-automation
    branch: main
    strategy: async
```

Error Handling:
* `allow_failure: true` - pipeline continues even if job fails
* `retry: 2` - automatically re-run the job
* `when: on_failure` - run this if other job failed
* `command1 || echo "command 1 failed!"` - script-level

A new clean container is spin up for each job. DevOps principle called **Ephemeral Environments**. One job cannot affect another. Jobs can run in parallel.

Handling secrets:
* GitLab project variables: Settings > CI/CD > CI/CD Project Variables. **Masked** (in job logs) or **masked and hidden** (can't be revealed in project settings)
* HashiCorp Vault
* Google Cloud Secret Manager
* Azure Key Vault
* AWS Secrets Manager

# GitHub Actions

Proprietary, only used within GitHub ecosystem.
Actions marketplace.


Pipelines defined in YAML files in the specific directory:
`.github/workflows/*.yml`
Each file acts as a separate pipeline.

Hierarchy:
* Workflow - the entire process defined in the YAML file
* Jobs - grouping of Stept. Jobs run in parallel by default
* Steps - individua commands (Actions) that run sequetially


# CI

Stages:
Validate ➡️ Test ➡️ Deploy
