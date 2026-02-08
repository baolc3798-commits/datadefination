import os
import json
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

# --- Data Structures ---

class KeyInfo(BaseModel):
    keyword: str = Field(description="The extracted keyword, column name, or significant term")
    reason: str = Field(description="Explanation of why this keyword is important or relevant to the document type")
    score: float = Field(description="Importance score (1-10)")

class DocAnalysis(BaseModel):
    tags: List[str] = Field(description="List of tags describing the document type (e.g., 'Bảng lương', 'Hợp đồng', 'Báo cáo')")
    extracted_info: List[KeyInfo] = Field(description="List of extracted keywords/columns")

# --- Prompt Engineering ---

SYSTEM_PROMPT = """Bạn là một chuyên gia AI về phân tích và phân loại tài liệu (Document Intelligence).
Nhiệm vụ của bạn là đọc nội dung văn bản thô từ các file (Word/Excel) và thực hiện các việc sau:
1. Xác định loại tài liệu (Tags): Ví dụ: Bảng lương, Hợp đồng lao động, Báo cáo tài chính, Danh sách nhân sự, v.v.
2. Trích xuất các từ khóa (Keywords) hoặc tên cột (Column Names) đặc trưng quan trọng nhất.
3. Với mỗi từ khóa, giải thích lý do (Reason) tại sao chọn nó và chấm điểm độ quan trọng (Score) trên thang 1-10.

Hãy trả về kết quả dưới dạng JSON tuân thủ cấu trúc sau:
{format_instructions}
"""

# --- LLM Processor Class ---

class LLMProcessor:
    def __init__(self,
                 model_name: str = "vistral",
                 base_url: str = "http://localhost:11434/v1",
                 api_key: str = "nopass",
                 use_mock: bool = False):

        # Initialize parser with Pydantic model
        self.parser = JsonOutputParser(pydantic_object=DocAnalysis)
        self.use_mock = use_mock

        if not self.use_mock:
            # Config for Local LLM (OpenAI Compatible)
            # Users can use Ollama, LM Studio, etc.
            self.llm = ChatOpenAI(
                base_url=base_url,
                api_key=api_key,
                model=model_name,
                temperature=0,
                max_tokens=2000
            )

            # Create the chain
            self.prompt = ChatPromptTemplate.from_messages([
                ("system", SYSTEM_PROMPT),
                ("user", "Nội dung tài liệu:\n{content}")
            ])
            self.chain = self.prompt | self.llm | self.parser

    def process_document(self, content: str) -> DocAnalysis:
        """
        Sends content to LLM and returns structured analysis.
        """
        if self.use_mock:
            return self._mock_response()

        try:
            # Invoke chain
            result = self.chain.invoke({
                "content": content[:4000], # Truncate to avoid context window issues
                "format_instructions": self.parser.get_format_instructions()
            })

            # Convert dictionary to Pydantic model
            if isinstance(result, dict):
                return DocAnalysis(**result)
            return result

        except Exception as e:
            print(f"Error calling LLM: {e}")
            # Return empty structure on error
            return DocAnalysis(tags=["Error"], extracted_info=[])

    def _mock_response(self) -> DocAnalysis:
        """
        Returns a dummy response for testing without a real LLM.
        """
        return DocAnalysis(
            tags=["Bảng lương", "Tài chính"],
            extracted_info=[
                KeyInfo(keyword="Họ tên", reason="Cột định danh nhân viên", score=9.5),
                KeyInfo(keyword="Lương thực nhận", reason="Thông tin tài chính quan trọng", score=10.0),
                KeyInfo(keyword="Chức vụ", reason="Phân loại cấp bậc", score=8.0)
            ]
        )
