from pydantic import BaseModel


class CodeChange(BaseModel):

    file_path: str

    old_code: str

    new_code: str

    explanation: str