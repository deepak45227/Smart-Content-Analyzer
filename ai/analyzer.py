from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from ai.output_schema import AIOutput
from ai.gemini_client import get_llm


class ContentAnalyzer:

    def __init__(self):
        self.llm = get_llm()

        self.parser = PydanticOutputParser(pydantic_object=AIOutput)

        self.prompt = ChatPromptTemplate.from_template(
    """
    You are an expert content analyst.
    
    Your task is to perform deep and structured analysis.
    
    Instructions:
    
    1. Write a clear, professional summary (5-8 well-structured sentences).
       - Identify main themes.
       - Highlight important insights.
       - Avoid vague language.
    
    2. Extract 8-12 highly relevant keywords.
       - Avoid generic words.
       - Focus on meaningful concepts.
    
    3. Sentiment rules:
       - If the content contains multiple user reviews:
           * Internally determine sentiment of each review.
           * Return ONLY the overall result as:
               "majority positive"
               "majority negative"
               "majority neutral"
               "mixed"
       - If it is not multiple reviews:
           * Return one of:
               "positive"
               "neutral"
               "negative"
    
    Be analytical and precise.
    
    {format_instructions}
    
    Content:
    {content}
    """
    )
    
    async def analyze(self, content: str):

        chain = (
            self.prompt.partial(
                format_instructions=self.parser.get_format_instructions()
            )
            | self.llm
            | self.parser
        )

        try:
            result = await chain.ainvoke({"content": content[:12000]})

            if result.sentiment not in ["positive", "neutral", "negative"]:
                result.sentiment = "neutral"

            return result

        except Exception:
            # Retry once if model output invalid
            result = await chain.ainvoke({"content": content[:8000]})
            return result