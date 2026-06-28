from langchain_core.messages import AnyMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from config.llm import LLMConfig


class Agent:
    prompt: str = ""

    def __init__(self, tools=None, structured_output_schema=None, single_message=False):
        if not self.prompt:
            raise ValueError(
                f"{self.__class__.__name__} must define a 'prompt' class attribute."
            )

        self.single_message = single_message

        if single_message:
            template = ChatPromptTemplate.from_template(self.prompt)
        else:
            template = ChatPromptTemplate.from_messages(
                [
                    ("system", self.prompt),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )

        self.chain = template | LLMConfig().get_llm(tools)

        if structured_output_schema:
            self.structured_chain = (
                template
                | LLMConfig().get_structured_llm(structured_output_schema)
            )

    def invoke(self, **kwargs):
        return self.chain.invoke(kwargs)

    def invoke_structured(self, **kwargs):
        return self.structured_chain.invoke(kwargs)