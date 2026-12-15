AI (broad field):
* Traditional AI - rule-based
* Machine Learning ➡️ Deep Learning ➡️ LLMs

What makes LLM Large:
* Parameters - billions
* Training data - trillions of tokens
* Computational resources - tens of thousands GPUs for training, up to $100 mil

1 token ~ 4 characters
100 tokens ~ 75 words

Model training:
1. Pre-training - massive datasets, months to years
2. Fine-tuning - task-specific training, weeks to months
3. Alignment - helpfulness, honesty, harmlessness, weeks
  * RLHF - Reinforcement Learning from Human Feedback

Four components of effective prompts:
* **Persona**: "Act as a senior network engineer"
* **Context**: "Environment: Cisco Nexus 9k, version 9.3..." + RAG
* **Task**: "analyze this BGP configuration and identify why routes from AS 65001 are not being received"
* **Constraint**: "respond in bullet-points, maximum 200 words"

Prompt engineering techniques:
* **Zero-shot**: no examples, works OK for straightforward tasks.
* **Few-shot**: one or more examples demonstrating the desired output.
* **Chain-of-Thought**: instruct the model to show its reasoning process before providing the final answer.
	* Explicit instruction: "think step by step", "explain your reasoning"
	* Structured guidance: "first check layer 1 connectivity, then layer 2,.."
	* Intermediate validation: "before moving to next diagnostic step, confirm whether the previous checks passed or failed"
	* Constraint application: format, length, approach.
* **Prompt chaining**: break into multiple sequential prompts breaking down the problem. Each prompt with its own persona, context, task and constraint.
* **Prompt templates** for common tasks: troubleshooting analysis, configuration review, documentation generation, system log analysis.

RAG Frameworks:
* **LangChain** - multistep agent systems and complex reasoning tasks. Python and TypeScript +connectors.
* **LlamaIndex** - data-centric, optimized for RAG, connectors for PDFs, databases, APIs.
* **Haystack** - emphasis on reliability and deployment, modular components, hybrid search capabilities.
* **n8n** - low-code workflow, integrates LLM with visual workflow.

Cloud-based deployment:
* OpenAI
* Anthropic
* Google AI Studio, Google Cloud
* Azure OpenAI
* AWS Bedrock

On-prem deployment:
* Meta Llama
* OpenAI GPT-OSS
* Mistral
* Microsoft Phi - small language models (SML)
* DeepSeek & Qwen - lower training cost, many specialized variants

Choosing the right LLM:
* Task complexity
* Context requirements
* Response time
* Cost
* Data sensitivity
* Integration requirements

# AI-assisted development

Prompt engineering focuses on the **request**. Iterative development focuses on the **result**.

Iterative code development workflow:
1. **Generate** - strong prompt with all for PCTC (Persona-Context-Task-Constraints) framework.
2. **Test** - execute the code.
3. **Analyze** results
4. **Refine**

❌ Don't ask LLM to do math (calculate subnets). Ask for it to write code that does the calculation.

✅ Generating parsers and templates - one of the highest-value uses.

✅ Debugging - use LLM as a debugging partner with Chain-of-thought prompting.

# Risks

**Hallucinations** and **logic errors**:
* Non-existent APIs
* Incorrect logic
* Incomplete error handling
* Outdated patterns

Mitigation:
* Verify API calls against documentation
* Test with edge cases
* Run against actual devices
* Code review by domain experts
* Incremental deployment

**Credential leakage** - generated code can include credentials:
* Hardcoded
* Exposed in logs produced by generated code
* Committed to version control

Command **injection vulnerabilities** - generated code may concatenate input directly into commands.

**Dependency and supply chain** risks:
* Vulnerable dependencies
* Typosquatting - LLM suggests a misspelled package name (`netmico`), you install wrong package that contains malicious code.
* Unmaintained libraries - code uses abandoned packages that no longer receive security updates
* Version conflicts - generated code suggests older versions that are not compatible with existing code
* Transitive dependencies - the imported library has its own dependencies, creating a chain of potential vulnerabilities

**IP Ownership and Legal** risks:
* Copyright - can AI-generated code be copyrighted?
* License contamination - LLM suggests code that was trained on GPL-licensed data, forcing your project to become open-source

# Evaluation of LLM accuracy

How do you evaluate "accuracy"?

* Ground truth - compare AI-output with known-correct configuration
* LLM-as-a-judge - use more powerful model to grade output
* Regression testing - ensure that a prompt update does not break previously working automation

# Testing and Code review

AI-generated code requires more rigorous testing and review.

Do not assume correctness based on the code *looking right*.

*Manual code reflects understanding, AI code reflects patterns in training data.*

* Unknown unknowns - you don't know what edge cases LLM missed
* Plausible but wrong - code passes basic tests but may contain logical errors in specific conditions
* Environment mismatches - generated code assumes a different environment
* Incomplete error handling - LLM generates happy-path code that fails on exceptions

Testing:
* Unit
* Integration
* Security
* Performance
