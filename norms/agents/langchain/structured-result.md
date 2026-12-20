+++
schema_version = 1
id = "agents.langchain.structured-result"
version = 1
title = "Consume the agent's validated structured response"
summary = "Parsing prose as JSON makes callers depend on incidental formatting. Schema conformance does not prove a domain claim."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "agents.langchain" }]

[scope]
areas = ["langchain-structured-result"]

[provenance]
kind = "upstream"
source = "https://docs.langchain.com/oss/python/langchain/structured-output"
+++

## Rule

Use a declared schema when downstream code needs fields, then read structured_response from a successful final state. Check model/provider support for the selected strategy and handle execution or validation failure explicitly.

## Rationale

Parsing prose as JSON makes callers depend on incidental formatting. Schema conformance does not prove a domain claim.

## Examples

```python
class Finding(BaseModel):
    file: str
    explanation: str

agent = create_agent(model=model, tools=tools, response_format=Finding)
result = agent.invoke({"messages": [{"role": "user", "content": question}]})
finding = result["structured_response"]
```

## Failure modes

Python LangChain create_agent API; BaseModel is from Pydantic. Test a valid result, a failed run and a schema-valid claim about a nonexistent file.
