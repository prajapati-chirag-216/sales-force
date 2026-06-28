from langchain_openai import AzureChatOpenAI


class LLMConfig:
    def __init__(self, model="gpt-4o", temperature=0.2):
        self.llm = AzureChatOpenAI(azure_deployment=model, temperature=temperature)

    def get_llm(self, tools=None):
        if tools:
            return self.llm.bind_tools(tools)
        return self.llm
    
    def get_structured_llm(self, schema):
        return self.llm.with_structured_output(schema)